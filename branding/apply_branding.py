"""Turns a Kodi 21.3 source tree into Direct Tuner TV: name, artwork, texts. Run once per tree
(it refuses a tree that is already done), before configuring the build:

    python apply_branding.py <kodi source folder>

Direct Tuner TV is based on Kodi, by Team Kodi. It isn't affiliated with or endorsed by them, and
the Kodi name and logo are the Kodi Foundation's trademarks: none may remain where a user sees them
as this program's own. Copyright notices in the source stay as they are.

Two names, because Kodi's build uses APP_NAME for files, targets and folders, where a space breaks:
    DirectTunerTV     program file, settings folder, registry key, user agent
    Direct Tuner TV   everything people read (CCompileInfo::GetDisplayName)
"""
import os, sys, glob
from PIL import Image, ImageDraw
import qrcode
from make_branding import mark, lockup, NIGHT

K = os.path.abspath(sys.argv[1])
SITE = 'https://github.com/ferrellsl/Direct-Tuner-Suite'
NAME, SHOWN = 'DirectTunerTV', 'Direct Tuner TV'
NOTICE = ('Direct Tuner TV is based on Kodi, by the Kodi Foundation, a 501(c)(3) nonprofit organization. '
          "It isn't affiliated with or endorsed by them. You can support their work here:")
p = lambda f: os.path.join(K, f.replace('/', os.sep))

def edit(f, *pairs, optional=False):
    if optional and not os.path.exists(p(f)): return
    with open(p(f), encoding='utf-8', newline='') as h: s = h.read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for a, b, *n in pairs:
        a, b = a.replace('\n', nl), b.replace('\n', nl); want = n[0] if n else 1
        got = s.count(a)
        if got == 0 or (want and got != want): sys.exit(f'{f}: expected {want or "some"} of {a[:70]!r}, found {got}')
        s = s.replace(a, b)
    with open(p(f), 'w', encoding='utf-8', newline='') as h: h.write(s)

if 'APP_NAME ' + NAME in open(p('version.txt')).read(): sys.exit('already branded')

# ---------------------------------------------------------------- names
edit('version.txt', ('APP_NAME Kodi\n', f'APP_NAME {NAME}\n'), ('COMPANY_NAME XBMC Foundation', 'COMPANY_NAME Direct Tuner'),
     ('DEV_NAME Team Kodi', 'DEV_NAME Direct Tuner'), ('https://kodi.tv/about/', SITE), ('https://forum.kodi.tv/', SITE),
     ('WEBSITE http://kodi.tv', f'WEBSITE {SITE}'), ('APP_PACKAGE org.xbmc.kodi', 'APP_PACKAGE io.github.ferrellsl.directtunertv'),
     ('PACKAGE_IDENTITY XBMCFoundation.Kodi', 'PACKAGE_IDENTITY ferrellsl.DirectTunerTV'),
     ('PACKAGE_DESCRIPTION Kodi is an open source (GPL) software media center',
      'PACKAGE_DESCRIPTION Direct Tuner TV, based on Kodi, is an open source (GPL) media center'))
edit('xbmc/CompileInfo.h', ('  static const char* GetAppName();\n', '  static const char* GetAppName();\n  static const char* GetDisplayName(); // the name people read; GetAppName() is for files and folders\n'))
edit('xbmc/CompileInfo.cpp.in', ('const char* CCompileInfo::GetAppName()\n', f'const char* CCompileInfo::GetDisplayName()\n{{\n  return "{SHOWN}";\n}}\n\nconst char* CCompileInfo::GetAppName()\n'))
edit('xbmc/utils/SystemInfo.cpp',
     ('static const std::string appName(CCompileInfo::GetAppName());', 'static const std::string appName(CCompileInfo::GetDisplayName());'),
     ('result = GetAppName() + "/" + CSysInfo::GetVersionShort()', 'result = std::string(CCompileInfo::GetAppName()) + "/" + CSysInfo::GetVersionShort()'),
     ('  if (GetAppName() != "Kodi")\n    result += " Kodi_Fork_" + GetAppName() + "/1.0";', '  if (GetAppName() != "Kodi")\n    result += " Kodi_Fork_" + std::string(CCompileInfo::GetAppName()) + "/1.0";'))
edit('xbmc/platform/win32/MessagePrinter.cpp', ('CCompileInfo::GetAppName()', 'CCompileInfo::GetDisplayName()', 0))
edit('system/settings/settings.xml', ('<setting id="services.devicename" type="string" label="1271" help="36321">\n          <level>0</level>\n          <default>Kodi</default>',
     f'<setting id="services.devicename" type="string" label="1271" help="36321">\n          <level>0</level>\n          <default>{SHOWN}</default>'))
