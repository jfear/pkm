#!/usr/bin/env python3
"""verify_snippets.py — the rust-idioms verification contract, as code.

Implements the contract in projects/rust-idioms/rust-idioms-recipe.md
(§Verification contract) so "verified" means the same thing in every wave:

- Extracts every fenced ```rust block from each note given on the command
  line and checks it against the current stable toolchain, edition 2021.
- Self-contained: every block has `fn main`, no elided code (`// ...` or
  `// …` inside comments), and each block compiles alone — so no block may
  rely on items declared in another block.
- `## Idiomatic` (and, in the design-patterns schema, `## The Rust
  rendering`) blocks compile with zero warnings (-D warnings). Any other
  block may opt in explicitly with the `warn` fence attribute.
- Every other block must compile too: an anti-pattern is *legal but worse*.
  Exception: a block whose fence info marks it `ignore` must FAIL to compile
  and must carry a one-line `// fails: <error text>` comment; the script
  checks that text actually appears in the compiler output.
- Behavior is run, not just compiled: put `run` in the fence info, or just
  use assertions — any block containing `assert*!` is executed automatically
  and must exit 0.
- std only, unless the note's `## Sources` or `## References` section
  declares a dependency with a `deps:` fragment, e.g. `- deps: thiserror = "2"` — then blocks are
  built with cargo (needs network for the crates registry).

Fence info grammar: `rust` then zero or more of `ignore`, `run`, `warn`,
separated by spaces or commas (rustdoc-style `rust,ignore` works). `warn`
compiles the block with `-D warnings`. Unknown attributes are a hard error,
so typos never pass silently.

Usage: verify_snippets.py NOTE.md [NOTE.md ...]
Exit 0 = every block in every note passes; 1 = any failure; 2 = bad usage.
"""

import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

