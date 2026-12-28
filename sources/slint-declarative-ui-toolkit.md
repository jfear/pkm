---
status: growing
tags: [tooling, research]
updated: 2026-12-28
---

# Slint — a real toolkit with company backing and a licensing asterisk

> TL;DR: declarative `.slint` DSL compiled to Rust; the most "traditional
> desktop toolkit" of the five with proven virtualization for huge lists and
> sanctioned GPU-interop escape hatches — but arbitrary per-frame custom drawing
> costs more ceremony, and the GPL/royalty/commercial triple license needs a
> conscious choice.

- Author: SixtyFPS GmbH (company, funded by dual licensing)
- Kind: repo
- Canonical URL: <https://github.com/slint-ui/slint>
- Accessed: 2026-12-28 (shallow clone, 1.20.0-dev / released 1.19.x, GPLv3 OR
  Royalty-free 2.0 OR commercial, MSRV 1.96)

## Summary (their claims, their framing)

- UI in `.slint` compiled ahead-of-time[^slint] (build.rs `slint_build::compile`
  or the `slint!` macro) to generated Rust with `set_/get_/on_` accessors; also
  C++/JS/Python targets (`api/rs/build`, `internal/compiler`).
- Runtime = reactive property graph (lazy, auto dependency-tracking) over a flat
  item tree; `ListView` virtualizes — regression test with 2.13 billion rows
  (`internal/core/properties.rs`,
  `tests/cases/elements/listview-millions.slint`).
- Concurrency: UI types are `!Send`; the documented bridge is
  `slint::invoke_from_event_loop` + `Timer` + `spawn_local`, with a stock
  JSON-feed example (`examples/async-io`). Tokio interop documented but needs
  `async_compat` or `block_in_place` (`api/rs/slint/lib.rs`).
- Rendering: FemtoVG (GL) default, Skia or software fallback, Vello/WGPU
  experimental; per-item caches + dirty-region `PartialRenderer`
  (`internal/backends/selector`, `internal/core/partial_renderer.rs`).
- Heavy-graphics story is escape-hatch shaped: batch into `Path` items, render
  pixel buffers off-thread (`SharedPixelBuffer` is `Send`) into `Image`, or
  inject your own GL/wgpu via `set_rendering_notifier`
  (`examples/opengl_underlay`, `examples/wgpu_texture`, `examples/plotter`). No
  `Canvas`/immediate API exists.
- Health: steady ~2-month minor releases, 1.x stability promise, company team
  (`CHANGELOG.md`, `README.md`).

## My take (my claims, linked to my notes)

- Slint is the best choice of the five *if* the app were mostly standard widgets
  (tables, panels, forms) with occasional plots; its model adapters
  (`FilterModel`/`MapModel`) fit a dataset browser nicely.
- A genome-track viewport is precisely the case its docs push you out of the
  toolkit to handle (Path-batching or GPU notifier) — the same escape hatch egui
  offers natively, with more plumbing; see [[rust-gui-framework-tradeoffs]].
- Licensing: free GPLv3 for an open-source app is clean ("your own files can
  stay MIT"), but the GPL copyleft on the binary is a real consideration where
  egui/iced are MIT — decide before adoption, not after, for the session-core
  app.

## References

[^slint]: Slint repository — <https://github.com/slint-ui/slint> (checked
    2026-12-28 against a shallow clone of 1.20.0-dev; file paths above are
    repo-relative).