edit('xbmc/network/upnp/UPnP.cpp', ('m_ModelName = "Kodi"', f'm_ModelName = "{SHOWN}"', 0))
edit('xbmc/network/AirTunesServer.cpp', ('"Kodi-AirTunes"', f'"{NAME}-AirTunes"'), ('"am", "Kodi,1"', f'"am", "{NAME},1"'))
edit('xbmc/cores/AudioEngine/Sinks/AESinkAUDIOTRACK.cpp', ('"Kodi IEC packer', f'"{SHOWN} IEC packer', 0))

# ---------------------------------------------------------------- texts, in every language
# Kodi's own and the skin's texts get the new name as they load, so downloaded translations do
# too. Add-ons' texts are theirs and stay.
edit('xbmc/guilib/LocalizeStrings.cpp',
 ('CLocalizeStrings::CLocalizeStrings(void) = default;', f'''/*! \\brief {SHOWN} is based on Kodi but isn't Kodi: put our name in the program's own texts. */
static void Rebrand(std::map<uint32_t, LocStr>& strings)
{{
  for (auto& [id, text] : strings)
  {{
    if (id != 12397) // the credit to Kodi
      StringUtils::Replace(text.strTranslated, "Kodi", "{SHOWN}");
  }}
  strings[12397].strTranslated =
      "{NOTICE}";
}}

CLocalizeStrings::CLocalizeStrings(void) = default;'''),
 ('  return LoadWithFallback(path, language, m_strings);\n', '  const bool loaded = LoadWithFallback(path, language, m_strings);\n  Rebrand(m_strings);\n  return loaded;\n'),
 ('  // fill in the constant strings\n', '  Rebrand(strings);\n\n  // fill in the constant strings\n'))

# ---------------------------------------------------------------- Windows
edit('xbmc/platform/win32/XBMC_PC.rc.in', ('"FileDescription", "@APP_NAME@"', f'"FileDescription", "{SHOWN}"'),
     ('"Copyright (c) @COMPANY_NAME@.  All rights reserved."', '"Based on Kodi, Copyright (c) 2005-2025 Team Kodi. GPL-2.0-or-later."'),
     ('"@APP_NAME@ for Windows"', f'"{SHOWN} for Windows"'))
edit('xbmc/platform/win32/WinMain.cpp',
 ('    auto appNameW = ToW(appName);\n', '    auto appNameW = ToW(CCompileInfo::GetDisplayName());\n'),
 ('//-----------------------------------------------------------------------------\n// Name: WinMain()', f'''//-----------------------------------------------------------------------------
// First start with no settings of our own, but Kodi's are there: offer to copy them. Kodi's folder
// is only read. Copied under another name first, so a copy that was stopped is never used.
//-----------------------------------------------------------------------------
static void OfferKodiSettings()
{{
  wchar_t appData[MAX_PATH]{{}};
  if (FAILED(SHGetFolderPathW(nullptr, CSIDL_APPDATA, nullptr, SHGFP_TYPE_CURRENT, appData)))
    return;
  const std::wstring base(appData);
  const std::wstring ours = base + L"\\\\{NAME}";
  const std::wstring part = ours + L".copying";
  const std::wstring kodi = base + L"\\\\Kodi";
  if (GetFileAttributesW(ours.c_str()) != INVALID_FILE_ATTRIBUTES ||
      GetFileAttributesW((kodi + L"\\\\userdata").c_str()) == INVALID_FILE_ATTRIBUTES)
    return;

  for (;;)
  {{
    if (MessageBoxW(nullptr,
                    L"Kodi's settings were found on this computer.\\n\\nCopy them to {SHOWN}? "
                    L"Your add-ons, library and settings come along, and Kodi itself isn't changed.",
                    L"{SHOWN}", MB_YESNO | MB_ICONQUESTION | MB_SETFOREGROUND) != IDYES)
      return;
    HANDLE running = OpenMutexW(SYNCHRONIZE, FALSE, L"Kodi Media Center");
    if (running == nullptr)
      break;
    CloseHandle(running);
    MessageBoxW(nullptr, L"Kodi is open. Close Kodi first, then click OK.", L"{SHOWN}",
                MB_OK | MB_ICONINFORMATION | MB_SETFOREGROUND);
  }}

  // SHFileOperation wants lists that end with two zeros
  const std::wstring from = kodi + L'\\0';
  const std::wstring to = part + L'\\0';
  SHFILEOPSTRUCTW copy{{}};
  copy.wFunc = FO_COPY;
  copy.pFrom = from.c_str();
  copy.pTo = to.c_str();
  copy.fFlags = FOF_NOCONFIRMATION | FOF_NOCONFIRMMKDIR;
  const bool copied = SHFileOperationW(&copy) == 0 && !copy.fAnyOperationsAborted &&
                      MoveFileW(part.c_str(), ours.c_str());
  if (!copied)
  {{
    SHFILEOPSTRUCTW clean{{}};
    clean.wFunc = FO_DELETE;
    clean.pFrom = to.c_str();
    clean.fFlags = FOF_NOCONFIRMATION | FOF_SILENT | FOF_NOERRORUI;
    SHFileOperationW(&clean);
    MessageBoxW(nullptr, L"The settings weren't copied. {SHOWN} starts with new ones.",
                L"{SHOWN}", MB_OK | MB_ICONINFORMATION | MB_SETFOREGROUND);
  }}
}}

//-----------------------------------------------------------------------------
// Name: WinMain()'''),
 ('  CAppEnvironment::SetUp(params);\n', '  if (params->HasPlatformDirectories())\n    OfferKodiSettings();\n\n  CAppEnvironment::SetUp(params);\n'))