EDITION = "2021"
COMPILE_TIMEOUT = 120
RUN_TIMEOUT = 15
KNOWN_ATTRS = {"ignore", "run", "warn"}
AUTO_RUN_RE = re.compile(r"\bassert(?:_eq|_ne|_matches|_unreachable)?!\s*\(")
HAS_MAIN_RE = re.compile(r"\bfn\s+main\s*[\(<]")
FAILS_RE = re.compile(r"^\s*//\s*fails:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
FENCE_RE = re.compile(r"^(\s{0,3})```([^`\r\n]*)$")
H2_RE = re.compile(r"^##\s+(.*?)\s*$")
H1_RE = re.compile(r"^#\s+\S")
DEPS_RE = re.compile(r"\bdeps:\s*(.+)$")


@dataclass
class Block:
    index: int
    line: int               # 1-based line of the opening fence
    section: str            # nearest preceding `## ` heading, "" before any
    attrs: frozenset
    src: str
    is_idiomatic: bool


def split_note(text: str):
    """Return (blocks, has_idiomatic_section, deps list)."""
    lines = text.splitlines()
    i = 0
    # skip YAML frontmatter
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            i += 1
        i += 1

    blocks, section, deps = [], "", []
    while i < len(lines):
        m = FENCE_RE.match(lines[i])
        if m:
            info = m.group(2).strip()
            fence = m.group(1) + "```"
            j = i + 1
            body = []
            closed = False
            while j < len(lines):
                if lines[j].strip() == fence.strip():
                    closed = True
                    break
                body.append(lines[j])
                j += 1
            tokens = [t for t in re.split(r"[\s,]+", info) if t]
            lang = tokens[0].lower() if tokens else ""
            attrs = frozenset(t.lower() for t in tokens[1:])
            if lang == "rust":
                blocks.append(
                    Block(
                        index=len(blocks) + 1,
                        line=i + 1,
                        section=section,
                        attrs=attrs,
                        src="\n".join(body),
                        is_idiomatic=section.strip().lower() in (
                            "idiomatic", "the rust rendering", "the rust shape"),
                    )
                )
            i = j + (1 if closed else 0)
            if not closed:
                fail_at(blocks[-1].line if blocks else i + 1, "unterminated code fence")
            continue
        h2 = H2_RE.match(lines[i])
        if h2:
            section = h2.group(1)
        elif H1_RE.match(lines[i]):
            section = ""
        elif section.strip().lower() in ("sources", "references"):
            dm = DEPS_RE.search(lines[i])
            if dm:
                deps.extend(d.strip() for d in dm.group(1).split(",") if d.strip())
        i += 1
    has_idiomatic = any(b.is_idiomatic for b in blocks)
    return blocks, has_idiomatic, deps


class Failure(Exception):
    pass


def fail_at(line, msg):
    raise Failure(f"line {line}: {msg}")


def static_checks(block: Block):
    """Contract checks that don't need a compiler."""
    errs = []
    unknown = block.attrs - KNOWN_ATTRS
    if unknown:
        errs.append(f"unknown fence attribute(s) {sorted(unknown)} "
                    f"(allowed: {sorted(KNOWN_ATTRS)})")
    if "ignore" in block.attrs and "run" in block.attrs:
        errs.append("`ignore` and `run` contradict each other")
    if "ignore" in block.attrs and "warn" in block.attrs:
        errs.append("`ignore` and `warn` contradict each other "
                    "(an ignore block must not compile at all)")
    if not HAS_MAIN_RE.search(block.src):
        errs.append("block is not self-contained: no `fn main`")
    for offset, ln in enumerate(block.src.splitlines()):
        cm = re.search(r"//(.*)$", ln)
        comment = cm.group(1) if cm else ""
        if re.search(r"/\*.*\*/", ln) and re.search(r"\.\.\.|…", ln):
            comment = ln  # elision inside a /* ... */ comment
        if "…" in comment or "..." in comment:
            errs.append(
                f"elided code in comment at line {block.line + 1 + offset}: "
                "`// ...` elision is not allowed — blocks must be complete"
            )
    if "ignore" in block.attrs and not FAILS_RE.search(block.src):
        errs.append("block marked `ignore` needs a one-line `// fails: <error>` "
                    "comment stating the error the reader will see")
    return errs


def build(block: Block, tmp: Path, strict: bool, deps):
    """Compile the block. Returns (returncode, stderr, binary_path|None)."""
    code = block.src + "\n"
    if deps:
        proj = tmp / "cargo_proj"
        (proj / "src").mkdir(parents=True, exist_ok=True)
        (proj / "src" / "main.rs").write_text(code)
        toml = ["[package]", 'name = "snippet"', 'version = "0.0.0"',
                f'edition = "{EDITION}"', "", "[dependencies]"]
        toml += [d if "=" in d else f'{d} = "*"' for d in deps]
        (proj / "Cargo.toml").write_text("\n".join(toml) + "\n")
        env_flag = ["RUSTFLAGS=-D warnings"] if strict else []
        cmd = ["cargo", "build", "--quiet", "--target-dir", str(tmp / "target")]
        try:
            r = subprocess.run(cmd, cwd=proj, capture_output=True, text=True,
                               timeout=COMPILE_TIMEOUT,
                               env={**__import__("os").environ, **dict(
                                   f.split("=", 1) for f in env_flag)})
        except FileNotFoundError:
            return 127, "cargo not found but note declares deps", None
        except subprocess.TimeoutExpired:
            return (124, f"cargo build timed out after {COMPILE_TIMEOUT}s "
                    "(registry fetch? network?)", None)
        return r.returncode, r.stderr, proj.parent / "target" / "debug" / "snippet"
    src = tmp / "block.rs"
    src.write_text(code)
    out = tmp / "block_bin"
    cmd = ["rustc", "--edition", EDITION]
    if strict:
        cmd += ["-D", "warnings"]
    cmd += [str(src), "-o", str(out)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=COMPILE_TIMEOUT)
    except subprocess.TimeoutExpired:
        return 124, f"rustc timed out after {COMPILE_TIMEOUT}s", None
    return r.returncode, r.stderr, out if r.returncode == 0 else None


def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s).lower()


