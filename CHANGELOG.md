# Earlier versions

These were released as "Kodi with AC-4 audio". Their downloads have been withdrawn.

## New in the ninth release (v21.3-ac4.9)

- **Direct Tuner PVR 21.3.0 is in all four
  downloads.** It uses every tuner on your network as one pool: more than one HDHomeRun, and now
  GTMEDIA's ATSC 3.0 tuners (the HDTV Converter X1, and the HDTV Mate USB stick) through GT Media
  Tuner, which is coming soon as a separate download. A channel that two tuners receive can play from
  either. See the add-on's
  More than one tuner.
- Direct Tuner Recorder 1.1.0 does the same for
  recording with Kodi closed.
- Tested: the add-on in Kodi on Windows, and the armv7 APK on a 32-bit Android box (an HDHomeRun CONNECT 4K and a
  GTMEDIA X1 together, ATSC 1.0 and ATSC 3.0 with AC-4). The arm64 APK and the AppImage carry the same
  add-on but weren't run on a device for this release.
- Kodi and the AC-4 decoder are the same as in v21.3-ac4.8, including its Fire TV fix. The APKs are
  signed with the same key, so they install over earlier ones.

## New in the eighth release (v21.3-ac4.8)

- **Fixes AC-4 audio crashing Kodi on Fire TV sticks and other 32-bit Android
  devices.** A table in the AC-4 decoder wasn't aligned the way 32-bit ARM's fast math
  code requires, so the armv7 build crashed as soon as it played an AC-4 channel.
  Checked on a 32-bit Android box: the old build crashed on an ATSC 3.0 recording, and
  the new one plays it through.
- The arm64 APK is rebuilt with the same fix (64-bit ARM never crashed from this).
  The Windows installer and the AppImage are the same files as in v21.3-ac4.7.

## New in the seventh release (v21.3-ac4.7)

- **Direct Tuner PVR 21.2.0 is in
  all four downloads.** It works with
  Direct Tuner Recorder, an
  optional recording service for SiliconDust HDHomeRun tuners that you install on one
  always-on Windows computer. With it, recordings happen whether or not Kodi is
  running, and every Kodi in the house shares the timers, recordings and tuners.
  Without it, the add-on works as before.
- Tested on Windows in real use, with and without the recorder. The Android and Linux
  builds were checked for the add-on and the signing key but not yet run on a device.
- Kodi and the AC-4 decoder are the same as in v21.3-ac4.6. The APKs are signed with
  the same key, so they install over earlier ones.

## New in the sixth release (v21.3-ac4.6)

- **Direct Tuner PVR 21.1.0 is now
  in all four downloads**: the Windows installer, both Android APKs and the Linux
  AppImage. It's installed but turned off everywhere, so nothing changes unless you
  enable it.
- How far each has been tested: Windows in real use. Linux only under WSL on
  Windows (live TV, guide, timeshift and recording against a real tuner). Android
  hasn't yet run on a device: the APKs were checked for the add-on and the signing
  key, and testing on tablets comes next. Please report how it works.
- On Android, choose a recordings folder such as `Movies` in the add-on's settings;
  the default is Kodi's own folder, which Android deletes if Kodi is uninstalled.
- Kodi and the AC-4 decoder are the same as in v21.3-ac4.5. The APKs are signed with
  the same key, so they install over earlier ones.

## New in the fifth release (v21.3-ac4.5)

- **The Windows installer now includes
  Direct Tuner PVR**, a
  pre-release add-on for HDHomeRun tuners. It's installed but turned off, so
  nothing changes unless you enable it. Its component in the installer can also
  be unticked.
- Kodi and the AC-4 decoder are the same as in v21.3-ac4.4, and the Android and
  Linux builds are unchanged.

## New in the fourth release (v21.3-ac4.4)

- **Clearer high frequencies on all AC-4 audio.** Everything above the point
  where AC-4 stops coding audio directly and rebuilds it (A-SPX, typically
  about 10 to 14 kHz) came out too low and too noisy. The damage was worst on
  speech, so dialog in the center channel lost its clarity, and worst of all on
  5.1.4 Atmos. Several errors in the original decoder caused this; they are
  fixed. Audio below that point is unchanged.

