#!/usr/bin/env python3
"""Generate the RoliBot branding art for this fork.

Draws one original robot mark (Pillow, supersampled) and writes it into every
place the old branding lived: Android launcher mipmaps, the Android 12+
splash icon, notification icons (white silhouette), the first-frame splash
stills (assets/mascots/brand-splash.*), the 1024 branding icon used by the
msix config, and a simple looping Lottie (assets/mascots/brand.json) of the
same robot so the launch animation matches the still.

Run from the repository root:  python3 scripts/generate-rolibot-icons.py
"""
import glob
import json
import os

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SS = 3  # supersampling factor while drawing the master


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_robot(im, cx, cy, w, mono=False):
    """Draw the robot head centred at (cx, cy) with head width w (final pixels)."""
    d = ImageDraw.Draw(im)
    head_w, head_h = w, 0.79 * w
    hx0, hy0 = cx - head_w / 2, cy - head_h / 2
    hx1, hy1 = cx + head_w / 2, cy + head_h / 2
    white = (255, 255, 255, 255) if mono else (233, 239, 248, 255)
    cyan = (255, 255, 255, 255) if mono else (34, 211, 238, 255)
    dark = (0, 0, 0, 0) if mono else (15, 30, 61, 255)
    u = w / 100.0  # one unit = 1% of head width

    # soft shadow under the head (colour mode only)
    if not mono:
        d.ellipse([cx - 30 * u, hy1 - 2 * u, cx + 30 * u, hy1 + 8 * u], fill=(2, 6, 23, 70))
    # antenna stem + orb
    d.rounded_rectangle([cx - 3.2 * u, hy0 - 26 * u, cx + 3.2 * u, hy0 + 2 * u], radius=3.2 * u, fill=cyan)
    ox, oy, orr = cx + 13 * u, hy0 - 31 * u, 10.5 * u
    d.ellipse([ox - orr, oy - orr, ox + orr, oy + orr], fill=cyan if not mono else white)
    if not mono:
        hr = 3.2 * u
        d.ellipse([ox - 4.5 * u, oy - 5.5 * u, ox - 4.5 * u + 2 * hr, oy - 5.5 * u + 2 * hr], fill=(255, 255, 255, 220))
    # ear knobs
    for sx in (-1, 1):
        ex = cx + sx * 53 * u
        d.rounded_rectangle([ex - 6 * u, cy - 13 * u, ex + 6 * u, cy + 13 * u], radius=6 * u, fill=cyan)
    # head + face
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=20 * u, fill=white)
    fx0, fy0, fx1, fy1 = cx - 23 * u, cy - 19 * u, cx + 23 * u, cy + 20 * u
    d.rounded_rectangle([fx0, fy0, fx1, fy1], radius=15 * u, fill=dark)
    if not mono:
        pink = (249, 168, 212, 255)
        for sx in (-1, 1):
            px = cx + sx * 17.5 * u
            d.ellipse([px - 4.6 * u, cy + 9 * u, px + 4.6 * u, cy + 16 * u], fill=pink)
        eye = (125, 249, 255, 255)
    else:
        eye = (0, 0, 0, 0)
    # eyes
    for sx in (-1, 1):
        ex = cx + sx * 11 * u
        d.ellipse([ex - 4.6 * u, cy - 10 * u, ex + 4.6 * u, cy + 5 * u], fill=eye)
        if not mono:
            hr = 1.5 * u
            d.ellipse([ex - 2 * u, cy - 7.5 * u, ex - 2 * u + 2 * hr, cy - 7.5 * u + 2 * hr], fill=(255, 255, 255, 255))
    # smile
    mw = 7 * u
    d.arc([cx - mw, cy + 2 * u, cx + mw, cy + 2 * u + 2.4 * mw], start=25, end=155, fill=eye, width=max(2, int(1.7 * u)))
    return im


def launcher_master(size=1024):
    s = size * SS
    im = Image.new("RGB", (s, s))
    top, bottom = (27, 42, 107), (8, 145, 178)
    d = ImageDraw.Draw(im)
    for y in range(s):
        d.line([(0, y), (s, y)], fill=lerp(top, bottom, y / s))
    im = im.convert("RGBA")
    draw_robot(im, s * 0.5, s * 0.545, s * 0.60)
    return im.resize((size, size), Image.LANCZOS)


def transparent_robot(size, frac=0.62):
    s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw_robot(im, s / 2, s * 0.54, s * frac)
    return im.resize((size, size), Image.LANCZOS)


def silhouette(size):
    s = size * SS
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw_robot(im, s / 2, s * 0.52, s * 0.72, mono=True)
    return im.resize((size, size), Image.LANCZOS)


