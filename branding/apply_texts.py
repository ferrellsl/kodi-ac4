"""Replaces Kodi's privacy policy page with ours (which also holds the source code offer), and Kodi's name in the
descriptions of the bundled add-ons. Safe to run again: python apply_texts.py <folder with addons/> [policy folder]"""
import os, re, shutil, sys
root = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
shutil.copyfile(os.path.join(here, 'privacy-policy.txt'), os.path.join(sys.argv[2] if len(sys.argv) > 2 else root, 'privacy-policy.txt'))
for addon, pairs in {
    'resource.uisounds.kodi': [(r'name="Kodi UI Sounds"', 'name="UI Sounds"'), (r'>Kodi GUI sounds<', '>GUI sounds<')],
    'skin.estuary': [(r"\(Kodi(?:'|&apos;)s default skin\)", '(the default skin)')],
}.items():
    f = os.path.join(root, 'addons', addon, 'addon.xml')
    s = open(f, encoding='utf-8', newline='').read(); n = s
    for a, b in pairs: n = re.sub(a, b, n)
    if n != s: open(f, 'w', encoding='utf-8', newline='').write(n); print('texts:', addon)
