---
status: growing
tags: [tooling, research]
updated: 2026-12-28
---

# Dioxus — React in Rust, with a pure-Rust renderer that isn't ready yet

> TL;DR: signals + `rsx!` with the pleasantest state model of the five; the
> mature desktop path is a webview (JS engine included), and the JS-free
> `dioxus-native` (blitz + Vello) is alpha — promising architecture, not yet a
> production GUI for thousands of objects.

- Author: Dioxus Labs (small full-time team; FutureWei, Satellite.im backing)
- Kind: repo
- Canonical URL: <https://github.com/DioxusLabs/dioxus>
- Accessed: 2026-12-28 (shallow clone, 0.8.0-alpha.4, MIT OR Apache-2.0, MSRV
  1.96.1)

## Summary (their claims, their framing)

- Template-based VirtualDom[^dioxus]: `rsx!` compiles static templates + dynamic
  slots; only dirty scopes re-diff (`packages/vdom`,
  `notes/architecture/01-CORE.md`).
- Reactivity: `Signal`/`Memo`/`Global` over generational boxes; hooks
  `use_signal`, `use_memo`, `use_coroutine` — the last built specifically for
  "interact with an event loop or asynchronous code" via channels
  (`packages/signals`, `packages/hooks/src/use_coroutine.rs`).
- Renderer chosen by crate feature: web (WASM), **desktop (wry webview — ships a
  JS interpreter, `packages/desktop/src/js`)**, liveview, and **native** — a
  pure-Rust pipeline `VirtualDOM → blitz DOM → layout → Vello GPU` or Skia
  (`packages/native/Cargo.toml`), labeled "Experimental Native Renderer" in the
  README; CSS is a 2.1-subset; blitz at 0.3.0-beta.
- Desktop launch wraps a tokio multi-thread runtime around the tao event loop;
  background tasks never block the UI; a websocket-chat example shows the
  channel→Signal push pattern (`packages/desktop/src/launch.rs`,
  `examples/01-app-demos/websocket_chat.rs`).
- Scaling gaps found in-repo: no `<canvas>` from pure Rust, no built-in
  virtualization anywhere; SVG-in-rsx at thousands of nodes stresses both the
  DOM path and mutation IPC; zero in-repo benchmarks at scale.

## My take (my claims, linked to my notes)

- Two honest futures for Dioxus in the session-core app: either the webview
  renderer (accept the JS tax that Tauri also imposes —
  [[tauri-rust-webview-framework]] — for a React-like authoring model), or bet
  the app's GUI layer on an alpha renderer. Both fail the "cleanest way to draw
  thousands of intervals from Rust" bar.
- Worth re-evaluating in a year: `dioxus-native` + Vello is architecturally the
  most interesting pure-Rust bet (web paradigms, GPU scene, no JS), and the
  headless "render UI into my own wgpu texture" integration
  (`examples/10-integrations/native-headless`) is a genuinely novel escape
  hatch.
- Its signals model is the benchmark for ergonomics; egui's per-frame re-run is
  the opposite extreme and [[iced-elm-rust-gui]]'s Message enum sits between —
  see [[rust-gui-framework-tradeoffs]].

## References

[^dioxus]: Dioxus repository — <https://github.com/DioxusLabs/dioxus> (checked
    2026-12-28 against a shallow clone of 0.8.0-alpha.4; file paths above are
    repo-relative).
