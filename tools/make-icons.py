#!/usr/bin/env python3
"""Generate Zero-Trace app icons (192 and 512 px PNG) with no external libraries.

Drawing: gold shield on the page's near-black background, with a dark slash
across it (the "no trace" mark). Rendered by supersampling 4x and averaging,
then written as an 8-bit RGBA PNG with zlib.
"""
import math
import struct
import zlib
from pathlib import Path

SS = 4                      # supersample factor
BG = (0x05, 0x08, 0x0D)     # --bg on zero-trace.html
GOLD = (0xD4, 0xAF, 0x37)   # --gold on zero-trace.html
OUT = Path(__file__).resolve().parent.parent


def quad(p0, p1, p2, steps=24):
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        u = 1 - t
        pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    return pts


def shield_polygon():
    pts = [(0.28, 0.22), (0.72, 0.22), (0.72, 0.46)]
    pts += quad((0.72, 0.46), (0.72, 0.68), (0.50, 0.78))
    pts += quad((0.50, 0.78), (0.28, 0.68), (0.28, 0.46))
    return pts


def slash_polygon():
    a, b = (0.25, 0.77), (0.75, 0.23)      # runs past the shield edges
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    px, py = -dy / n * 0.036, dx / n * 0.036
    return [(a[0] + px, a[1] + py), (b[0] + px, b[1] + py),
            (b[0] - px, b[1] - py), (a[0] - px, a[1] - py)]


def spans(poly, y):
    """x-intersections of a horizontal line with a polygon."""
    xs = []
    for i, (x0, y0) in enumerate(poly):
        x1, y1 = poly[(i + 1) % len(poly)]
        if y0 == y1:
            continue
        if (y0 <= y < y1) or (y1 <= y < y0):
            xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def inside(runs, x):
    for a, b in runs:
        if a <= x < b:
            return True
    return False


def render(size):
    hi = size * SS
    shield = shield_polygon()
    slash = slash_polygon()
    rows = []
    for row in range(hi):
        y = (row + 0.5) / hi
        s_runs = spans(shield, y)
        c_runs = spans(slash, y)
        line = bytearray()
        for col in range(hi):
            x = (col + 0.5) / hi
            on = inside(s_runs, x) and not inside(c_runs, x)
            line.extend(GOLD if on else BG)
        rows.append(line)

    # box-filter down to the real size
    out = bytearray()
    for row in range(size):
        out.append(0)  # PNG filter: none
        for col in range(size):
            r = g = b = 0
            for sy in range(SS):
                line = rows[row * SS + sy]
                base = col * SS * 3
                for sx in range(SS):
                    o = base + sx * 3
                    r += line[o]
                    g += line[o + 1]
                    b += line[o + 2]
            n = SS * SS
            out.extend((r // n, g // n, b // n, 255))
    return bytes(out)


def png(size, pixels):
    raw = pixels
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


for s in (192, 512):
    path = OUT / f'icon-{s}.png'
    path.write_bytes(png(s, render(s)))
    print(f'wrote {path.name} ({path.stat().st_size} bytes)')
