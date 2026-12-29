# punkWeb

**punkWeb 0.9** — A 100% native, zero-dependency Linux desktop web browser written from scratch in [**punk**](https://github.com/punklang-dev/punk).

- **0 `libc`**, **0 `libX11`**, **0 `curl`**, **0 OpenSSL**, **0 `libpng`**, **0 `zlib`**, **0 `libjpeg`**, **0 FreeType**
- Compiles to a single **~188 KB** static x86-64 ELF64 binary (`ldd` → *not a dynamic executable*)
- **0.0% CPU idle** (blocking Linux X11 socket event loop)

## Features (100% Native `punk`)
- **Multi-Tab Chrome-Style UI**: Up to 4 simultaneous tabs (`+` new tab, `×` close tab, per-tab URL memory), Light/Dark mode, dynamic full-screen resize (`ConfigureNotify` + `x11_blit_wh`), bookmarks bar, interactive search forms.
- **Native Networking (`net.pnk`)**: DNS RFC 1035 over UDP (`/etc/resolv.conf` + fallback), SHA-256, HMAC-SHA256, HKDF, X25519, ChaCha20-Poly1305 AEAD, TLS 1.3 Client (`TLS_CHACHA20_POLY1305_SHA256`), HTTP/1.1 with redirects and chunked transfer encoding.
- **Native Image Decoding**:
  - **PNG (`png.pnk`)**: RFC 1950/1951 DEFLATE/INFLATE (Stored, Fixed & Dynamic Huffman) + Gray/RGB/RGBA/Indexed `PLTE+tRNS` + all 5 scanline filters.
  - **JPEG (`jpeg.pnk`)**: Baseline JPEG (SOF0) with DQT, DHT, ZigZag, 8×8 integer IDCT, YCbCr→RGB, 4:4:4 / 4:2:2 / 4:2:0 / Grayscale.
- **Native CSS (`css.pnk`)**: External `<link rel="stylesheet">` fetching over TLS 1.3, `<style>` blocks, inline `style="..."` (`color`, `background-color`, `text-align`, `display: none`, `font-weight`, `border`, `<center>`, `bgcolor`).
- **Native Vector Typography (`font.pnk`)**: `punkSans` — SDF anti-aliased proportional vector font rendered natively in RAM (body + bold headings, UTF-8/Latin-1 accents).

## Build & Run
```bash
punkc punkweb.pnk -o punkweb
./punkweb "$XAUTHORITY"
```

## License
Dual-licensed under **MIT OR Apache-2.0**.
