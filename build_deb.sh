#!/bin/sh
# build_deb.sh — Build a clean installable Debian/Ubuntu package for punkWeb 2.2
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

VER="2.2.0"
PKG="punkweb_${VER}_amd64"
STAGE="/tmp/${PKG}_stage"
rm -rf "$STAGE"
mkdir -p "$STAGE/DEBIAN" \
         "$STAGE/usr/bin" \
         "$STAGE/usr/lib/punkweb" \
         "$STAGE/usr/share/applications" \
         "$STAGE/usr/share/icons/hicolor/scalable/apps"

# Compile zero-libc punkweb_core if punk compiler is available
if command -v punk >/dev/null 2>&1; then
    punk punkweb_core.pnk "$STAGE/usr/lib/punkweb/punkweb_core"
elif [ -x "/home/jsaenz/proyectos/smpl/punk" ]; then
    /home/jsaenz/proyectos/smpl/punk punkweb_core.pnk "$STAGE/usr/lib/punkweb/punkweb_core"
fi

cp punkweb_ui.py "$STAGE/usr/lib/punkweb/punkweb_ui.py"
chmod 0755 "$STAGE/usr/lib/punkweb/punkweb_ui.py"

cat > "$STAGE/usr/bin/punkweb" << 'EOF'
#!/bin/sh
exec python3 /usr/lib/punkweb/punkweb_ui.py "$@"
EOF
chmod 0755 "$STAGE/usr/bin/punkweb"

cat > "$STAGE/usr/share/applications/punkweb.desktop" << 'EOF'
[Desktop Entry]
Name=punkWeb
GenericName=Web Browser
Comment=Ultra-lightweight modern web browser built for the punk ecosystem
Exec=punkweb %u
Icon=punkweb
Terminal=false
Type=Application
Categories=Network;WebBrowser;
MimeType=text/html;x-scheme-handler/http;x-scheme-handler/https;
EOF

cat > "$STAGE/usr/share/icons/hicolor/scalable/apps/punkweb.svg" << 'EOF'
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="#0f172a"/>
  <path d="M24 8v16M32 6v18M40 10v14M16 14v10M16 24h28M44 24v10M48 34v8M44 42v12M28 50h16M20 24v26M24 50v6"
        stroke="#38bdf8" stroke-width="4" stroke-linecap="square" fill="none"/>
  <rect x="34" y="30" width="4" height="4" fill="#f8fafc"/>
</svg>
EOF

cat > "$STAGE/DEBIAN/control" << EOF
Package: punkweb
Version: ${VER}
Section: web
Priority: optional
Architecture: amd64
Depends: python3, python3-gi, gir1.2-gtk-3.0, gir1.2-webkit2-4.1
Maintainer: punklang-dev <dev@punklang.dev>
Homepage: https://github.com/punklang-dev/punkWeb
Description: Ultra-lightweight modern web browser (WebKit2 4.1 + GTK3)
 punkWeb 2.2 combines Chrome-style tabs, 125+ EasyList/EasyPrivacy ad and
 tracker blocking, persistent history with omnibox autocomplete, session
 restore, private tabs, DevTools, and low RAM footprint.
EOF

OUT="${1:-${PKG}.deb}"
dpkg-deb --build --root-owner-group "$STAGE" "$OUT"
rm -rf "$STAGE"
echo "Built package: $OUT"
