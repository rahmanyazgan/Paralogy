#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_NAME="paralogy"
VERSION="1.0"
ARCH="all"
PKG_NAME="${APP_NAME}_${VERSION}_${ARCH}.deb"
STAGE_DIR="$(mktemp -d)"
chmod 755 "$STAGE_DIR"
trap 'rm -rf "$STAGE_DIR"' EXIT

# Dizin yapisi
install -d "$STAGE_DIR/DEBIAN" \
           "$STAGE_DIR/opt/$APP_NAME/widgets" \
           "$STAGE_DIR/opt/$APP_NAME/images" \
           "$STAGE_DIR/usr/bin" \
           "$STAGE_DIR/usr/share/applications" \
           "$STAGE_DIR/usr/share/pixmaps" \
           "$STAGE_DIR/usr/share/icons/hicolor/256x256/apps" \
           "$STAGE_DIR/usr/share/metainfo" \
           "$STAGE_DIR/usr/share/doc/$APP_NAME"

# Uygulama dosyalari
install -m 755 "$SCRIPT_DIR/main.pyw" "$STAGE_DIR/opt/$APP_NAME/main.pyw"
install -m 644 "$SCRIPT_DIR/db.py" "$SCRIPT_DIR/theme.py" "$SCRIPT_DIR/icons.py" "$STAGE_DIR/opt/$APP_NAME/"
install -m 644 "$SCRIPT_DIR"/widgets/*.py "$STAGE_DIR/opt/$APP_NAME/widgets/"
install -m 644 "$SCRIPT_DIR/images/paralogy.png" "$SCRIPT_DIR/images/paralogy.ico" "$STAGE_DIR/opt/$APP_NAME/images/"
install -m 644 "$SCRIPT_DIR/images/paralogy.png" "$STAGE_DIR/usr/share/pixmaps/$APP_NAME.png"
install -m 644 "$SCRIPT_DIR/images/paralogy.png" "$STAGE_DIR/usr/share/icons/hicolor/256x256/apps/$APP_NAME.png"

# Baslatici komut (/usr/bin/paralogy)
cat > "$STAGE_DIR/usr/bin/$APP_NAME" << 'EOF'
#!/bin/sh
exec python3 -B /opt/paralogy/main.pyw "$@"
EOF
chmod 755 "$STAGE_DIR/usr/bin/$APP_NAME"

# Masaustu menusu girdisi
cat > "$STAGE_DIR/usr/share/applications/$APP_NAME.desktop" << 'EOF'
[Desktop Entry]
Type=Application
Name=Paralogy
Comment=Kisisel gelir ve gider takip uygulamasi
Exec=/usr/bin/paralogy
Icon=paralogy
Terminal=false
Categories=Office;Finance;
StartupWMClass=Paralogy
EOF
chmod 644 "$STAGE_DIR/usr/share/applications/$APP_NAME.desktop"

# Debian copyright (lisans) dosyasi
cat > "$STAGE_DIR/usr/share/doc/$APP_NAME/copyright" << 'EOF'
Format: https://www.debian.org/doc/packaging-manuals/copyright-format/1.0/
Upstream-Name: paralogy
Upstream-Contact: Rahman Yazgan <rahmanyazgan@gmail.com>

Files: *
Copyright: Rahman Yazgan <rahmanyazgan@gmail.com>
License: GPL-3.0-or-later

License: GPL-3.0-or-later
 On Debian systems, the complete text of the GNU General Public License
 version 3 can be found in `/usr/share/common-licenses/GPL-3'.
EOF
chmod 644 "$STAGE_DIR/usr/share/doc/$APP_NAME/copyright"

# AppStream metainfo (GNOME Software / Discover uyumlulugu)
cat > "$STAGE_DIR/usr/share/metainfo/com.rahmanyazgan.$APP_NAME.metainfo.xml" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
  <id>com.rahmanyazgan.$APP_NAME</id>
  <metadata_license>CC0-1.0</metadata_license>
  <project_license>GPL-3.0-or-later</project_license>
  <name>Paralogy</name>
  <summary>Kisisel gelir ve gider takip uygulamasi</summary>
  <description>
    <p>
      Hizli hesap makineli giris, etkilesimli donut grafik, butce takibi ve
      coklu hesap destegi sunan kisisel finans uygulamasi.
    </p>
  </description>
  <launchable type="desktop-id">$APP_NAME.desktop</launchable>
  <developer id="com.rahmanyazgan">
    <name>Rahman Yazgan</name>
  </developer>
  <releases>
    <release version="$VERSION" date="$(date +%Y-%m-%d)"/>
  </releases>
</component>
EOF
chmod 644 "$STAGE_DIR/usr/share/metainfo/com.rahmanyazgan.$APP_NAME.metainfo.xml"

# Kurulu boyut (KiB)
INSTALLED_SIZE=$(du -sk --exclude=DEBIAN "$STAGE_DIR" | cut -f1)

# Debian paket metadatasi
cat > "$STAGE_DIR/DEBIAN/control" << EOF
Package: $APP_NAME
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Installed-Size: $INSTALLED_SIZE
Maintainer: Rahman Yazgan <rahmanyazgan@gmail.com>
Depends: python3, python3-pyqt5
Description: Kisisel gelir ve gider takip uygulamasi (Python/PyQt5)
 Hizli hesap makineli giris, etkilesimli donut grafik, butce takibi ve
 coklu hesap destegi sunan kisisel finans uygulamasi.
EOF

# .deb paketini olustur
dpkg-deb --build --root-owner-group "$STAGE_DIR" "$SCRIPT_DIR/$PKG_NAME"
echo "Olusturuldu: $SCRIPT_DIR/$PKG_NAME"
echo "Kurmak icin: sudo apt install ./$PKG_NAME"
