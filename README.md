# Direct Tuner TV

Live TV and media player for Windows (64-bit), Linux (64-bit) and Android
(phones, tablets, Fire TV) that plays **AC-4 audio**, the Dolby format used by
ATSC 3.0 ("NextGen TV") broadcasts, some DVB services and streaming.

It's based on Kodi 21.3 and was called "Kodi with AC-4 audio" until December
2026. It isn't affiliated with or endorsed by the Kodi Foundation. To support
Kodi itself, please visit [kodi.tv/donate](https://kodi.tv/donate).

**Download** from the [Releases](../../releases) page:

- **Windows:** `DirectTunerTV-21.3-x64-setup.exe`. It installs beside Kodi and
  doesn't change it. If you have Kodi, the first start offers to copy its
  settings, library and add-ons.
- **Android:** `DirectTunerTV-21.3-arm64.apk`, for 64-bit ARM devices (nearly
  all phones and tablets from the last several years) with Android 5.0 or
  later. See [Installing on Android](#installing-on-android) below.
- **Fire TV and 32-bit Android:** `DirectTunerTV-21.3-armv7.apk`, for Fire TV
  sticks and other devices that run only 32-bit apps. See [Fire TV](#fire-tv)
  below.
- **Linux:** `DirectTunerTV-21.3-x86_64.AppImage`, for 64-bit PCs with a
  distribution from 2022 or later. See [Linux](#linux) below. (So far tested
  only under WSL on Windows, not on real Linux hardware: please report how it
  works.)

All of them include the Direct Tuner PVR add-on for network tuners, turned on
in new installs.

**Coming from "Kodi with AC-4 audio"?**

- **Windows:** the old version stays installed. Once Direct Tuner TV works for
  you, uninstall Kodi, or install the official Kodi over it.
- **Android and Fire TV:** this is a new app, so it doesn't update the old one
  or bring its settings along. Set it up, then uninstall the old app.
- **Linux:** the first start copies your settings from `~/.kodi-ac4`.

## Installing on Android

The APK installs as a separate app named **Direct Tuner TV** (package
`io.github.ferrellsl.directtunertv`), with its own settings and add-ons. It
doesn't touch a Kodi you already have.

1. **Download the APK on the phone or tablet.** Open the
   [Releases](../../releases) page in the device's browser and tap
   `DirectTunerTV-21.3-arm64.apk`. (Or download it on a PC and copy it over USB, or
   through a cloud drive, to the device's Downloads folder.)
2. **Open it.** Tap the download when it finishes, or open it from the Files
   app (Downloads).
3. **Allow the install.** The first time, Android says that, for your
   security, it can't install unknown apps from this source. Tap
   **Settings**, turn on **Allow from this source** for the browser or Files
   app you opened it with, and go back. (On Android 7 and older, the switch
   is **Unknown sources** under Settings > Security.)
4. **Tap Install.** If Google Play Protect warns that the app is from an
   unknown developer, or offers to scan it, choose **Install anyway**. Every
   app from outside the Play Store gets this warning.
5. **Open Direct Tuner TV** and let it finish its first-run setup.
6. **Live TV:** Direct Tuner PVR is already on and looks for your network
   tuners by itself. For another PVR back end, set up its client add-on, as
   described in [Before you start](#before-you-start-live-tv-needs-a-back-end) below. On
   your home network, or through a VPN to it, the back end's local address
   works the same as at home.

To check that AC-4 works: play an ATSC 3.0 channel, open the player's info
(the "i" button, or tap the screen and choose the info icon), and look for
**AC-4** as the audio codec.

**Android TV and Google TV:** these have no browser for downloading files.
Use an app such as **Downloader** (from the Play Store) to fetch the APK from
the Releases page, and allow it to install unknown apps when asked; or install
it from a PC with `adb install DirectTunerTV-21.3-arm64.apk` with developer
options and USB or network debugging turned on.

### Fire TV

Fire TV sticks run only 32-bit apps: use `DirectTunerTV-21.3-armv7.apk`.

1. **Install Downloader:** search for "Downloader" (by AFTVnews) in the Fire
   TV's app store and install it.
2. **Turn on Developer options** if they aren't showing: Settings > My Fire
   TV > About, select the device's name seven times, until it says you're a
   developer.
3. **Allow Downloader to install apps:** Settings > My Fire TV > Developer
   options > Install unknown apps > Downloader > On.
4. **Download and install:** in Downloader, enter
   `https://github.com/ferrellsl/kodi-ac4/releases/latest/download/DirectTunerTV-21.3-armv7.apk`
   and choose **Install** when it finishes. Afterwards Downloader offers to
   delete the APK, which saves space; Direct Tuner TV stays installed.

Direct Tuner TV then appears under Your Apps & Channels (the square icon on the home
screen).

**Updating:** the app doesn't update itself, since it isn't from the Play
Store. Install a newer APK the same way; it replaces the old one and keeps
your settings.

**Won't install?** "App not installed" or "There was a problem parsing the
package" usually means the wrong one of the two APKs. Fire TV sticks and many
older Android TV boxes run only 32-bit apps: use `DirectTunerTV-21.3-armv7.apk` on
those. Some recent phones run only 64-bit apps: use `DirectTunerTV-21.3-arm64.apk`.
An app such as CPU-Z (System tab, "Kernel Architecture") shows which a device
runs: aarch64 / arm64-v8a is 64-bit, armv7 / armeabi-v7a is 32-bit.

**Removing it:** Settings > Apps > Direct Tuner TV > Uninstall. This removes
its settings too.

## Linux

`DirectTunerTV-21.3-x86_64.AppImage` is the whole of Direct Tuner TV in one file: nothing is
installed, and it runs on most 64-bit distributions from 2022 or later (it
needs glibc 2.35 or newer: Ubuntu 22.04, Linux Mint 21, Debian 12, Fedora 36
and their successors).

1. Download it from the [Releases](../../releases) page.
2. Make it executable: right-click it > Properties > Permissions > "Allow
   executing file as program", or `chmod +x DirectTunerTV-21.3-x86_64.AppImage`.
3. Double-click it, or run `./DirectTunerTV-21.3-x86_64.AppImage`.

If it doesn't start and says something about FUSE, install your
distribution's FUSE 2 package (Ubuntu 22.04: `sudo apt install libfuse2`;
Ubuntu 24.04: `sudo apt install libfuse2t64`), or run it with
`--appimage-extract-and-run` after its name.

- **Its settings are kept in `~/.directtunertv`**, not `~/.kodi`, so it doesn't mix
  with a Kodi installed from your distribution. To have it use `~/.kodi`
  instead, start it with `KODI_DATA=~/.kodi`.
- **PVR clients are included**, because Kodi's add-on repository has none for
  Linux (distributions package them): NextPVR, TVHeadend, IPTV Simple Client
  and HDHomeRun, plus InputStream Adaptive and the joystick add-on. Enable the
  one you use under **Add-ons > My add-ons > PVR clients**.
- It uses the X11 display system; on a Wayland desktop it runs through
  XWayland, as most X11 programs do.

**So far this build has been tested only under WSL** (Windows Subsystem for
Linux, Ubuntu 22.04), **not on real Linux hardware**: there, AC-4 5.1 from an
ATSC 3.0 recording plays, Python works and add-ons install, using software
rendering (WSL's GPU drivers can't run Direct Tuner TV). How it does with a real
graphics card and sound hardware is still unknown: please report how it works
for you, with your distribution and graphics card, in a
[GitHub issue](../../issues).

## Before you start: live TV needs a back end

This build adds an audio decoder to Direct Tuner TV; it doesn't add a TV tuner. Direct Tuner TV
plays ATSC 3.0 recordings and files on its own, but for **live TV** it needs
a PVR back end: a separate program that drives your tuner and hands the
channels to Direct Tuner TV.

**With an HDHomeRun tuner, you may not need a separate back end.** Every download
includes Direct Tuner PVR,
a pre-release add-on that gives you live TV, a guide, timeshift and recording,
with no server and no SiliconDust subscription. On its own it records only while
Direct Tuner TV is open. It's turned on in new installs. If you use another PVR client instead,
turn it off under **Add-ons > My add-ons > PVR clients > Direct Tuner PVR > Disable**. On Linux and Android it has been tested less than on Windows:
see the release notes.

To record while Direct Tuner TV is closed, and share one set of timers, recordings and tuners
between every Direct Tuner TV in the house, also install
Direct Tuner Recorder on one
always-on Windows computer. Each Direct Tuner TV finds it by itself.

This build has also been used with [NextPVR](https://www.nextpvr.com/) as the back
end and an HDHomeRun ATSC 3.0 tuner:

1. Install NextPVR (on the same PC or another one on your network), add your
   tuner in its settings, scan for channels, and check that a channel plays in
   NextPVR's own web player.
2. In Direct Tuner TV, install the NextPVR client: **Add-ons > Install from repository >
   Kodi Add-on repository > PVR clients > NextPVR PVR Client**.
3. In the client's settings, enter the address of the PC running NextPVR
   (port 8866 by default) and its PIN, then restart Direct Tuner TV. The channels appear
   under **TV**.

You'll need to be comfortable setting up NextPVR and Direct Tuner TV's PVR add-ons
yourself. NextPVR's [documentation](https://github.com/sub3/NextPVR/wiki) and
[forum](https://forums.nextpvr.com/) cover the back end; Kodi's
[wiki](https://kodi.wiki/view/PVR) covers live TV in Kodi.

## Support

This build is shared as-is, for anyone it's useful to. I can't help with
installing or configuring Direct Tuner TV, NextPVR, tuners, skins or add-ons: for those,
please use the [Kodi forum](https://forum.kodi.tv/) or the
[NextPVR forum](https://forums.nextpvr.com/). As an unofficial build, it isn't
supported by the Kodi team either, so please don't report problems with it to
them.

Problems with **AC-4 audio itself** (no sound, wrong channels, distortion on a
channel that plays fine elsewhere) are welcome as
[GitHub issues](../../issues): say which channel or file, and attach a short
recording if you can.

## What it plays

- AC-4 in MPEG-TS (ATSC 3.0 recordings and live TV, for example from an
  HDHomeRun), in MP4, and raw `.ac4` files.
- 5.1.4 Atmos broadcasts (channel-based), downmixed to 5.1 (new, see below).
- Mono, stereo and 5.1 AC-4, including 5.1 with parametric surrounds (A-CPL)
  and the high-frequency extension (A-SPX), as ATSC 3.0 broadcasters send it.
- Tested on stereo and 5.1 ATSC 3.0 broadcasts recorded from an HDHomeRun, and
  checked against Dolby's own decode of its test material (below).

Changes in earlier versions are in [CHANGELOG.md](CHANGELOG.md).

## Known limitations

- **Object-based Atmos is not supported:** IMS and A-JOC streams, and some
  rarer modes, are rejected and play without sound; Direct Tuner TV may show such a stream
  as "7.1". 5.1.4 and 7.1.4 channel-based streams play as 5.1; 7.1.4 with real
  back channels is implemented but no stream has tested it yet.
- **Rarer parametric-surround modes** (A-CPL in codec mode ASPX_ACPL_3, and in
  7.1) are not done yet: no broadcast or test material seen so far uses them.
- Windows 64-bit, Linux 64-bit (x86) and Android ARM (64- and 32-bit) only.

## Where the code is

The AC-4 support is one FFmpeg patch,
[`patches/0006-ffmpeg-ac4-decoder.patch`](patches/0006-ffmpeg-ac4-decoder.patch),
applied to the FFmpeg 6.0.1 that Kodi 21.3 builds. It contains Paul B Mahol's
AC-4 decoder and raw AC-4 demuxer, ported to the FFmpeg 6.0 API, with the
fixes above, and the hooks that make FFmpeg find AC-4 in MPEG-TS and MP4. The
FFmpeg tree it comes from is the branch
`ffmpeg-6.0.1` of
ferrellsl/ffmpeg-ac4. Kodi itself
is unchanged: tag `21.3-Omega` of [xbmc/xbmc](https://github.com/xbmc/xbmc).

## Building it yourself

These steps build the player from Kodi's source. The last change before
configuring is `python branding/apply_branding.py <kodi folder>`, which gives
the source tree the Direct Tuner TV name, artwork and settings folders; build
the binary add-ons before that step. The Linux and Android scripts do it all
in the right order.

You need what Kodi's
[Windows build instructions](https://github.com/xbmc/xbmc/blob/21.3-Omega/docs/README.Windows.md)
list: Visual Studio 2022 with "Desktop development with C++", CMake, Git, Java
and NSIS. Use a folder with no spaces in its path.

```
git clone --depth 1 --branch 21.3-Omega https://github.com/xbmc/xbmc C:\Kodi-AC4\kodi
copy patches\0006-ffmpeg-ac4-decoder.patch C:\Kodi-AC4\kodi\tools\buildsteps\windows\patches\
copy skin\ac4.png C:\Kodi-AC4\kodi\addons\skin.estuary\media\flags\audiocodec\
cd C:\Kodi-AC4\kodi\tools\buildsteps\windows\x64
download-dependencies.bat
download-msys2.bat
make-mingwlibs.bat
make-addons.bat peripheral.joystick
BuildSetup.bat nobinaryaddons noprompt
```

Kodi's FFmpeg build (`make-mingwlibs.bat`) applies every `*-ffmpeg-*.patch` in
that folder, so the AC-4 patch goes in with Kodi's own. It opens a separate
MSYS2 window that waits for a key press when it finishes (`make-mingwlibs.bat
noprompt sh` runs it in the same window instead). The installer ends up in
`C:\Kodi-AC4\kodi\project\Win32BuildSetup`.

**Rebuilding with a newer patch:** Kodi rebuilds FFmpeg only when its own
build scripts change, and unpacks FFmpeg only once. Delete
`project\BuildDependencies\build\src\ffmpeg-6.0.1` and
`project\BuildDependencies\mingwlibs\x64\.last_success_revision` first, then run
`make-mingwlibs.bat` and `BuildSetup.bat` again.

### Android

[`android/build-android.sh`](android/build-android.sh) builds the Android APK
on Linux (tested on Ubuntu 22.04, also under WSL2). It needs what Kodi's
[Android build instructions](https://github.com/xbmc/xbmc/blob/21.3-Omega/docs/README.Android.md)
list: the packages named at the top of the script (with Java 17), and the
Android command-line tools with NDK r21e (`ndk;21.4.7075529`), the NDK Kodi 21
is released with. The script clones Kodi 21.3, adds the AC-4 patch to Kodi's
FFmpeg 6.0.1 build (Kodi's Android build doesn't apply FFmpeg patches by
itself, so it adds that step), builds the dependencies, Kodi and the APK, and
signs it. With no signing key given, it makes one and keeps it; sign later
builds with the same key, or Android won't install them over the earlier one.
The first build takes about an hour on a 16-core PC. `ARCH=arm` builds the
32-bit APK for Fire TV. Settings are described at the top of the script.

### Linux

[`linux/build-appimage.sh`](linux/build-appimage.sh) builds the AppImage on
Ubuntu 22.04 (also under WSL2), after the build dependencies listed in Kodi's
[Ubuntu build instructions](https://github.com/xbmc/xbmc/blob/21.3-Omega/docs/README.Ubuntu.md)
(section 3.2) and the few more named at the top of the script. It clones Kodi
21.3, adds a step to Kodi's internal FFmpeg build that applies the AC-4 patch,
builds Kodi (X11, OpenGL) and the PVR add-ons, adds Python's standard library
and packages it all with linuxdeploy. About 40 minutes on a 16-core PC.

`skin/ac4.png` is the skin's AC-4 codec badge, made by `skin/make_ac4_flag.py`
from the skin's AAC badge, with Noto Sans (SIL Open Font License);
`skin/estuary-modv2/ac4.png`, the bolder one, by `skin/make_ac4_flag_bold.py`.

`kodi-step.bat` runs one of those steps (for example
`kodi-step.bat make-mingwlibs.bat`) from any shell. It's only needed where the
environment variable `NoDefaultCurrentDirectoryInExePath` is set, because
Kodi's scripts call each other by bare name. Edit the path in it if your clone
isn't in `C:\Kodi-AC4\kodi`.

## Source code and license

Kodi and FFmpeg are GPL; this build and the patches are under the same terms.
The patches and build scripts are in this repository. For at least three years
after a release, we will also give anyone who asks a complete copy of the
source code for the GPL and LGPL parts of that release, for no more than the
cost of sending it: please [open an issue](../../issues).

Kodi is a trademark of the Kodi Foundation. Direct Tuner TV is not affiliated
with or endorsed by the Kodi Foundation.
