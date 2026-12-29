# punkWeb 0.8

A **188 KB static, zero-dependency native Linux web browser** written in **100% pure [punk](https://github.com/punklang-dev/punk)**.

`ldd punkweb` → **`not a dynamic executable`** (`0 libc`, `0 libX11`, `0 OpenSSL`, `0 curl`, `0 libpng`, `0 zlib`, `0 FreeType`, `0 Chromium/WebKit`).

## Architecture (100% from scratch in pure punk)

| Module | What it implements |
|---|---|
| `net.pnk` | **DNS RFC 1035** (UDP `/etc/resolv.conf` + fallback), **HTTP/1.1** (redirects + chunked), and **TLS 1.3** (`SHA-256`, `HMAC`, `HKDF`, `X25519`, `ChaCha20-Poly1305` AEAD) |
| `png.pnk` | **RFC 1950/1951 DEFLATE/INFLATE** + **PNG decoder** (Gray, RGB, RGBA, Indexed `PLTE+tRNS`, all 5 scanline filters) |
| `css.pnk` | **CSS parser & style engine**: `<style>` blocks, inline `style="..."`, `color`, `background-color`, `text-align`, `display: none`, `font-weight`, `border`, `<center>`, `bgcolor` |
| `font.pnk` | **`punkSans`**: 100% native vector font with 16-level SDF anti-aliasing at runtime (12×18 body + 18×26 H1 headings) |
| `punkweb.pnk` | Raw X11 protocol client with full-screen resize (`ConfigureNotify` up to 2K), blocking event loop (**0.0% CPU idle**), inline HTML layout, clickable `<a href>` links, live PNG rendering, interactive `<form>`/`<input>` search, UTF-8/Latin-1 Spanish accents, and Light/Dark mode |

## Build & Run

```bash
git clone https://github.com/punklang-dev/punk.git
git clone https://github.com/punklang-dev/punkWeb.git
cd punkWeb
../punk/punk punkweb.pnk punkweb
./punkweb "$XAUTHORITY"
```

## License

Dual-licensed under `MIT OR Apache-2.0`.
