---
status: growing
tags: [tooling, research]
updated: 2027-01-01
---

# Rust GUI frameworks, 2026: pick for the render plane, not the widgets

> TL;DR: for a data-visualization app that is a *client of a session daemon*,
> the widgets are easy everywhere — the decision is (a) how thousands of
> custom-drawn objects get on screen and (b) how pushed events wake the UI.

> Ranking for that job: egui > iced > Slint > Dioxus-native >
> Tauri/Dioxus-desktop.

## The matrix (from source audits, Dec 2026)

  |                      | egui 0.38                                                 | iced 0.14/0.15-dev                                    | Slint 1.19                                                             | Dioxus 0.8-alpha                            | Tauri 2.13                                          |
  | ---                  | ---                                                       | ---                                                   | ---                                                                    | ---                                         | ---                                                 |
  | Paradigm             | immediate                                                 | Elm                                                   | declarative DSL + props                                                | React-like signals                          | web frontend                                        |
  | JS in the app        | none                                                      | none                                                  | none                                                                   | desktop: yes; native: none                  | yes (mandatory)                                     |
  | Custom canvas        | `Painter` + `Scene` pan/zoom; `PaintCallback` wgpu escape | `canvas` widget + GPU-resident `mesh::Cache`          | `Path` batching, off-thread pixel `Image`, GL/wgpu notifier            | SVG-in-rsx; native custom-widget; no canvas | any web tech (d3/IGV.js)                            |
  | Push events → UI     | clone `Context`, `request_repaint()`                      | `Subscription` stream → `Message` (lifecycle-managed) | `invoke_from_event_loop`                                               | channel → `Signal` via `use_coroutine`      | Rust proxies socket → `emit`/`Channel` (double hop) |
  | Long async jobs      | DIY (tokio example in-repo)                               | `Task::abortable` — built-in cancel                   | `spawn_local` + threads                                                | `use_action`/tokio                          | `spawn_blocking` + channel                          |
  | Thousands of objects | cull + batch shapes; escalate to own GPU pass             | one batched mesh pass; widget-per-object is the trap  | virtualized rows proven (billions); dense per-item drawing is the trap | unproven at scale either path               | engine-dependent; Linux WebKitGTK weakest           |
  | License              | MIT/Apache                                                | MIT                                                   | GPL-3 OR royalty-free OR commercial                                    | MIT/Apache                                  | MIT/Apache                                          |
  | Bus factor           | solo lead + community                                     | solo lead                                             | company (SixtyFPS)                                                     | small funded team                           | foundation + sponsor                                |
  | Release risk         | 0.x churn, frequent                                       | 7–15-month breaking minors                            | stable 1.x, ~2-month                                                   | alpha in main                               | very mature                                         |

## Decision rules

- **Own your pixels, driven by pushed state** → egui
  ([[egui-immediate-mode-rust-gui]]): repaint-on-demand means the daemon-push
  pattern costs one channel drain per frame; the escape hatch to a custom wgpu
  pass is documented and used in the wild. Immediate mode's CPU tax is bounded
  by viewport culling, which a genome browser needs anyway.
- **Prefer explicit state machines over per-frame re-runs** → iced
  ([[iced-elm-rust-gui]]): strictly best async/subscription ergonomics; take the
  churn risk knowingly.
- **Mostly standard widgets + occasional plots** → Slint
  ([[slint-declarative-ui-toolkit]]); accept GPL or pay.
- **Already have (or want) the JS viz ecosystem** → Tauri
  ([[tauri-rust-webview-framework]]) or Dioxus desktop
  ([[dioxus-react-like-rust-ui]]) — at that point consider whether a plain
  browser + local server serving the same JSON-RPC is simpler still.
- Framework choice is survivable only if the GUI is one thin crate over the
  protocol; enforced by the session-core architecture.

## Related

- [[session-core-rust-architecture]] — the daemon side of this design: how the
  pushed events and snapshots this ranking consumes actually get produced and
  healed
- [[egui-immediate-mode-rust-gui]] — lowest-friction render plane for a
  daemon-pushed client
- [[iced-elm-rust-gui]] — subscription-driven alternative with built-in async
- [[tauri-rust-webview-framework]] — JS-ecosystem path and its IPC tax
- [[igv-desktop]] — the workload this ranking was built for: a mature genome
  browser's paint cycle (viewport-keyed reload, pull-based loading, deferred
  repaint while data is in flight)

## References

Framework claims above are from the five `sources/` notes linked inline, each
audited against a shallow clone of the repository on 2026-12-28:
[[egui-immediate-mode-rust-gui]], [[iced-elm-rust-gui]],
[[tauri-rust-webview-framework]], [[slint-declarative-ui-toolkit]],
[[dioxus-react-like-rust-ui]].
