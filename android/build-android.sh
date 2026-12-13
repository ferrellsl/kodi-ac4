#!/bin/bash
# Direct Tuner TV for Android (64-bit ARM, or 32-bit ARM for Fire TV): based on Kodi 21.3 "Omega",
# with AC-4 audio.
#
# Run on Linux (tested on Ubuntu 22.04, also under WSL2) from this repository's
# android folder, after installing what Kodi's docs/README.Android.md lists:
#   sudo apt install autoconf bison build-essential curl openjdk-17-jdk-headless flex gawk git \
#     gperf lib32stdc++6 lib32z1 lib32z1-dev libcurl4-openssl-dev unzip zip zlib1g-dev
# and the Android command-line tools, with:
#   sdkmanager platform-tools "platforms;android-34" "build-tools;33.0.1" "ndk;21.4.7075529"
#
# Settings (environment variables):
#   ARCH          arm64 (the default: phones and tablets) or arm (32-bit: Fire TV sticks and
#                 older Android TV boxes)
#   ANDROID_SDK   the SDK folder (default ~/android-tools/android-sdk-linux)
#   WORK          where Kodi, its dependencies and the build go (default ~/android-tools)
#   KODI_ANDROID_STORE_FILE, KODI_ANDROID_STORE_PASSWORD, KODI_ANDROID_KEY_ALIAS,
#   KODI_ANDROID_KEY_PASSWORD   the signing key; when unset, one is made in $WORK/signing and
#                 kept there (later builds must be signed with the same key to install as updates)
#
# The APK ends up in $WORK/kodi as directtunertvapp-arm64-v8a-release.apk (ARCH=arm:
# directtunertvapp-armeabi-v7a-release.apk).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
WORK=${WORK:-$HOME/android-tools}
SDK=${ANDROID_SDK:-$WORK/android-sdk-linux}
NDK=$SDK/ndk/21.4.7075529
case "${ARCH:-arm64}" in
  arm64) HOST=aarch64-linux-android; ABI=arm64-v8a; BUILD=$WORK/dttv-build ;;
  arm) HOST=arm-linux-androideabi; ABI=armeabi-v7a; BUILD=$WORK/dttv-build-arm ;;
  *) echo "ARCH must be arm64 or arm"; exit 1 ;;
esac
export JAVA_HOME=${JAVA_HOME:-/usr/lib/jvm/java-17-openjdk-amd64}
mkdir -p "$WORK/xbmc-tarballs"
cd "$WORK"

# Kodi 21.3, with the AC-4 patch applied when the dependency build unpacks FFmpeg 6.0.1
[ -d kodi ] || git clone --depth 1 --branch 21.3-Omega https://github.com/xbmc/xbmc kodi
cd kodi
cp "$HERE/../patches/0006-ffmpeg-ac4-decoder.patch" tools/depends/target/ffmpeg/
grep -q 0006-ffmpeg-ac4 tools/depends/target/ffmpeg/Makefile || \
  sed -i 's#^\tcd $(PLATFORM); cp ../CMakeLists.txt ./#\tcd $(PLATFORM); patch -p1 -i ../0006-ffmpeg-ac4-decoder.patch\n&#' \
    tools/depends/target/ffmpeg/Makefile
cp "$HERE/../skin/ac4.png" addons/skin.estuary/media/flags/audiocodec/ac4.png
# Fresh installs: Direct Tuner PVR turned on (an optional system add-on, so it can still be turned
# off, and an upgrade keeps the user's choice) and "Use channel numbers from backend" on.
grep -q pvr.directtuner system/addon-manifest.xml || patch -p1 -i "$HERE/../patches/0007-direct-tuner-defaults.patch"

# the dependencies, release build (the default is a debug build). Configured for this ARCH each
# time; what was built before for it is kept.
cd tools/depends
./bootstrap
./configure --with-tarballs="$WORK/xbmc-tarballs" --host=$HOST \
  --with-sdk-path="$SDK" --with-ndk-path="$NDK" --prefix="$WORK/xbmc-depends" --enable-debug=no
make -j"$(nproc)"
cd "$WORK/kodi"
# (before the renaming below: add-ons look for their development kit under the name Kodi)
[ -d "$WORK/xbmc-depends/$HOST-21-release/share/kodi/addons/peripheral.joystick" ] || \
  make -j"$(nproc)" -C tools/depends/target/binary-addons ADDONS="peripheral.joystick"

