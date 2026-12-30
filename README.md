<div align="center">

# punkWeb 2.2

**Two Editions in One Repo:**
1. **`punkWeb 2.2` (Daily Driver)** — Ultra-lightweight modern web browser (100% Chrome/Safari-grade HTML5, CSS3, ES2024 JS, YouTube, Gmail, WebGL, DevTools, **125+ EasyList/EasyPrivacy Ad & Tracker Engine with per-site allowlist**, **persistent History + Omnibox Autocomplete**, **Session Restore**, Zoom pill, Private Tabs, Dark/Light themes, Live RAM telemetry, and `.deb` packaging) powered by **WebKit2 4.1 + GTK3** and a zero-`libc` **`punk 0.7.0`** core.
2. **`punkWeb 1.0 Native` (0-Dependency Engine)** — 100% pure `punk` browser engine (**~437 KB** static ELF64 compiled with **`punk 0.7.0`**, **0 `libc`**, **0 OpenSSL**, **0 V8**, **0 `libX11`**, **0 `librsvg`**) with native DNS + TLS 1.3 + HTML5 DOM + CSS Cascade + Flexbox/Tables + SVG/PNG/JPEG + JS.

</div>

---

## Edition 1: `punkWeb 2.2` (Full Modern Browser — Low RAM & Fast)

Built for real daily browsing with full compatibility on Google, DuckDuckGo, YouTube, GitHub, Gmail, and every modern web app — without Chrome's RAM bloat or telemetry:

- **Chrome-Style Scrollable Top Tab Strip & Session Restore**: Unlimited tabs, middle-click to close, `Ctrl+Shift+T` reopen closed tabs, jump by number (`Ctrl+1..9`), and automatic **Session Restore** (`~/.config/punkweb/session.json`) on restart.
- **Persistent History & Smart Omnibox Autocomplete**: Records visited sites in `~/.config/punkweb/history.json`, offers instant `Gtk.EntryCompletion` dropdown suggestions matching both titles and URLs from bookmarks & history, plus a `Ctrl+H` History Manager dialog.
- **125+ EasyList / EasyPrivacy Ad, Tracker & Crypto-Miner Shield**: Blocks programmatic ad networks, analytics/session-replay trackers, telemetry beacons, and browser crypto-miners. Left-click the Shield pill to toggle; **right-click** to allowlist/re-enable the current site (`~/.config/punkweb/allowlist.json`).
- **Private / Incognito Tabs (`Ctrl+Shift+N`)**: Ephemeral WebKit context — zero cookies, localStorage, history, or session saved.
- **Zoom Pill, Safe Downloads & Styled Error Pages**: Clickable zoom badge (`110%` -> click to reset to `100%`), automatic filename sanitization & collision deduplication into `~/Downloads`, and theme-aware offline/DNS error pages.
- **Installable Debian/Ubuntu `.deb` Package**: Build a native desktop package with `./build_deb.sh` (includes `/usr/bin/punkweb`, zero-`libc` `punkweb_core`, `.desktop` entry, and Mohawk SVG icon).

### Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+T` / `Ctrl+W` | New Tab / Close Active Tab |
| `Ctrl+Shift+T` | Reopen Last Closed Tab |
| `Ctrl+Shift+N` | New Private / Incognito Tab |
| `Ctrl+H` | Open Browsing History Manager |
| `Ctrl+Tab` / `Ctrl+Shift+Tab` | Next / Previous Tab |
| `Ctrl+1` … `Ctrl+8` / `Ctrl+9` | Jump to Tab 1–8 / Last Tab |
| `Ctrl+L` | Focus & Select Omnibox (with Autocomplete) |
| `Ctrl+R` / `F5` | Reload / Stop |
| `Ctrl+F` / `Esc` | Find in Page / Close Find Bar |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Zoom In / Out / Reset (100%) |
| `Alt+Left` / `Alt+Right` | Back / Forward |
| `F11` / `F12` (`Ctrl+Shift+I`) | Fullscreen / Web Inspector DevTools |

### Run or Install `punkWeb 2.2`
```bash
# Run directly
./punkweb_ui.py https://www.google.es

# Or build & install the .deb package on Debian/Ubuntu
./build_deb.sh
sudo apt install ./punkweb_2.2.0_amd64.deb

# Run headless unit tests (EasyList, History, Session Restore, Safe Downloads)
python3 test_punkweb.py
```
*(Requires system `gir1.2-webkit2-4.1` and `python3-gi`, preinstalled on most Linux desktops.)*

---

## Edition 2: `punkWeb 1.0 Native` (100% Pure `punk`, 0 External Libraries)

Every layer written from scratch in [`punk`](https://github.com/punklang-dev/punk) (`ldd` → *not a dynamic executable*):
- `net.pnk`: Native DNS RFC 1035 + TLS 1.3 (X25519 + ChaCha20-Poly1305) + HTTP/1.1
- `dom.pnk` + `css.pnk` + `layout.pnk`: HTML5 DOM tree, CSS Cascade, Box Model, Flexbox & Tables
- `svg.pnk` + `png.pnk` + `jpeg.pnk` + `font.pnk`: Native vector SVG, DEFLATE PNG, Baseline JPEG & `punkSans` SDF font
- `js.pnk`: Native JS interpreter with live DOM API (`getElementById`, `onclick`)

### Build & Run `punkWeb 1.0 Native` (with `punk 0.7.0`)
```bash
punk punkweb.pnk punkweb
ldd punkweb          # -> not a dynamic executable (0 libc, ~437 KB)
./punkweb "$XAUTHORITY"
```

---

## Ecosystem

- [**`punk`**](https://github.com/punklang-dev/punk) — Core language, 4-phase optimizing self-hosted compiler (`0.7.0`, x86-64 + ARM64 + UEFI + ESP32-C3) & `LLMS.txt`
- [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) — 21 curated examples (DOOM 3D, Breakout, `ByteBuf` CRC-32, ARM64 ELF64, TCO/SIMD)
- [**`punkOS`**](https://github.com/punklang-dev/punkOS) — 102 KB bootable bare-metal UEFI OS with real FAT32, Ethernet TCP/IP+HTTP, 4 themes & 7 apps
- [**Official Website**](https://punklang-dev.github.io) — Benchmarks, interactive overview & 1-line installer

## License

Dual-licensed under **MIT OR Apache-2.0**.
