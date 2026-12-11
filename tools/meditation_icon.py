"""Gold app icon with the white ring and the meditation figure (cut out) in place of the flower.
Usage: python meditation_icon.py <figure-cutout.png> <outdir>"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFilter
import flower_icon as fi

cut = Image.open(sys.argv[1]).convert('RGBA')
out_dir = sys.argv[2]

def make(size, maskable=False):
    S = size * 4; c = S / 2
    bg = fi.radial(S, (255, 205, 100), fi.GOLD_DEEP, 0.9)
    radius = S * (0.34 if maskable else 0.41)
    ImageDraw.Draw(bg).ellipse([c - radius, c - radius, c + radius, c + radius], outline=(255, 255, 255), width=int(S * 0.011 * 1.5))
    h = radius * 1.62; w = h * cut.width / cut.height
    fig = cut.resize((int(w), int(h)), Image.LANCZOS)
    gm = Image.new('L', bg.size, 0)
    ImageDraw.Draw(gm).ellipse([c - radius * 0.78, c - radius * 0.8, c + radius * 0.78, c + radius * 0.8], fill=255)
    gm = gm.filter(ImageFilter.GaussianBlur(S * 0.06)).point(lambda v: int(v * 0.75))
    bg.paste(Image.new('RGB', bg.size, (255, 244, 214)), (0, 0), gm)
    bg.paste(fig, (int(c - w / 2), int(c - h / 2)), fig.split()[3])
    out = bg.resize((size, size), Image.LANCZOS)
    if not maskable:
        rr = Image.new('L', (size * 2, size * 2), 0)
        ImageDraw.Draw(rr).rounded_rectangle([0, 0, size * 2 - 1, size * 2 - 1], radius=int(size * 0.44), fill=255)
        out = out.convert('RGBA'); out.putalpha(rr.resize((size, size), Image.LANCZOS))
    return out

make(192).save(os.path.join(out_dir, 'icon-192.png'))
make(512).save(os.path.join(out_dir, 'icon-512.png'))
make(512, True).save(os.path.join(out_dir, 'icon-maskable-512.png'))
print('ok')
