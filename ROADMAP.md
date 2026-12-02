# Roadmap

🇧🇷 [Português](ROADMAP.pt-BR.md)

Proton today reuses the Chromium-based browser already installed on the user's machine. That keeps it tiny
(no bundled engine), but it also means we depend on whatever browser is there. This page records where we want to go.
Ideas and PRs are welcome — comment on the roadmap issue or open a new one.

## Near term

- Linux/macOS hardening: Wayland support for window control, real-desktop CI checks.
- Optional packaging helpers (PyInstaller recipe) for shipping a Proton app as a single executable.
- Typed, documented JavaScript API (`proton.*`) and more page → Python helpers.

## Long term: a "Proton runtime" (Electron-style)

Goal: an own, self-contained window runtime so apps do not depend on a user-installed browser and get
full control (no URL bar by construction, custom menus, tray icon, native dialogs, reliable window events).

Options considered:

| Option | Pros | Cons |
|---|---|---|
| **System WebView** (WebView2 on Windows, WebKitGTK on Linux, WKWebView on macOS), like `pywebview`/Tauri | Tiny, native, no extra download, real window API | Different engines per OS, more per-platform code |
| **CEF** (Chromium Embedded Framework) via Python bindings | Same engine everywhere, full control | Large (~100+ MB), binding maintenance |
| **Bundled Chromium + Node.js shell** (Electron-like) | Most powerful, Node ecosystem | Largest; the user asked for Node.js: a Node-based shell talking to Python over the same WebSocket protocol is feasible |

Suggested path:

1. Define the window **backend interface** (already started with `Window` in `proton/window.py`) as a stable, documented contract.
2. Add an experimental **WebView backend** that replaces the browser launch and window control, keeping `main.js` and the protocol unchanged.
3. Evaluate a **Node.js/Electron shell** as another backend: it would open the same `http://127.0.0.1:<port>` page and expose native features (menus, tray, dialogs) through new protocol actions.
4. Let users pick: `Proton(path, backend="browser" | "webview" | "electron")`.

Because the page ↔ Python protocol is already independent from the browser, every backend can reuse it.
