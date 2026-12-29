# punkWeb 1.0

**punkWeb 1.0** — A 100% native, zero-dependency Linux web browser & engine written from scratch in [**punk**](https://github.com/punklang-dev/punk).

- **0 `libc`**, **0 `libX11`**, **0 `curl`**, **0 OpenSSL**, **0 `libpng`**, **0 `zlib`**, **0 `libjpeg`**, **0 `librsvg`**, **0 FreeType**, **0 V8/QuickJS**
- Compiles to a single **~444 KB** static x86-64 ELF64 binary (`ldd` → *not a dynamic executable*)
- **0.0% CPU idle** (blocking Linux X11 socket event loop)

## Architecture (All 3 Phases — 100% Native `punk`)
- **Phase 1 — DOM, CSS Cascade & Layout (`dom.pnk`, `css.pnk`, `layout.pnk`)**:
  - Real HTML5 DOM tree (SoA arena, void elements, RAWTEXT `<script>`/`<style>`, auto-closing tags, full UTF-8/Latin-1 decoding).
  - CSS Cascade engine supporting tag, `.class`, `#id`, comma-separated selectors, `<style>`, external `<link rel="stylesheet">`, inline `style="..."`, and HTML `bgcolor`.
  - 2-Pass Blink/WebKit-style **Layout Tree → Z-Order Paint Tree** with **Box Model** (`width`, `max-width`, `padding`, `margin`, `border`, `border-radius`, `background-color`), **Flexbox** (`display: flex`), and **Real HTML Tables** (`<table>`/`<tr>`/`<td>`).
- **Phase 2 — Native Media & Vector Graphics (`svg.pnk`, `png.pnk`, `jpeg.pnk`)**:
  - **SVG (`svg.pnk`)**: Native vector parser & rasterizer (`viewBox`, `<rect>`, `<circle>`, `<line>`, `<polygon>`, `<path d="M/L/H/V/C/Q/Z">` with Bézier tessellation & scanline polygon fill).
  - **PNG (`png.pnk`)**: RFC 1950/1951 DEFLATE/INFLATE + Gray/RGB/RGBA/Indexed `PLTE+tRNS` + all 5 scanline filters.
  - **JPEG (`jpeg.pnk`)**: Baseline JPEG (SOF0) with DQT, DHT, ZigZag, 8×8 integer IDCT, YCbCr→RGB.
- **Phase 3 — Native JavaScript Interpreter & Live DOM API (`js.pnk`)**:
  - `var`/`let`/`const`, numbers, strings, arithmetic, string concatenation, `if`, `document.getElementById()`, `document.querySelector()`, `document.title`, `.textContent`/`.innerHTML`, `.style.color`/`.backgroundColor`/`.display`, inline `<script>` execution, and live interactive `onclick="..."` handlers.
- **Networking & Typography (`net.pnk`, `font.pnk`)**:
  - DNS RFC 1035 over UDP, TLS 1.3 (X25519 + ChaCha20-Poly1305 + SHA-256/HKDF), HTTP/1.1 redirects + chunked encoding.
  - `punkSans` native SDF anti-aliased proportional vector font.
  - Chrome-style Multi-Tab UI (`+` / `×`), Light/Dark mode, dynamic full-screen resize, built-in `punk://demo` interactive engine showcase.

## Build & Run
```bash
punkc punkweb.pnk punkweb
./punkweb "$XAUTHORITY"
```

## License
Dual-licensed under **MIT OR Apache-2.0**.
