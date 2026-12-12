#!/bin/bash
# Direct Tuner TV for Linux (x86_64), as an AppImage: based on Kodi 21.3 "Omega", with AC-4 audio.
#
# Run on Ubuntu 22.04 (also under WSL2) from this repository's linux folder. The AppImage then runs
# on distributions at least as new (glibc 2.35 or later). First install Kodi's build dependencies
# (docs/README.Ubuntu.md in Kodi's source, section 3.2) plus: libcec-dev liblirc-dev libdav1d-dev
# file patchelf desktop-file-utils libfuse2.
#
# Settings (environment variables):
#   WORK     where Kodi, the build and the AppDir go (default ~/linux-kodi)
#   ADDONS   the binary add-ons to include (Kodi's add-on repository has none for Linux; distributions
#            package them): default PVR clients for NextPVR, TVHeadend, IPTV Simple and HDHomeRun,
#            plus inputstream.adaptive and peripheral.joystick
#
# The AppImage ends up in $WORK as DirectTunerTV-21.3-x86_64.AppImage.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HOME/linux-kodi}
ADDONS=${ADDONS:-"pvr.nextpvr pvr.hts pvr.iptvsimple pvr.hdhomerun inputstream.adaptive peripheral.joystick"}
APPDIR=$WORK/AppDir
JOBS=$(nproc)
mkdir -p "$WORK"
cd "$WORK"

# Kodi 21.3, with the AC-4 patch applied to the FFmpeg 6.0.1 Kodi builds itself
[ -d kodi ] || git clone --depth 1 --branch 21.3-Omega https://github.com/xbmc/xbmc kodi
cd kodi
cp "$HERE/../patches/0006-ffmpeg-ac4-decoder.patch" tools/depends/target/ffmpeg/
grep -q 0006-ffmpeg-ac4 cmake/modules/FindFFMPEG.cmake || \
  sed -i 's#^\(                    \)<SOURCE_DIR>)$#\1<SOURCE_DIR>\n\1COMMAND patch -p1 -d <SOURCE_DIR> -i ${CMAKE_SOURCE_DIR}/tools/depends/target/ffmpeg/0006-ffmpeg-ac4-decoder.patch)#' \
    cmake/modules/FindFFMPEG.cmake
grep -q 0006-ffmpeg-ac4 cmake/modules/FindFFMPEG.cmake
cp "$HERE/../skin/ac4.png" addons/skin.estuary/media/flags/audiocodec/ac4.png
# Fresh installs: Direct Tuner PVR turned on (an optional system add-on, so it can still be turned
# off, and an upgrade keeps the user's choice) and "Use channel numbers from backend" on.
grep -q pvr.directtuner system/addon-manifest.xml || patch -p1 -i "$HERE/../patches/0007-direct-tuner-defaults.patch"

# the binary add-ons, once, into their own folder and before the renaming below: they look for their
# development kit under the name Kodi (pvr.iptvsimple wants
# zlib 1.3.1 from zlib.net, which no longer has it: the same file comes from zlib's GitHub release)
ADDONDIR=$WORK/addons
if [ ! -d "$ADDONDIR/usr/lib/kodi/addons/pvr.nextpvr" ]; then
make -C tools/depends/target/binary-addons clean >/dev/null 2>&1 || true
mkdir -p tools/depends/target/binary-addons/native/build/download
curl -sSLo tools/depends/target/binary-addons/native/build/download/zlib-1.3.1.tar.xz \
  https://github.com/madler/zlib/releases/download/v1.3.1/zlib-1.3.1.tar.xz
make -j"$JOBS" -C tools/depends/target/binary-addons PREFIX="$ADDONDIR/usr" ADDONS="$ADDONS"
for a in $ADDONS; do
  [ -d "$ADDONDIR/usr/lib/kodi/addons/$a" ] || { echo "add-on $a was not built"; exit 1; }
done
fi

# Direct Tuner PVR (turned on in fresh installs), from $DIRECTTUNER or its GitHub repository
if [ -z "$DIRECTTUNER" ]; then
  [ -d "$WORK/Direct-Tuner-PVR" ] || git clone --depth 1 https://github.com/ferrellsl/Direct-Tuner-PVR "$WORK/Direct-Tuner-PVR"
  DIRECTTUNER=$WORK/Direct-Tuner-PVR
fi
cmake -S "$DIRECTTUNER" -B "$WORK/directtuner-build" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/usr -DKODI_INCLUDE_DIR="$WORK/kodi/xbmc/addons/kodi-dev-kit/include"
cmake --build "$WORK/directtuner-build" --target pvr.directtuner
DESTDIR="$ADDONDIR" cmake --install "$WORK/directtuner-build"