How it was checked: on Dolby's 5.1.4 test clip, the center channel from 8 to 16
kHz was 23 to 27 dB below Dolby's own DD+ decode of the same program. It is now
within about 0 to 9 dB, depending on the band. Left and right are about 2 dB
closer on average. Dips of a few dB remain. 5.1 had less to gain, and is close
to its earlier result. Above 12 kHz, stereo has no reference to compare with.

## New in the third release (v21.3-ac4.3)

- **5.1.4 Atmos broadcasts now play.** Channel-based immersive AC-4 (5.1.4, as
  some ATSC 3.0 stations send it) used to play without sound. It is now decoded
  and downmixed to 5.1 by the AC-4 specification's rendering rules. Kodi gets
  5.1; there is no height output.
- **Regular stereo and 5.1 are unchanged:** bit-identical to the previous
  release on the test recordings.

How it was checked: a real 5.1.4 broadcast recording decodes from start to end
without errors. On Dolby's 5.1.4 test clip, the 5.1 output correlates 0.99 on
the fronts, 0.95-0.97 on center, LFE and surrounds with Dolby's own DD+ 5.1 of
the same program. The heights have had sanity checks only, as no reference
5.1.4 decode is available, and **this has not yet been heard on a live Atmos
station**, because none broadcasts in the developer's area. Reports from
markets with Atmos are welcome: please open an issue with your station and
what you hear.

## New in the second release (v21.3-ac4.2)

- **5.1 surrounds.** Much 5.1 on ATSC 3.0 is sent as left, right, center and
  LFE, the surrounds described by parameters for the decoder to rebuild
  (A-CPL). Earlier builds left the surrounds silent, and played the fronts
  about 6 dB too quietly, which made such 5.1 sound center-heavy, almost mono.
  The surrounds are now rebuilt as the AC-4 specification describes.
- **Full bandwidth in 5.1.** 5.1 stopped at about 14 kHz (the high-frequency
  extension, A-SPX, was applied to stereo only); it now has its top end.
- **Speed and pitch.** All earlier AC-4 builds played ATSC 3.0 audio about 4 %
  fast and 0.7 semitone sharp: the decoder skipped a resampling step the
  specification requires. Fixed. (The decoder now outputs 46034 Hz for ATSC
  3.0, which Kodi resamples like any other audio.)
- **Polarity.** All channels came out inverted; fixed.
- **An AC-4 badge.** Kodi's skin (Estuary) showed a question mark where the
  Dolby logo appears for Dolby Digital; it now shows "AC-4". Other skins have
  their own badges: for one that looks codec badges up as
  `flags/audiocodec/<codec>.png` (Estuary MOD V2 and others), copy
  `skin/estuary-modv2/ac4.png` (a bolder badge) or `skin/ac4.png` into the
  skin's `media\flags\audiocodec` folder (for an installed skin, under
  `%APPDATA%\Kodi\addons\<skin>\`) and restart Kodi. A skin update may remove
  it again.

How it was checked: Dolby's AC-4 Online Delivery Kit has the same program as
AC-4 5.1 and as Dolby Digital Plus 5.1. Against the DD+ decode, the AC-4 decode
now correlates 1.00 on the center channel, 0.91-0.96 on the fronts and LFE, and
0.64-0.70 on the rebuilt surrounds, with the same balance between channels;
the kit's channel-identification signal matches channel by channel, second by
second, within 1-2 dB.

## The channel fix (first release)

Earlier AC-4 builds of Kodi put the 5.1 and 7.1 channels in the wrong order:
the LFE (subwoofer) channel came out of the right surround speaker, and the
subwoofer got a surround channel. The decoder now puts the LFE fourth, where
FFmpeg and Kodi expect it (front left, front right, center, LFE, surrounds).

Also since the first release: **immersive AC-4 no longer crashes Kodi**, and ATSC 3.0's
subtitle stream (STPP) no longer shows up as a phantom 0-channel audio track.