def save_at(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    print("wrote", os.path.relpath(path, ROOT), img.size)


def main():
    master = launcher_master()
    save_at(master.convert("RGB"), os.path.join(ROOT, "client/assets/branding/rolibot_icon_1024.png"))

    for f in sorted(glob.glob(os.path.join(ROOT, "client/android/app/src/main/res/mipmap-*/ic_launcher.png"))):
        sz = Image.open(f).size[0]
        save_at(master.resize((sz, sz), Image.LANCZOS).convert("RGB"), f)

    for f in sorted(glob.glob(os.path.join(ROOT, "client/android/app/src/main/res/drawable-*/splash_icon.png"))):
        sz = Image.open(f).size[0]
        save_at(transparent_robot(sz), f)

    for f in sorted(glob.glob(os.path.join(ROOT, "client/android/app/src/main/res/drawable-*/ic_notification.png"))):
        sz = Image.open(f).size[0]
        save_at(silhouette(sz), f)

    # First-frame splash stills: robot placed where the old cloud sat in the
    # 256-unit composition crop (splashCloudBox), scaled to the 640px still.
    for name in ("brand-splash.webp", "brand-splash.png"):
        p = os.path.join(ROOT, "client/assets/mascots", name)
        if not os.path.exists(p):
            continue
        size = Image.open(p).size[0]
        s = size * SS
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        # cloud box (14, 19.75)-(240, 245.875) of 256 -> still pixels
        k = s / 226.0
        cx = (128 - 14) * k
        cy = (134 - 19.75) * k
        draw_robot(im, cx, cy, 150 * k)
        save_at(im.resize((size, size), Image.LANCZOS), p)

    write_brand_lottie()


def _shape(kind, color, **geom):
    g = {"ty": kind}
    g.update(geom)
    return g


def _group(shapes):
    tr = {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]},
          "s": {"a": 0, "k": [100, 100]}, "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}}
    return {"ty": "gr", "it": shapes + [tr]}


def _fill(rgb):
    return {"ty": "fl", "c": {"a": 0, "k": [rgb[0], rgb[1], rgb[2], 1]}, "o": {"a": 0, "k": 100}}


def _rect(x, y, w, h, r):
    return {"ty": "rc", "p": {"a": 0, "k": [x, y]}, "s": {"a": 0, "k": [w, h]}, "r": {"a": 0, "k": r}}


def _ellipse(x, y, w, h):
    return {"ty": "el", "p": {"a": 0, "k": [x, y]}, "s": {"a": 0, "k": [w, h]}}


def write_brand_lottie():
    white = (0.914, 0.937, 0.973)
    cyan = (0.133, 0.827, 0.933)
    dark = (0.059, 0.118, 0.239)
    smile = {
        "ty": "sh",
        "ks": {"a": 0, "k": {"i": [[8.5, -2.5], [0, 7], [-8.5, -2.5]],
                              "o": [[-3.5, 6], [3.5, 6], [0, 0]],
                              "v": [[-13, 24], [0, 36], [13, 24]], "c": False}},
    }
    shapes = [
        _group([_rect(0, -62, 11, 30, 5.5), _fill(cyan)]),                       # antenna stem
        _group([_ellipse(16, -84, 36, 36), _fill(cyan)]),                       # orb
        _group([_rect(-84, 6, 20, 44, 10), _fill(cyan)]),                       # ears
        _group([_rect(84, 6, 20, 44, 10), _fill(cyan)]),
        _group([_rect(0, 6, 150, 118, 34), _fill(white)]),                      # head
        _group([_rect(0, 10, 104, 78, 26), _fill(dark)]),                       # face
        _group([_ellipse(-27, 2, 19, 28), _fill(cyan)]),                        # eyes
        _group([_ellipse(27, 2, 19, 28), _fill(cyan)]),
        _group([smile, {"ty": "st", "c": {"a": 0, "k": [cyan[0], cyan[1], cyan[2], 1]},
                        "o": {"a": 0, "k": 100}, "w": {"a": 0, "k": 6},
                        "lc": 2, "lj": 2}]),
    ]
    bob = {"a": 1, "k": [
        {"i": {"x": [0.667], "y": [1]}, "o": {"x": [0.333], "y": [0]}, "t": 0, "s": [128, 134, 0]},
        {"i": {"x": [0.667], "y": [1]}, "o": {"x": [0.333], "y": [0]}, "t": 60, "s": [128, 125, 0]},
        {"t": 120, "s": [128, 134, 0]},
    ]}
    layer = {
        "ddd": 0, "ind": 1, "ty": 4, "nm": "RoliBot", "sr": 1,
        "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 0, "k": 0}, "p": bob,
               "a": {"a": 0, "k": [0, 0, 0]}, "s": {"a": 0, "k": [100, 100, 100]}},
        "ao": 0, "shapes": shapes, "ip": 0, "op": 120, "st": 0,
    }
    doc = {"v": "5.7.4", "fr": 60, "ip": 0, "op": 120, "w": 256, "h": 256,
           "nm": "RoliBot splash", "ddd": 0, "assets": [], "layers": [layer]}
    p = os.path.join(ROOT, "client/assets/mascots/brand.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump(doc, f, separators=(",", ":"))
    print("wrote", os.path.relpath(p, ROOT), os.path.getsize(p), "bytes")


if __name__ == "__main__":
    main()
