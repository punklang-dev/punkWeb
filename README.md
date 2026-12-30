<div align="center">

# punkWeb

**Two Editions in One Repo:**
1. **`punkWeb 2.1` (Daily Driver)** — Ultra-lightweight modern web browser (100% Chrome/Safari-grade HTML5, CSS3, ES2024 JS, YouTube, Gmail, WebGL, DevTools, Ad-Blocker, Private Tabs, Dark/Light themes & Live RAM meter) powered by **WebKit2 4.1 + GTK3** and a zero-`libc` `punk 0.6.0` core.
2. **`punkWeb 1.0 Native` (0-Dependency Engine)** — 100% pure `punk` browser engine (**~435 KB** static ELF64 compiled with **`punk 0.6.0`**, **0 `libc`**, **0 OpenSSL**, **0 V8**, **0 `libX11`**, **0 `librsvg`**) with native DNS + TLS 1.3 + HTML5 DOM + CSS Cascade + Flexbox/Tables + SVG/PNG/JPEG + JS.

</div>

---

## Edition 1: `punkWeb 2.1` (Full Modern Browser — Low RAM & Fast)

Built for real daily browsing with full compatibility on Google, DuckDuckGo, YouTube, GitHub, Gmail, and every modern web app — without Chrome's RAM bloat or telemetry:

- **Chrome-Style Scrollable Top Tab Strip**: Unlimited tabs, middle-click to close, reopen closed tabs, jump by number, popups open as tabs.
- **Private / Incognito Tabs**: Ephemeral WebKit context — zero cookies, localStorage, or history saved.
- **Smart Omnibox**: Type any URL (`github.com`) or search query, with live HTTPS lock indicator and one-click bookmarking (`☆`/`★`).
- **Built-in Ad & Tracker Blocker**: Toggleable Shield pill with live blocked-request counter.
- **Safe Downloads & Styled Error Pages**: Automatic filename sanitization & collision deduplication into `~/Downloads`, plus theme-aware offline/DNS error pages with Retry.
- **Dark & Light Themes + Live UI RAM Badge**: Switch themes in one click and monitor real-time memory usage in the status bar.

### Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+T` / `Ctrl+W` | New Tab / Close Active Tab |
| `Ctrl+Shift+T` | Reopen Last Closed Tab |
| `Ctrl+Shift+N` | New Private / Incognito Tab |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | Next / Previous Tab |
| `Ctrl+1` … `Ctrl+8` / `Ctrl+9` | Jump to Tab 1–8 / Last Tab |
| `Ctrl+L` | Focus & Select Omnibox |
| `Ctrl+R` / `F5` | Reload / Stop |
| `Ctrl+F` / `Esc` | Find in Page / Close Find Bar |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Zoom In / Out / Reset |
| `Alt+Left` / `Alt+Right` | Back / Forward |
| `F11` / `F12` (`Ctrl+Shift+I`) | Fullscreen / Web Inspector DevTools |

### Run `punkWeb 2.1`
```bash
./punkweb_ui.py https://www.google.es
```
*(Requires system `gir1.2-webkit2-4.1` and `python3-gi`, preinstalled on most Linux desktops.)*

---

## Edition 2: `punkWeb 1.0 Native` (100% Pure `punk`, 0 External Libraries)

Every layer written from scratch in [`punk`](https://github.com/punklang-dev/punk) (`ldd` → *not a dynamic executable*):
- `net.pnk`: Native DNS RFC 1035 + TLS 1.3 (X25519 + ChaCha20-Poly1305) + HTTP/1.1
- `dom.pnk` + `css.pnk` + `layout.pnk`: HTML5 DOM tree, CSS Cascade, Box Model, Flexbox & Tables
- `svg.pnk` + `png.pnk` + `jpeg.pnk` + `font.pnk`: Native vector SVG, DEFLATE PNG, Baseline JPEG & `punkSans` SDF font
- `js.pnk`: Native JS interpreter with live DOM API (`getElementById`, `onclick`)

### Build & Run `punkWeb 1.0 Native` (with `punk 0.6.0`)
```bash
../punk/punkc punkweb.pnk punkweb
ldd punkweb          # -> not a dynamic executable (0 libc, ~435 KB)
./punkweb "$XAUTHORITY"
```

---

## Ecosystem

- [**`punk`**](https://github.com/punklang-dev/punk) — Core language, 4-phase optimizing self-hosted compiler (`0.6.0`) & 9-chapter documentation
- [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) — 19 curated examples (DOOM 3D, Breakout, TCO/SIMD, Mandelbrot, ESP32)
- [**`punkOS`**](https://github.com/punklang-dev/punkOS) — 62 KB bootable UEFI x86-64 graphical OS

## License

Dual-licensed under **MIT OR Apache-2.0**.
