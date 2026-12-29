<div align="center">

# punkWeb

**Two Editions in One Repo:**
1. **`punkWeb 2.0` (Daily Driver)** — Full modern web browser (100% Chrome/Safari-grade HTML5, CSS3, ES2024 JS, YouTube, Gmail, WebGL, DevTools, Ad-Blocker, Private Tabs) powered by low-RAM **WebKit2 4.1 + GTK3** and a zero-`libc` `punk` core.
2. **`punkWeb 1.0 Native` (0-Dependency Engine)** — 100% pure `punk` browser engine (**442 KB** static ELF64, **0 `libc`**, **0 OpenSSL**, **0 V8**, **0 `librsvg`**) with native DNS + TLS 1.3 + HTML5 DOM + CSS Cascade + Flexbox/Tables + SVG/PNG/JPEG + JS.

</div>

---

## Edition 1: `punkWeb 2.0` (Full Modern Browser — Low RAM & Fast)

Built for real daily browsing with full compatibility on Google, DuckDuckGo, YouTube, GitHub, Gmail, and every modern web app — without Chrome's RAM bloat or telemetry:

- **Unlimited Tabs**: `Ctrl+T` new tab, `Ctrl+W` close, drag-to-reorder, popups open in tabs.
- **Private / Incognito Tabs**: `Ctrl+Shift+N` (ephemeral WebKit context — zero cookies/history).
- **Smart Omnibox**: `Ctrl+L` — type a URL (`github.com`) or any search query.
- **Built-in Ad & Tracker Blocker**: Toggleable Shield button with live blocked request counter.
- **Persistent Bookmarks Bar**: Star (`☆`/`★`) any page, saved to `~/.config/punkweb/bookmarks.json`.
- **Full Power-User Tools**: Find in Page (`Ctrl+F`), Zoom (`Ctrl++`/`Ctrl+-`/`Ctrl+0`), DevTools Inspector (`F12` / `Ctrl+Shift+I`), Download Manager (`~/Downloads`), Dark & Light UI themes.

### Run `punkWeb 2.0`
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

### Build & Run `punkWeb 1.0 Native`
```bash
../punk/punkc punkweb.pnk punkweb
./punkweb "$XAUTHORITY"
```

---

## License

Dual-licensed under **MIT OR Apache-2.0**.
