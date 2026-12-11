"""Flower-of-life app icon. Usage:
   python -I flower_icon.py samples <outdir>   -> two sample options + preview sheet
   python -I flower_icon.py final <A|B> <outdir> -> icon-192/512/maskable PNGs
"""
import math, sys, os
from PIL import Image, ImageDraw, ImageFilter

SS = 4  # supersampling

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def radial(size, inner, outer, power=1.0):
    """Radial gradient image (inner colour at centre -> outer at edge)."""
    small = 256
    im = Image.new('RGB', (small, small))
    px = im.load()
    c = (small - 1) / 2
    for y in range(small):
        for x in range(small):
            d = min(1.0, math.hypot(x - c, y - c) / c) ** power
            px[x, y] = lerp(inner, outer, d)
    return im.resize((size, size), Image.BICUBIC)

def flower_mask(size, radius, width):
    """Mask (L) of the flower-of-life lines, outer ring included."""
    m = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(m)
    c = size / 2
    r = radius / 3.0
    centres = [(0.0, 0.0)]
    for k in range(6):
        a = math.radians(60 * k)
        centres.append((r * math.cos(a), r * math.sin(a)))
    for k in range(6):
        a = math.radians(60 * k + 30)
        centres.append((r * math.sqrt(3) * math.cos(a), r * math.sqrt(3) * math.sin(a)))
    for k in range(6):
        a = math.radians(60 * k)
        centres.append((2 * r * math.cos(a), 2 * r * math.sin(a)))
    for (x, y) in centres:
        d.ellipse([c + x - r, c + y - r, c + x + r, c + y + r], outline=255, width=int(width))
    d.ellipse([c - radius, c - radius, c + radius, c + radius], outline=255, width=int(width * 1.5))
    # clip everything to the outer circle
    clip = Image.new('L', (size, size), 0)
    ImageDraw.Draw(clip).ellipse([c - radius - width, c - radius - width, c + radius + width, c + radius + width], fill=255)
    return Image.composite(m, Image.new('L', (size, size), 0), clip)

GOLD_LIGHT = (255, 214, 120)
GOLD = (240, 168, 48)
GOLD_DEEP = (196, 120, 20)
WHITE = (255, 255, 255)
CREAM = (255, 251, 240)

def make(option, size, maskable=False):
    S = size * SS
    c = S / 2
    radius = S * (0.34 if maskable else 0.41)
    width = S * 0.011
    if option == 'A':
        # gold background, white lines, soft white glow in the centre
        bg = radial(S, (255, 205, 100), GOLD_DEEP, 0.9)
        glow = radial(S, (255, 240, 200), (255, 240, 200), 1)
        gmask = radial(S, (150, 150, 150), (0, 0, 0), 0.8).convert('L').point(lambda v: v)
        bg = Image.composite(glow, bg, gmask.filter(ImageFilter.GaussianBlur(S * 0.02)).point(lambda v: int(v * 0.5)))
        lines = Image.new('RGB', (S, S), WHITE)
        mask = flower_mask(S, radius, width * 1.25)
        bg.paste(lines, (0, 0), mask)
    else:
        # white background, gold lines, warm gold glow in the centre (like the reference)
        bg = Image.new('RGB', (S, S), CREAM)
        glow = radial(S, GOLD, CREAM, 0.9)
        disc = Image.new('L', (S, S), 0)
        ImageDraw.Draw(disc).ellipse([c - radius, c - radius, c + radius, c + radius], fill=255)
        bg.paste(glow, (0, 0), disc.point(lambda v: int(v * 0.55)))
        lines = Image.new('RGB', (S, S), GOLD_DEEP)
        mask = flower_mask(S, radius, width * 1.25)
        bg.paste(lines, (0, 0), mask)
    out = bg.resize((size, size), Image.LANCZOS)
    if not maskable:
        # rounded-square for "any" icons
        rr = Image.new('L', (size * 2, size * 2), 0)
        ImageDraw.Draw(rr).rounded_rectangle([0, 0, size * 2 - 1, size * 2 - 1], radius=int(size * 0.44), fill=255)
        rr = rr.resize((size, size), Image.LANCZOS)
        out = out.convert('RGBA')
        out.putalpha(rr)
    return out

def phone_tile(img, label, bgcol=(36, 44, 60)):
    """Mock home-screen tile with a circular launcher mask."""
    t = Image.new('RGB', (260, 300), bgcol)
    ic = img.convert('RGB').resize((144, 144), Image.LANCZOS)
    m = Image.new('L', (576, 576), 0)
    ImageDraw.Draw(m).ellipse([0, 0, 575, 575], fill=255)
    m = m.resize((144, 144), Image.LANCZOS)
    t.paste(ic, (58, 40), m)
    d = ImageDraw.Draw(t)
    d.text((130, 215), 'PranaCare', fill=(255, 255, 255), anchor='mm')
    d.text((130, 262), label, fill=(190, 200, 215), anchor='mm')
    return t

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'samples':
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        for o in 'AB':
            make(o, 512).save(os.path.join(out, f'option-{o}.png'))
        sheet = Image.new('RGB', (1240, 520), (244, 247, 246))
        d = ImageDraw.Draw(sheet)
        for i, o in enumerate('AB'):
            big = make(o, 512, False)
            sheet.paste(big.resize((300, 300), Image.LANCZOS), (40 + i * 620, 30), big.resize((300, 300), Image.LANCZOS).split()[3])
            d.text((190 + i * 620, 350), f'Option {o}: ' + ('gold background, white lines' if o == 'A' else 'white background, gold lines'), fill=(20, 50, 45), anchor='mm')
            tile = phone_tile(make(o, 512, True), 'on phone home screen')
            sheet.paste(tile, (350 + i * 620, 30))
            small = make(o, 192, False).resize((72, 72), Image.LANCZOS)
            sheet.paste(small, (40 + i * 620, 390), small.split()[3])
            d.text((130 + i * 620, 400), 'small size', fill=(90, 110, 105))
        sheet.save(os.path.join(out, 'preview-sheet.png'))
        print('samples ok')
    else:
        opt, out = sys.argv[2], sys.argv[3]
        make(opt, 192).save(os.path.join(out, 'icon-192.png'))
        make(opt, 512).save(os.path.join(out, 'icon-512.png'))
        make(opt, 512, True).save(os.path.join(out, 'icon-maskable-512.png'))
        print('final ok')