edit('xbmc/platform/win32/WinMain.cpp', ('#include <shellapi.h>\n', '#include <shellapi.h>\n#include <shlobj.h>\n'))
N = 'project/Win32BuildSetup/genNsisInstaller.nsi'
edit(N, ('  Name "${APP_NAME}"\n', f'  !define SHOWN "{SHOWN}"\n  Name "${{SHOWN}}"\n'),
     ('"The trademark is owned by ${COMPANY_NAME}"', '"Based on Kodi, Copyright (c) 2005-2025 Team Kodi. GPL-2.0-or-later."'),
     ('  VIAddVersionKey "LegalTrademarks"  "${APP_NAME}"\n', ''), ('"ProductName"      "${APP_NAME}"', '"ProductName"      "${SHOWN}"'),
     ('"FileDescription"  "${APP_NAME} $', '"FileDescription"  "${SHOWN} $'), ('A previous ${APP_NAME} inst', 'A previous ${SHOWN} inst'),
     ('moved to the Kodi repository', 'moved to the add-on repository'), ('Section "${APP_NAME}" SecAPP', 'Section "${SHOWN}" SecAPP'),
     ('\\$StartMenuFolder\\${APP_NAME}.lnk', '\\$StartMenuFolder\\${SHOWN}.lnk', 2), ('"Start ${APP_NAME}."', '"Start ${SHOWN}."'),
     ('\\Uninstall ${APP_NAME}.lnk', '\\Uninstall ${SHOWN}.lnk', 2), ('"Uninstall ${APP_NAME}."', '"Uninstall ${SHOWN}."'),
     ('\\Visit ${APP_NAME} Online', '\\Visit ${SHOWN} Online', 2), ('"DisplayName" "${APP_NAME}"', '"DisplayName" "${SHOWN}"'),
     ('SecAPP ${LANG_ENGLISH} "${APP_NAME} ', 'SecAPP ${LANG_ENGLISH} "${SHOWN} '),
     ('"Uninstall ${APP_NAME}" "Remove ${APP_NAME}\'s', '"Uninstall ${SHOWN}" "Remove ${SHOWN}\'s'),
     ('contains your ${APP_NAME} settings', 'contains your ${SHOWN} settings'), ("contains ${APP_NAME}'s settings", "contains ${SHOWN}'s settings"),
     ('64-bit ${APP_NAME} ', '64-bit ${SHOWN} ', 2))

# ---------------------------------------------------------------- bundled add-ons
# The version check would offer official Kodi as our update.
edit('system/addon-manifest.xml', ('  <addon optional="true">service.xbmc.versioncheck</addon>\n', ''))
edit('cmake/installdata/common/addons.txt', ('addons/service.xbmc.versioncheck/*\n', ''))
edit('addons/webinterface.default/addon.xml', ('Kodi', SHOWN, 0))
edit('addons/webinterface.default/index.html', ('Kodi', SHOWN, 0))

# ---------------------------------------------------------------- Linux, Android
edit('tools/Linux/kodi.desktop.in', ('Name=@APP_NAME@', f'Name={SHOWN}'), optional=True)