def verify_block(block: Block, deps) -> list[str]:
    """Return a list of failure messages (empty = pass); print status lines."""
    loc = f"  L{block.line:>3} [block {block.index}] ## {block.section or '(no section)'}"
    errs = static_checks(block)
    if errs:
        for e in errs:
            print(f"{loc}: FAIL — {e}")
        return errs

    with tempfile.TemporaryDirectory(prefix="verify_snippet_") as t:
        tmp = Path(t)
        ignore = "ignore" in block.attrs
        strict = (block.is_idiomatic or "warn" in block.attrs) and not ignore
        rc, stderr, binary = build(block, tmp, strict, deps)

        if ignore:
            fails_m = FAILS_RE.search(block.src)  # static_checks guarantees it
            declared = fails_m.group(1) if fails_m else "(missing // fails:)"
            if rc == 0:
                msg = ("block marked `ignore` compiles cleanly — either the "
                       "anti-pattern was misjudged or the `ignore` marker is "
                       "stale; remove it and verify as normal")
                print(f"{loc}: FAIL — {msg}")
                return [msg]
            if normalize(declared) not in normalize(stderr):
                first = next((ln for ln in stderr.splitlines()
                              if ln.startswith("error")), stderr.strip()[:200])
                msg = (f"`// fails:` says {declared!r} but the compiler says: "
                       f"{first!r}")
                print(f"{loc}: FAIL — {msg}")
                return [msg]
            print(f"{loc}: PASS — fails as declared ({declared})")
            return []

        if rc != 0:
            first = next((ln for ln in stderr.splitlines()
                          if ln.startswith("error")), stderr.strip()[:300])
            msg = f"does not compile: {first}"
            print(f"{loc}: FAIL — {msg}")
            return [msg]

        note = "compiled clean, -D warnings" if strict else "compiled"
        must_run = "run" in block.attrs or AUTO_RUN_RE.search(block.src)
        if must_run:
            reason = "`run` attr" if "run" in block.attrs else "assertions"
            try:
                r = subprocess.run([str(binary)], capture_output=True,
                                   text=True, timeout=RUN_TIMEOUT, cwd=tmp)
            except subprocess.TimeoutExpired:
                msg = f"ran but timed out after {RUN_TIMEOUT}s"
                print(f"{loc}: FAIL — {msg}")
                return [msg]
            if r.returncode != 0:
                tail = (r.stderr or r.stdout).strip().splitlines()[-3:]
                msg = (f"behavior check failed (exit {r.returncode}): "
                       f"{' | '.join(tail)}")
                print(f"{loc}: FAIL — {msg}")
                return [msg]
            note += f", ran ok (auto: {reason})"
        elif stderr.strip():
            note += f", warnings allowed (non-idiomatic): " \
                    f"{stderr.strip().splitlines()[0]}"
        print(f"{loc}: PASS — {note}")
        return []


def verify_note(path: Path):
    print(f"== {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"  FAIL — cannot read: {e}")
        return 1
    try:
        blocks, has_idiomatic, deps = split_note(text)
    except Failure as f:
        print(f"  FAIL — {f}")
        return 1
    if not blocks:
        print("  FAIL — note contains no ```rust blocks")
        return 1
    if not has_idiomatic:
        print("  WARN — no `## Idiomatic` / `## The Rust rendering` / `## The Rust Shape` section "
              "found (schema requires one)")
    if deps:
        print(f"  deps declared in ## Sources/References: {deps}")
    failures = 0
    for b in blocks:
        failures += len(verify_block(b, deps))
    return 1 if failures else 0


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    rc = 0
    for note in argv:
        rc |= verify_note(Path(note))
    print("FAILURES PRESENT — note(s) are NOT verified."
          if rc else "ALL BLOCKS PASS — notes are verified.")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
