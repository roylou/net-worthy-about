"""net-worthy app icon: 三根遞增圓角長條，白色在品牌色圓角方塊上。
純 stdlib：SDF + 1px 抗鋸齒，自己組 PNG chunk。"""
import math, struct, zlib, sys

BRAND = (0x0F, 0x76, 0x6E)
WHITE = (0xFF, 0xFF, 0xFF)


def sd_round_rect(px, py, cx, cy, hw, hh, r):
    qx = abs(px - cx) - (hw - r)
    qy = abs(py - cy) - (hh - r)
    return math.hypot(max(qx, 0.0), max(qy, 0.0)) + min(max(qx, qy), 0.0) - r


def coverage(d):
    return min(1.0, max(0.0, 0.5 - d))


def over(src, sa, dst, da):
    """非預乘 alpha 的 over；回傳 (rgb, a)。"""
    oa = sa + da * (1.0 - sa)
    if oa <= 0.0:
        return (0.0, 0.0, 0.0), 0.0
    rgb = tuple((src[i] * sa + dst[i] * da * (1.0 - sa)) / oa for i in range(3))
    return rgb, oa


def render(size, bg_radius_frac, opaque):
    s = size / 1024.0
    bg_r = 1024.0 * bg_radius_frac * s
    # 三根長條：底邊齊平，由左至右遞增
    # bbox 560x420 置中於 1024 畫布：左右上下留白各 232 / 302
    bars = []
    bottom = 722.0 * s
    xs = [(232.0, 376.0), (440.0, 584.0), (648.0, 792.0)]
    tops = [542.0, 422.0, 302.0]
    for (x0, x1), top in zip(xs, tops):
        x0, x1, top = x0 * s, x1 * s, top * s
        bars.append(((x0 + x1) / 2, (top + bottom) / 2,
                     (x1 - x0) / 2, (bottom - top) / 2, 38.0 * s))

    rows = []
    for y in range(size):
        py = y + 0.5
        row = bytearray()
        row.append(0)  # filter: None
        for x in range(size):
            px = x + 0.5
            a_bg = coverage(sd_round_rect(px, py, size / 2, size / 2,
                                          size / 2, size / 2, bg_r))
            if a_bg <= 0.0:
                row += b'\x00\x00\x00\x00'
                continue
            rgb, a = (float(BRAND[0]), float(BRAND[1]), float(BRAND[2])), a_bg
            for cx, cy, hw, hh, r in bars:
                if abs(px - cx) > hw + 1 or abs(py - cy) > hh + 1:
                    continue
                a_bar = coverage(sd_round_rect(px, py, cx, cy, hw, hh, r))
                if a_bar > 0.0:
                    rgb, a = over([float(c) for c in WHITE], a_bar, rgb, a)
            if opaque:
                a = 1.0
            row += bytes((int(rgb[0] + 0.5), int(rgb[1] + 0.5),
                          int(rgb[2] + 0.5), int(a * 255 + 0.5)))
        rows.append(bytes(row))
    return b''.join(rows)


def write_png(path, size, raw):
    def chunk(tag, data):
        c = tag + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c))

    ihdr = struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


if __name__ == '__main__':
    out, size, radius, opaque = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4] == 'opaque'
    n = write_png(out, size, render(size, radius, opaque))
    print(f'{out}  {size}x{size}  {n/1024:.1f} KB')
