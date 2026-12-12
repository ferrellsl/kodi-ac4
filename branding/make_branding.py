"""Draws the Direct Tuner TV artwork (icon, logo, splash, banner). All original; needs Pillow.

    python make_branding.py [output folder]
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
NIGHT, PANEL, AMBER, CREAM = (20, 24, 33), (33, 40, 54), (255, 176, 46), (250, 244, 230)
FONTS = next(d for d in (os.environ.get('FONTS', ''), 'C:/Windows/Fonts', '/mnt/c/Windows/Fonts') if os.path.exists(d + '/segoeuib.ttf'))
FONT = FONTS + '/segoeuib.ttf'

def mark(size, badge=True):
    """A TV screen with a play triangle, under an antenna's broadcast waves."""
    S = 4 * size; k = S / 1024
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = lambda *v: [x * k for x in v]
    if badge: d.rounded_rectangle(b(24, 24, 1000, 1000), 210 * k, fill=NIGHT)
    cx, cy = 512, 292                                              # the antenna's tip
    for r in ((120, 200) if size >= 32 else (170,)):
        w = 44 if size >= 48 else 64
        for a0, a1 in ((-42, 42), (138, 222)):
            d.arc(b(cx - r, cy - r, cx + r, cy + r), a0, a1, fill=AMBER, width=int(w * k))
            for a in (a0, a1):                                     # round ends
                x = cx + (r - w / 2) * math.cos(math.radians(a)); y = cy + (r - w / 2) * math.sin(math.radians(a))
                d.ellipse(b(x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=AMBER)
    d.ellipse(b(cx - 52, cy - 52, cx + 52, cy + 52), fill=AMBER)
    d.line(b(cx, cy, cx, 440), fill=AMBER, width=int(40 * k))
    d.rounded_rectangle(b(190, 430, 834, 850), 80 * k, fill=CREAM)
    d.rounded_rectangle(b(238, 478, 786, 802), 44 * k, fill=PANEL)
    d.polygon(b(446, 536, 446, 744, 622, 640), fill=AMBER)
    return im.resize((size, size), Image.LANCZOS)

def words(height, color=CREAM):
    f = ImageFont.truetype(FONT, height); a, b = 'Direct Tuner ', 'TV'
    wa, wb = f.getlength(a), f.getlength(b)
    im = Image.new('RGBA', (int(wa + wb) + 8, int(height * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((2, 0), a, font=f, fill=color); d.text((2 + wa, 0), b, font=f, fill=AMBER)
    return im.crop(im.getbbox())

def lockup(w, h, icon, text, sub=None, stacked=True, bg=True):
    im = Image.new('RGBA', (w, h), NIGHT + (255,) if bg else (0, 0, 0, 0))
    if bg:
        glow = Image.new('L', (w, h), 0)
        ImageDraw.Draw(glow).ellipse([w * .2, h * .05, w * .8, h * .95], fill=150)
        im.paste(Image.new('RGBA', (w, h), PANEL + (255,)), (0, 0), glow.filter(ImageFilter.GaussianBlur(w / 9)))
    m, t = mark(icon, badge=False), words(text)
    if stacked:
        y = (h - icon - t.height) // 2
        im.alpha_composite(m, ((w - icon) // 2, y)); im.alpha_composite(t, ((w - t.width) // 2, y + icon))
    else:
        x = (w - icon - t.width) // 2
        im.alpha_composite(m, (x, (h - icon) // 2)); im.alpha_composite(t, (x + icon, (h - t.height) // 2))
    if sub:
        f = ImageFont.truetype(FONTS + '/segoeui.ttf', max(12, h // 45))
        d = ImageDraw.Draw(im); d.text((w / 2, h * .93), sub, font=f, fill=(150, 160, 178), anchor='mm')
    return im

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in (16, 32, 48, 80, 120, 128, 144, 152, 192, 256, 512): mark(s).save(f'{OUT}/icon{s}.png')
    mark(256).save(f'{OUT}/app.ico', sizes=[(s, s) for s in (16, 32, 48, 256)], append_images=[mark(s) for s in (16, 32, 48)])
    lockup(1920, 1080, 440, 110, 'Based on Kodi. Not affiliated with or endorsed by the Kodi team.').convert('RGB').save(f'{OUT}/splash.jpg', quality=93)
    lockup(320, 180, 110, 30).convert('RGB').save(f'{OUT}/banner.png')
    lockup(900, 200, 190, 84, stacked=False, bg=False).save(f'{OUT}/logo.png')
