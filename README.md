<div align="center">

# punkWeb 1.0

**A 100% Native, Zero-Dependency Web Browser & Rendering Engine written from scratch in [`punk`](https://github.com/punklang-dev/punk).**  
**444 KB Static ELF64 · 0 `libc` · 0 `libX11` · 0 OpenSSL · 0 `curl` · 0 FreeType · 0 `libpng` · 0 `libjpeg` · 0 `librsvg` · 0 V8.**

[![Binary Size](https://img.shields.io/badge/binary-444%20KB%20static%20ELF64-00c853?style=flat-square)](#build--run)
[![Idle CPU](https://img.shields.io/badge/idle%20CPU-0.0%25-2979ff?style=flat-square)](#architecture)
[![Deps](https://img.shields.io/badge/dynamic%20libs-0%20(not%20a%20dynamic%20executable)-ff5252?style=flat-square)](#build--run)
[![License](https://img.shields.io/badge/license-MIT%20%2F%20Apache--2.0-555555?style=flat-square)](#license)

</div>

---

## Architecture

Every single layer of the web stack — from DNS UDP packets and TLS 1.3 cryptography to HTML5 DOM parsing, CSS Cascade, Flexbox/Table layout, vector SVG rasterization, PNG/JPEG decoding, JavaScript execution, and X11 windowing — is implemented natively in pure `punk`:

```text
  URL Input / Click / Multi-Tab Bar (punkweb.pnk)
                         │
                         ▼
  ┌──────────────────────────────────────────────┐
  │  net.pnk — Pure Syscall Networking           │  DNS RFC 1035 (UDP) + X25519 + SHA-256/HKDF
  │            TLS 1.3 + HTTP/1.1                │  ChaCha20-Poly1305 AEAD + Redirects + Chunked
  └──────────────────────┬───────────────────────┘
                         ▼
  ┌──────────────────────────────────────────────┐
  │  dom.pnk + css.pnk — HTML5 DOM & CSS Engine  │  SoA DOM Tree + <style> + External Stylesheets
  │                      (Phase 1)               │  Tag / .class / #id Cascade + Inline style
  └──────────┬───────────────────────┬───────────┘
             ▼                       ▼
  ┌─────────────────────┐ ┌──────────────────────┐
  │ Phase 2: Media      │ │ Phase 3: js.pnk      │
  │  • svg.pnk (Vector) │ │  • Native JS Eval    │
  │  • png.pnk (INFLATE)│ │  • getElementById    │
  │  • jpeg.pnk (IDCT)  │ │  • querySelector     │
  │  • font.pnk (SDF)   │ │  • onclick mutations │
  └──────────┬──────────┘ └──────────┬───────────┘
             └───────────┬───────────┘
                         ▼
  ┌──────────────────────────────────────────────┐
  │  layout.pnk — 2-Pass Layout & Paint Engine   │  Pass 1: Box Model + Flexbox + HTML Tables
  │                                              │  Pass 2: Z-Order Viewport-Culled Paint → X11
  └──────────────────────────────────────────────┘
```

---

## Module Guide

| File | Role | Key Features |
|---|---|---|
| [**`punkweb.pnk`**](punkweb.pnk) | Browser Chrome & Event Loop | Chrome-style multi-tab bar (`+`/`×`, up to 4 tabs), Back/Forward/Reload, URL bar, bookmarks (`punk://demo`, HN, Google, Wikipedia, DuckDuckGo, GitHub), Light/Dark mode, dynamic resize (`ConfigureNotify`), 0.0% CPU blocking X11 loop. |
| [**`net.pnk`**](net.pnk) | Native Network & Crypto Stack | RFC 1035 DNS (`/etc/resolv.conf` + fallback), SHA-256, HMAC-SHA256, HKDF, X25519, ChaCha20-Poly1305, TLS 1.3 Client (`TLS_CHACHA20_POLY1305_SHA256`), HTTP/1.1 redirects & chunked decoding. |
| [**`dom.pnk`**](dom.pnk) | HTML5 DOM Tree & CSS Cascade | Flat SoA DOM arena, void tags, RAWTEXT `<script>`/`<style>`, full UTF-8/Latin-1 decoding, CSS rule parser & specificity cascade (`tag` → `.class` → `#id` → inline `style`). |
| [**`css.pnk`**](css.pnk) | CSS Color & Value Parser | `#rgb`, `#rrggbb`, `rgb()`, named colors, declaration blocks. |
| [**`layout.pnk`**](layout.pnk) | 2-Pass Layout & Paint Engine | Box Model (`width`, `max-width`, `padding`, `margin`, `border`, `border-radius`, `background-color`), Flexbox (`display: flex`), horizontal HTML tables (`<table>`/`<tr>`/`<td>`), Z-order viewport-culled painting. |
| [**`svg.pnk`**](svg.pnk) | Native Vector SVG Rasterizer | `viewBox`, `<rect>`, `<circle>`, `<line>`, `<polygon>`, `<path d="M/L/H/V/C/Q/Z">` with Bézier tessellation & scanline polygon fill. |
| [**`png.pnk`**](png.pnk) | Native PNG + DEFLATE Decoder | RFC 1950/1951 INFLATE (Stored, Fixed & Dynamic Huffman) + Gray/RGB/RGBA/Indexed `PLTE+tRNS` + all 5 scanline filters. |
| [**`jpeg.pnk`**](jpeg.pnk) | Native Baseline JPEG Decoder | SOF0, DQT, DHT, ZigZag, 8×8 integer IDCT, YCbCr→RGB (4:4:4, 4:2:2, 4:2:0, Grayscale). |
| [**`js.pnk`**](js.pnk) | Native JS Interpreter + DOM API | `var`/`let`/`const`, numbers, strings, arithmetic/concat, `if`, `document.getElementById`, `document.querySelector`, `document.title`, `.textContent`, `.innerHTML`, `.style.*`, live `onclick="..."` execution. |
| [**`font.pnk`**](font.pnk) | `punkSans` Vector Typography | 100% native SDF anti-aliased proportional vector font (body + bold headings, zero TTF/FreeType). |

---

## Build & Run

```bash
git clone https://github.com/punklang-dev/punk.git
git clone https://github.com/punklang-dev/punkWeb.git
cd punkWeb

../punk/punkc punkweb.pnk punkweb
ldd punkweb          # -> "not a dynamic executable"
./punkweb "$XAUTHORITY"
```

At launch, `punkWeb` opens **`punk://demo`** showcasing Flexbox cards, native vector SVGs, styled tables, and live interactive JavaScript `onclick` DOM mutations — and you can click any bookmark or enter any `https://` URL to browse the live web.

---

## Ecosystem

- [**`punk`**](https://github.com/punklang-dev/punk) — Core language, self-hosted compiler & 9-chapter documentation
- [**`punk-examples`**](https://github.com/punklang-dev/punk-examples) — 3D DOOM, Breakout, algorithms & systems demos
- [**`punkOS`**](https://github.com/punklang-dev/punkOS) — Bootable UEFI x86-64 graphical operating system (61 KB)

## License

Dual-licensed under **MIT OR Apache-2.0**.
