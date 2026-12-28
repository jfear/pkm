---
status: growing
tags: [tooling, research]
updated: 2026-12-28
---

# iced — Elm architecture with the best async plumbing of the five

> TL;DR: retained Elm-style Rust GUI (Model/Message/View/Update) whose
> `Subscription`/`Task` APIs are the closest match of the five to a socket-fed,
> job-running client app — offset by slow releases, ground-up API churn, and a
> one-person bus factor.

- Author: Héctor Ramón Jiménez (hecrj), small core team; sponsored by Kraken
- Kind: repo
- Canonical URL: <https://github.com/iced-rs/iced>
- Accessed: 2026-12-28 (shallow clone, 0.15.0-dev / stable 0.14.0, MIT, MSRV
  1.93)

## Summary (their claims, their framing)

- Elm architecture[^iced]: state + messages + `update -> Task` +
  `view -> Widget`;
  `iced::application(boot, update, view).subscription(...).run()`
  (`src/application.rs`, `program/src/lib.rs`).
- Async is native: `Task::future/abortable` for on-demand work (cancellable —
  exactly what long jobs need) and `Subscription` for standing streams whose
  lifecycle is declarative: stop returning a subscription and the runtime kills
  its stream (`runtime/src/task.rs`, `futures/src/subscription.rs`).
- A first-party websocket example implements the daemon-client pattern: connect
  loop with backoff, frames as messages, bidirectional control via an
  `mpsc::Sender` handed back in a `Connected` message
  (`examples/websocket/src/echo.rs`). Tokio executor behind a feature flag
  (`futures/src/backend/native/tokio.rs`).
- Rendering: wgpu primary, new `vello-cpu` software fallback; reactive rendering
  (redraw on request) since 0.14; custom drawing via `canvas` widget with
  `canvas::Cache`, or raw `Mesh::Indexed` + `mesh::Cache` that keeps vertex
  buffers resident on the GPU (`graphics/src/mesh.rs`, `wgpu/src/triangle.rs`,
  `widget/src/canvas.rs`).
- Health: minor releases every 7–15 months; 0.15-dev removed `Sandbox` and is a
  ground-up API change; README self-describes as "experimental"; pins git forks
  of winit/cosmic-text/cryoglyph (`Cargo.toml`).

## My take (my claims, linked to my notes)

- For [[daemon-core-many-clients-pattern]], iced's control-plane ergonomics beat
  egui: a session socket is literally `Subscription::run` and progress is just
  another `Message`. The [[session-core-app]] decision turned on the *render
  plane* instead, where egui's immediate-mode canvas is more direct.
- The mesh-cache path is the serious answer to "thousands of objects": one
  batched vertex pass per frame, no per-interval widget `Tree` (widget-per-
  object is the documented anti-pattern of any retained toolkit).
- Strategic risk is real: single lead author + breaking releases (0.12→0.13→
  0.14 all breaking, 0.15 again) means the GUI layer must be a thin, replace-
  able crate — which [[session-core-architecture]] enforces anyway.

## References

[^iced]: iced repository — <https://github.com/iced-rs/iced> (checked 2026-12-28
    against a shallow clone of 0.15.0-dev; file paths above are repo-relative).
