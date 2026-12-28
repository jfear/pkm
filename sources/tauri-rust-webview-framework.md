---
status: growing
tags: [tooling, research]
updated: 2026-12-28
---

# Tauri — a Rust shell whose entire product is the JS bridge

> TL;DR: mature, well-governed framework pairing a Rust core with an OS webview
> frontend; its binary IPC and plugin system are excellent, but the UI *must* be
> HTML/JS — a fatal flaw for a native-Rust genomics viewer unless an existing JS
> viz library (IGV.js) is the reason to ship one.

- Author: Tauri Programme, Commons Conservancy; sponsor CrabNebula
- Kind: repo
- Canonical URL: <https://github.com/tauri-apps/tauri>
- Accessed: 2026-12-28 (shallow clone, tauri 2.13.1, MIT OR Apache-2.0, MSRV
  1.92)

## Summary (their claims, their framing)

- One native process[^tauri]: Rust binary owning a tao window hosting the OS
  webview — WebView2 (Windows), WKWebView (macOS), WebKitGTK 4.1 (Linux);
  content is served via a custom protocol, no bundled browser
  (`ARCHITECTURE.md`, `crates/tauri-runtime-wry/Cargo.toml`).
- Three JS⇄Rust mechanisms: `#[tauri::command]` request/response,
  `emit`/`listen` events, and `tauri::ipc::Channel` for streamed one-to-many
  messages; both directions support **raw bytes** (`InvokeResponseBody::Raw`) to
  skip JSON, with eval-vs-fetch size tuning per engine
  (`crates/tauri/src/ipc/{command,channel}.rs`).
- Long jobs: async commands on tokio, `spawn_blocking` for CPU work, progress
  via channel or events (`crates/tauri/src/async_runtime.rs`,
  `examples/api/src-tauri/src/cmd.rs`).
- Security model: capability JSON files allow/deny commands per window with
  scopes, enforced by a runtime `Authority`
  (`crates/tauri/src/ipc/authority.rs`).
- Health: 201 releases to 2.13.1, broad rotating contributor base, foundation
  governance — the most institutionally durable of the five.

## My take (my claims, linked to my notes)

- Webviews can't open Unix sockets: every byte from the session daemon crosses
  Rust→IPC→JS, so the session-core app's event stream gets serialized twice.
  Manageable with raw-byte channels + client-side culling, but it is pure
  overhead a native renderer doesn't pay.
- The decisive quote from the source audit: Tauri provides **no
  content-rendering API** — a webview-less mode is just an "unstable" bare
  window; at that point use winit directly.
- Where Tauri *does* win: if the plan were to reuse IGV.js/d3 (the web
  genomics-viz ecosystem), it is a thin native shell around exactly that. That
  trade (mature governance vs. the JS tax the owner wants to avoid) is the one
  framed in [[rust-gui-framework-tradeoffs]].
- Linux caveat that matters here: WebKitGTK is the historically weakest engine
  and ties distro packaging to `webkit2gtk-4.1`.

## References

[^tauri]: Tauri repository — <https://github.com/tauri-apps/tauri> (checked
    2026-12-28 against a shallow clone of 2.13.1; file paths above are
    repo-relative).