# Direct Tuner PVR (turned on in fresh installs), from $DIRECTTUNER or its GitHub repository. Kodi's
# "make apk" packs every add-on it finds in the depends prefix.
if [ -z "$DIRECTTUNER" ]; then
  [ -d "$WORK/Direct-Tuner-PVR" ] || git clone --depth 1 https://github.com/ferrellsl/Direct-Tuner-PVR "$WORK/Direct-Tuner-PVR"
  DIRECTTUNER=$WORK/Direct-Tuner-PVR
fi
DEPENDS=$WORK/xbmc-depends/$HOST-21-release
cmake -S "$DIRECTTUNER" -B "$WORK/directtuner-build-$HOST" -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_TOOLCHAIN_FILE="$DEPENDS/share/Toolchain.cmake" -DCMAKE_INSTALL_PREFIX="$DEPENDS" \
  -DKODI_INCLUDE_DIR="$WORK/kodi/xbmc/addons/kodi-dev-kit/include"
cmake --build "$WORK/directtuner-build-$HOST" --target pvr.directtuner
cmake --install "$WORK/directtuner-build-$HOST"

cd "$WORK/kodi"
# Our own name and artwork (needs python3 with Pillow and qrcode: pip install pillow qrcode)
grep -q DirectTunerTV version.txt || { git checkout -q version.txt; python3 "$HERE/../branding/apply_branding.py" .; }
python3 "$HERE/../branding/apply_texts.py" .
# The packaging copies everything in the depends prefix's share/kodi over our files. Only the add-ons
# there are wanted: an earlier Kodi install in the same prefix would bring its settings and artwork back.
python3 - <<'PY'
p = 'tools/android/packaging/Makefile.in'
t = open(p).read()
ours = '\tcp -rfp $(PREFIX)/share/@APP_NAME_LC@/* ./assets\n'
deps = '\tcp -rfp $(DEPENDS_PATH)/share/kodi/* ./assets || true\n'
new = '\tmkdir -p assets/addons\n\tcp -rfp $(DEPENDS_PATH)/share/kodi/addons/* ./assets/addons || true\n' + ours
for old in (ours + deps, deps + ours):
    t = t.replace(old, new)
if new not in t:
    raise SystemExit('packaging Makefile.in has changed')
open(p, 'w').write(t)
PY

# Direct Tuner TV
mkdir -p "$BUILD" && cd "$BUILD"
cmake "$WORK/kodi" -DCMAKE_TOOLCHAIN_FILE="$WORK/xbmc-depends/$HOST-21-release/share/Toolchain.cmake"
# (in a fresh folder the DVD library may link before the main library it needs exists: the first pass
# carries on past that, the second finishes it)
cmake --build . -- -k -j"$(nproc)" || cmake --build . -- -j"$(nproc)"

# the signing key, then the APK
if [ -z "$KODI_ANDROID_STORE_FILE" ]; then
  K=$WORK/signing
  if [ ! -f "$K/directtunertv.env" ]; then
    mkdir -p "$K"; chmod 700 "$K"
    PW=$(head -c 24 /dev/urandom | base64 | tr -d '/+=' | head -c 24)
    keytool -genkeypair -keystore "$K/directtunertv.keystore" -alias directtunertv -keyalg RSA -keysize 2048 \
      -validity 10000 -dname "CN=Direct Tuner TV" -storepass "$PW" -keypass "$PW"
    printf 'export KODI_ANDROID_STORE_FILE=%s\nexport KODI_ANDROID_STORE_PASSWORD=%s\nexport KODI_ANDROID_KEY_ALIAS=directtunertv\nexport KODI_ANDROID_KEY_PASSWORD=%s\n' \
      "$K/directtunertv.keystore" "$PW" "$PW" > "$K/directtunertv.env"
    chmod 600 "$K/directtunertv.env" "$K/directtunertv.keystore"
  fi
  . "$K/directtunertv.env"
fi
make apk
cd "$WORK/kodi"
# the packed files must be ours: none that we changed or removed may be Kodi's
python3 - "$WORK/kodi/directtunertvapp-$ABI-release.apk" <<'PY'
import subprocess, sys, zipfile
bad = []
z = zipfile.ZipFile(sys.argv[1])
names = set(z.namelist())
changed = subprocess.run(['git', '-C', '.', 'diff', '--name-only', '-z', 'HEAD', '--',
                          'system', 'addons', 'media', 'userdata'], capture_output=True, check=True).stdout.decode().split('\0')
for f in filter(None, changed):
    if 'assets/' + f in names:
        if z.read('assets/' + f) == subprocess.run(['git', 'show', 'HEAD:' + f], capture_output=True).stdout:
            bad.append(f)
if bad:
    raise SystemExit("the APK has Kodi's " + ', '.join(bad))
print('checked', len(changed) - 1, 'changed files')
PY
ls -la "$WORK/kodi/directtunertvapp-$ABI-release.apk"