edit('tools/android/packaging/xbmc/strings.xml.in', ('"app_name">@APP_NAME@<', f'"app_name">{SHOWN}<'))
edit('tools/android/packaging/xbmc/src/Splash.java.in', ('"@APP_NAME@ requires', f'"{SHOWN} requires'), ('"Starting @APP_NAME@', f'"Starting {SHOWN}'))
with open(p('tools/Linux/kodi.metainfo.xml.in'), 'w', encoding='utf-8', newline='\n') as h: h.write(f"""<?xml version="1.0" encoding="UTF-8"?>
<component type="desktop-application">
    <id>@APP_PACKAGE@</id>
    <name>{SHOWN}</name>
    <metadata_license>CC0-1.0</metadata_license>
    <project_license>GPL-2.0-or-later</project_license>
    <summary>Over-the-air TV and media player</summary>
    <description><p>{SHOWN} plays live TV from network tuners, with AC-4 audio, and your own videos and music. It is based on Kodi, and isn't affiliated with or endorsed by the Kodi team.</p></description>
    <launchable type="desktop-id">@APP_NAME_LC@.desktop</launchable>
    <url type="homepage">{SITE}</url>
</component>
""")

# ---------------------------------------------------------------- artwork
def save(im, f):
    f = p(f)
    if f.endswith(('.jpg', '.bmp')): im = im.convert('RGB')
    os.makedirs(os.path.dirname(f), exist_ok=True); im.save(f, **({'quality': 93} if f.endswith('.jpg') else {}))

def white(size):                                     # Android's notification icon: shape only
    m = mark(size, badge=False); im = Image.new('RGBA', m.size, (255, 255, 255, 0)); im.putalpha(m.getchannel('A')); return im

SUB = 'Based on Kodi. Not affiliated with or endorsed by the Kodi team.'
squares = (glob.glob(p('media/icon*x*.png')) + glob.glob(p('tools/Linux/packaging/media/icon*x*.png')) +
           glob.glob(p('tools/android/packaging/media/*/ic_launcher.png')) + glob.glob(p('addons/webinterface.default/icon*.png')) +
           [p(f) for f in ('tools/android/packaging/media/playstore.png', 'addons/webinterface.default/favicon.png',
                           'addons/repository.xbmc.org/icon.png', 'addons/resource.uisounds.kodi/icon.png',
                           'addons/webinterface.default/images/thumbnail_default.png',
                           'addons/webinterface.default/themes/base/images/thumbnail_default.png')])
for f in squares: mark(Image.open(f).width).save(f)
save(mark(128, badge=False), 'media/vendor_icon.png')
save(white(36), 'tools/android/packaging/xbmc/res/drawable/notif_icon.png')
save(mark(80), 'tools/android/packaging/xbmc/res/drawable/ic_recommendation_80dp.png')
mark(256).save(p('tools/windows/packaging/media/application.ico'), sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)],
               append_images=[mark(s) for s in (16, 24, 32, 48, 64, 128)])
for f in ('media/splash.jpg', 'media/applaunch_screen.png'): save(lockup(1920, 1080, 440, 110, SUB), f)
for f in ('media/banner.png', 'tools/android/packaging/media/drawable-xhdpi/banner.png'): save(lockup(320, 180, 110, 30), f)
save(lockup(465, 128, 110, 42, stacked=False, bg=False), 'media/vendor_logo.png')
save(lockup(201, 50, 44, 17, stacked=False, bg=False), 'addons/webinterface.default/themes/base/images/logo.png')
save(lockup(1080, 1920, 440, 110), 'addons/webinterface.default/images/splash_hi.png')
save(lockup(150, 58, 40, 12, stacked=False), 'tools/windows/packaging/media/installer/header.bmp')
save(lockup(164, 314, 110, 18), 'tools/windows/packaging/media/installer/welcome-left.bmp')
for f in glob.glob(p('media/qr/kodilove/*')): os.remove(f)
qr = qrcode.QRCode(box_size=24, border=3); qr.add_data('https://kodi.tv/donate/'); qr.make()
save(qr.make_image(fill_color=NIGHT, back_color='white').convert('RGB').resize((900, 900), Image.NEAREST), 'media/qr/kodilove/qr-donate.png')
svg = p('tools/Linux/packaging/media/iconScalable.svg')
open(svg, 'w').write('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><rect x="24" y="24" width="976" height="976" rx="210" fill="#141821"/>
<g fill="none" stroke="#ffb02e" stroke-width="44" stroke-linecap="round"><path d="M585 226a98 98 0 0 1 0 132M439 226a98 98 0 0 0 0 132M644 173a178 178 0 0 1 0 238M380 173a178 178 0 0 0 0 238"/></g>
<circle cx="512" cy="292" r="52" fill="#ffb02e"/><rect x="492" y="292" width="40" height="148" fill="#ffb02e"/>
<rect x="190" y="430" width="644" height="420" rx="80" fill="#faf4e6"/><rect x="238" y="478" width="548" height="324" rx="44" fill="#212836"/><path d="M446 536v208l176-104z" fill="#ffb02e"/></svg>
''')
print('branded', K)
