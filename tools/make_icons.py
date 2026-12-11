import zlib, struct, math, sys, os

def png(path, size, maskable=False):
    bg = (15, 118, 110)
    fg = (255, 255, 255)
    gold = (253, 224, 71)
    rows = []
    c = size / 2
    scale = 0.62 if maskable else 0.8
    for y in range(size):
        row = bytearray([0])
        for x in range(size):
            dx, dy = (x - c) / (size / 2), (y - c) / (size / 2)
            # rounded square background (full bleed for maskable)
            if maskable:
                inside = True
            else:
                r = 0.22 * 2
                ax, ay = abs(dx) - (1 - r), abs(dy) - (1 - r)
                inside = (max(ax, 0) ** 2 + max(ay, 0) ** 2) <= r * r and abs(dx) <= 1 and abs(dy) <= 1
            if not inside:
                row += bytes((0, 0, 0, 0))
                continue
            col = bg
            px, py = dx / scale, dy / scale
            # glow circle (healing aura)
            if px * px + (py + 0.05) ** 2 < 0.22:
                col = gold
            # lotus: three petals (ellipses) + side petals
            def ell(cx, cy, rx, ry, rot=0.0):
                a = math.radians(rot)
                ux = (px - cx) * math.cos(a) + (py - cy) * math.sin(a)
                uy = -(px - cx) * math.sin(a) + (py - cy) * math.cos(a)
                return (ux / rx) ** 2 + (uy / ry) ** 2 <= 1
            if (ell(0, 0.28, 0.16, 0.5) or ell(-0.3, 0.42, 0.14, 0.42, 50)
                    or ell(0.3, 0.42, 0.14, 0.42, -50)):
                col = fg
            row += bytes((*col, 255))
        rows.append(bytes(row))
    raw = b''.join(rows)
    def chunk(t, d):
        b = struct.pack('>I', len(d)) + t + d
        return b + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(data)

out = sys.argv[1]
png(os.path.join(out, 'icon-192.png'), 192)
png(os.path.join(out, 'icon-512.png'), 512)
png(os.path.join(out, 'icon-maskable-512.png'), 512, True)
print('ok')