# Our own name and artwork (needs python3 with Pillow and qrcode: pip install pillow qrcode)
grep -q DirectTunerTV version.txt || { git checkout -q version.txt; python3 "$HERE/../branding/apply_branding.py" .; }
python3 "$HERE/../branding/apply_texts.py" .

# Direct Tuner TV (X11; it runs under Wayland desktops through XWayland)
mkdir -p "$WORK/dttv-build" && cd "$WORK/dttv-build"
cmake ../kodi -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib \
  -DCORE_PLATFORM_NAME=x11 -DAPP_RENDER_SYSTEM=gl -DENABLE_INTERNAL_FFMPEG=ON \
  -DENABLE_INTERNAL_FLATBUFFERS=ON -DENABLE_TESTING=OFF
cmake --build . -- -j"$JOBS"
rm -rf "$APPDIR"
DESTDIR="$APPDIR" cmake --install .

APPLIB=$APPDIR/usr/lib/directtunertv
cp -a "$ADDONDIR/usr/lib/kodi/addons" "$APPLIB/"
cp -a "$ADDONDIR/usr/share/kodi/addons/." "$APPDIR/usr/share/directtunertv/addons/"

# Python's standard library (Kodi embeds the system's Python)
PY=$(python3 -c 'import sys; print("python%d.%d" % sys.version_info[:2])')
mkdir -p "$APPDIR/usr/lib/$PY"
(cd /usr/lib/$PY && tar --exclude=./test --exclude=./site-packages --exclude=./dist-packages \
  --exclude='__pycache__' -cf - .) | tar -xf - -C "$APPDIR/usr/lib/$PY"

# what starts it: Kodi's files are found through its KODI_* variables, and its settings are kept
# in ~/.directtunertv (copied from ~/.kodi-ac4, our earlier builds' folder, on the first start) unless KODI_DATA says otherwise
BIN=$(cd "$APPLIB" && ls directtunertv-x11 directtunertv.bin 2>/dev/null | head -1)
[ -n "$BIN" ] || { echo "no program in $APPLIB"; exit 1; }
cat > "$WORK/AppRun" <<EOF
#!/bin/sh
HERE="\$(dirname "\$(readlink -f "\$0")")"
export KODI_HOME="\$HERE/usr/share/directtunertv"
export KODI_BIN_HOME="\$HERE/usr/lib/directtunertv"
export KODI_BINADDON_PATH="\$HERE/usr/lib/directtunertv/addons"
export KODI_DATA="\${KODI_DATA:-\$HOME/.directtunertv}"
[ -e "\$KODI_DATA" ] || [ ! -d "\$HOME/.kodi-ac4" ] || cp -a "\$HOME/.kodi-ac4" "\$KODI_DATA"
export PYTHONHOME="\$HERE/usr"
export PATH="\$HERE/usr/lib/directtunertv:\$PATH"
exec "\$HERE/usr/lib/directtunertv/$BIN" "\$@"
EOF
chmod +x "$WORK/AppRun"

# the libraries it needs, then the AppImage
cd "$WORK"
[ -x linuxdeploy-x86_64.AppImage ] || {
  curl -sSLo linuxdeploy-x86_64.AppImage \
    https://github.com/linuxdeploy/linuxdeploy/releases/download/continuous/linuxdeploy-x86_64.AppImage
  chmod +x linuxdeploy-x86_64.AppImage
}
EXTRA=()
for f in "$APPDIR/usr/lib/directtunertv/directtunertv-xrandr"; do [ -f "$f" ] && EXTRA+=(--executable "$f"); done
export APPIMAGE_EXTRACT_AND_RUN=1 NO_STRIP=1 LDAI_OUTPUT=DirectTunerTV-21.3-x86_64.AppImage
./linuxdeploy-x86_64.AppImage --appdir "$APPDIR" \
  --executable "$APPDIR/usr/lib/directtunertv/$BIN" "${EXTRA[@]}" \
  --deploy-deps-only "$APPDIR/usr/lib/directtunertv/addons" \
  --deploy-deps-only "$APPDIR/usr/lib/$PY/lib-dynload" \
  --desktop-file "$APPDIR/usr/share/applications/directtunertv.desktop" \
  --icon-file "$APPDIR/usr/share/icons/hicolor/256x256/apps/directtunertv.png" \
  --custom-apprun "$WORK/AppRun" \
  --output appimage
ls -la "$WORK/DirectTunerTV-21.3-x86_64.AppImage"
