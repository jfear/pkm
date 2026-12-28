# Design task: a Rust application with one headless session core and four client front ends

You are a software architect. Design an application from scratch as described
below. Be concrete and opinionated; every significant claim about a library or
framework should cite a source (URL or named prior art you are confident of).
End with a list of your sources.

## The application

A desktop data-visualization tool for genomics/scientific data. Users load files
(BED, GFF/GTF, VCF, coverage/bigWig-like formats), which are parsed into an
internal representation (documents containing genomic intervals, annotations,
coverage series). Users visualize this representation (genome tracks, coverage
plots, axes, labels — potentially thousands of visible objects at once, pan/zoom
interaction), and edit it. Users can select several loaded documents and run
processes on them that produce a new derived document (e.g. intersect, merge,
normalize). Some processes run for minutes to hours.

## Four required usage modes (all first-class)

1. **GUI**: a user loads, visualizes, edits, and runs processes through a
   graphical interface.
2. **CLI**: the same operations (or a useful subset) from the command line.
3. **Agent driving a live GUI**: the user has the GUI open and asks an AI agent
   (a separate local process, e.g. an MCP-capable coding agent) to perform a
   series of operations; the user watches the GUI update live as the agent
   works. No mouse emulation — the agent acts on the application, not the
   screen.
4. **Headless agent**: an agent processes files end-to-end with the application
   running with no GUI at all.

## Fixed constraints (project-owner decisions — design within them)

- Language: Rust. Deliverable shape: a cargo **workspace** with uncoupled
  crates; the GUI must be replaceable without touching core logic.
- Platforms: Linux, macOS, Windows native desktop. A web client is out of scope
  (a webview embedded in the app is allowed in principle but the project owner
  prefers no JavaScript at all).
- Architecture pattern: a **central session service** ("the application") owns
  all state and behavior; GUI, CLI, and agents are clients over an RPC protocol.
  The owner has chosen JSON-RPC 2.0 as the wire protocol, with a thin MCP (Model
  Context Protocol) adapter for MCP-capable agents; suggest concrete Rust crates
  but justify them.
- Long jobs: non-blocking, listable, and killable by any client; they may die
  when the session process exits (no persistence across restarts required).
- Implication of mode 3: state a second client must observe or change —
  including selection and viewport/view state — lives in the session core, not
  in the GUI.

## Candidate GUI frameworks (evaluate all five, recommend one)

- **egui/eframe** — immediate mode, winit, glow/wgpu backends
- **iced** — Elm architecture (Model/Message/Update + Task/Subscription), wgpu;
  note: ~single lead maintainer, slow breaking releases
- **Tauri 2** — Rust core + OS webview frontend (JS unavoidable)
- **Slint** — declarative `.slint` DSL compiled to Rust; GPLv3 OR royalty-free
  OR commercial licensing
- **Dioxus 0.8** — React-like signals/rsx; desktop renderer is a webview; a
  separate pure-Rust renderer (blitz + Vello) exists but is alpha

Weigh at minimum: rendering thousands of custom 2D objects efficiently;
delivering server-push events into the UI loop; async/long-job integration;
cross-platform maturity on all three OSes; maintenance/bus-factor risk;
licensing; and how well "GUI is just a protocol client" fits the framework's
idioms.

## What to deliver

1. **Workspace layout**: the crates, their responsibilities, and the dependency
   rules between them (which crate may depend on which, and why).
2. **Session core design**: where state lives, the concurrency model (actor
   loop? shared state? which async runtime?), how long-running jobs are
   spawned/observed/cancelled, and how state changes are published to all
   connected clients (including late-joining / reconnecting ones).
3. **Protocol design**: JSON-RPC 2.0 method/notification surface (name ~15
   methods that cover the four modes), framing and transport (Unix socket?
   TCP?), versioning/capability negotiation, and how a CLI `--json` output mode
   and the MCP tool surface are derived from it.
4. **GUI recommendation**: one of the five frameworks, with the concrete
   rendering strategy for thousands of objects and how pushed events drive
   repaints; state your top risk and its mitigation.
5. **Critique the premises**: where would you deviate from the fixed constraints
   above if you were free, and why? Name one way this whole architecture
   commonly goes wrong.
6. **MVP plan**: 3–4 milestones that de-risk the design, each testable
   headlessly in CI.

Be specific enough that a senior Rust engineer could start milestone 1 without
another design round. Prefer tables and short sections over prose.
