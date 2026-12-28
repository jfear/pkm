---
status: growing
tags: [tooling, research]
updated: 2026-12-28
---

# egui — the immediate-mode escape hatch for custom 2D drawing

> TL;DR: pure-Rust immediate-mode GUI (egui + eframe) whose demand-driven
> repaint + thread-safe `Context` + custom-`Painter` model is unusually well
> suited to a "server pushes state, we draw thousands of objects" app — at the
> cost of per-frame CPU layout and pre-1.0 churn.

- Author: Emil Ernerfeldt (Rerun); broad contributor base
- Kind: repo
- Canonical URL: <https://github.com/emilk/egui>
- Accessed: 2026-12-28 (shallow clone, v0.38.1, MSRV 1.95, MIT OR Apache-2.0)

## Summary (their claims, their framing)

- egui is a *pure* transform[^egui]:
  `RawInput → FullResponse → ClippedPrimitive` — it owns no event loop; `eframe`
  (winit + glow/wgpu) is the official app shell, same code native and web
  (`ARCHITECTURE.md`, `crates/eframe/src/epi`). Crate ladder: `emath` → `epaint`
  (shapes/text tessellated to textured triangles) → `egui`; integrations
  `egui-winit`, `egui-wgpu`, `egui_glow` (`ARCHITECTURE.md`).
- Immediate mode: the whole UI re-runs every frame; retained interaction state
  is keyed by caller-supplied IDs. Repaint is on demand
  (`Context::request_repaint`), so an idle app costs zero CPU; the README warns
  long scrollbacks are slow — lay out only what is in view (`README.md` "Why
  immediate mode", "CPU usage").
- `Context` is `Arc<RwLock<..>>` and cheap-clone: background threads call
  `request_repaint()`; eframe plumbs it through winit's `EventLoopProxy`
  (`crates/egui/src/context.rs`, `crates/eframe/src/native/run.rs`).
- Custom drawing is first-class: `Ui::allocate_painter` gives an interactive
  canvas; `Painter::add(Shape)` with `Rect/Circle/Path/Text/Mesh`;
  `Shape::Callback` injects your own GPU pass with correct viewport/scissor
  (`crates/egui/src/painter.rs`, `crates/epaint/src/shapes/`). `egui::Scene`
  (0.31+) is a built-in pan/zoom coordinate space.
- An in-repo example runs eframe + a tokio `LocalSet` on the UI thread
  (`examples/external_eventloop_async/`), i.e. async clients wake the UI
  directly; CPU work via `spawn_blocking`.
- Health: monthly-to-quarterly releases for 3+ years
  (`crates/eframe/CHANGELOG.md`); but CONTRIBUTING describes a solo lead and
  CODEOWNERS has two entries; `App::update` → `logic`+`ui` renamed in 0.34 —
  expect breaking churn; `egui_plot` moved to its own repo.

## My take (my claims, linked to my notes)

- For [[daemon-core-many-clients-pattern]] GUIs this is the lowest-friction
  native option: push events drain a channel at the top of `ui()`, then repaint
  — no framework-level state machine to fight (see [[session-core-app]] design
  notes).
- The performance contract is explicit: you cull to viewport, you batch shapes,
  and past ~tens of thousands of primitives you escalate to a `PaintCallback`
  wgpu pass. No GPU instancing in `egui-wgpu` today — the escape hatch is the
  plan, not an optimization.
- Risks are organizational (bus factor, 0.x churn), not technical; pin versions
  and budget upgrade work.

## References

[^egui]: egui repository — <https://github.com/emilk/egui> (checked 2026-12-28
    against a shallow clone of v0.38.1; file paths above are repo-relative).
