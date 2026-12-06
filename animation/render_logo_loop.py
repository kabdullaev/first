"""Зацикленный водяной знак LOGTECH в IT-стиле (белый), на зелёном и с прозрачностью.

Логотип чисто белый, без обводки. Вокруг — тонкие дорожки как на микросхеме, по ним
плавно бегут импульсы данных; раз в цикл по логотипу проходит «сканирующая» полоса,
в которой логотип на мгновение рассыпается на пиксели. Цикл 4 с, без шва.
Запуск: python3 render_logo_loop.py путь/к/logo.png
"""
import math
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw

SIZE = 800
FPS = 60
LOOP = 4.0
GREEN = (0, 255, 0)
WHITE = (255, 255, 255)
LOGO_H = 440


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def load_mask(path):
    a = Image.open(path).convert("RGBA").split()[3]
    a = a.crop((270, 222, 756, 720))
    sc = LOGO_H / a.height
    a = a.resize((int(a.width * sc), LOGO_H), Image.LANCZOS)
    m = Image.new("L", (SIZE, SIZE), 0)
    m.paste(a, ((SIZE - a.width) // 2, (SIZE - a.height) // 2))
    return m


# дорожки-«трассы» (ломаные): начинаются у краёв логотипа и уходят наружу
TRACES = [
    [(250, 250), (200, 250), (170, 220), (110, 220)],
    [(250, 350), (90, 350)],
    [(250, 440), (200, 440), (170, 470), (110, 470)],
    [(608, 315), (650, 315), (680, 285), (720, 285)],
    [(508, 420), (710, 420)],
    [(560, 520), (620, 520), (650, 550), (700, 550)],
]
PHASES = [0.00, 0.35, 0.68, 0.18, 0.52, 0.85]


def path_point(pts, u):
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]
    d = u * sum(lens)
    for (a, b), L in zip(segs, lens):
        if d <= L:
            k = d / L if L else 0
            return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        d -= L
    return pts[-1]


def static_layer():
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for pts in TRACES:
        d.line(pts, fill=WHITE, width=3, joint="curve")
        x, y = pts[-1]
        d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=WHITE, width=3)
    return im


def pixel_logo(mask):
    small = mask.resize((SIZE // 10, SIZE // 10), Image.BILINEAR).point(lambda v: 255 if v > 70 else 0)
    pix = small.resize((SIZE, SIZE), Image.NEAREST)
    grid = Image.new("L", (SIZE, SIZE), 0)
    gd = ImageDraw.Draw(grid)
    for gx in range(0, SIZE, 10):
        for gy in range(0, SIZE, 10):
            gd.rectangle([gx + 1, gy + 1, gx + 8, gy + 8], fill=255)
    return ImageChops.multiply(pix, grid)


def frame(t, mask, base, pix):
    ph = (t % LOOP) / LOOP
    im = base.copy()
    d = ImageDraw.Draw(im)
    # импульсы данных: бегут от логотипа наружу с плавным разгоном и торможением
    for pts, off in zip(TRACES, PHASES):
        p = (ph + off) % 1.0
        if p < 0.55:
            u = smooth(p / 0.55)
            for k, r in ((0.0, 6), (0.035, 4.5), (0.07, 3)):
                uu = u - k
                if uu > 0:
                    x, y = path_point(pts, uu)
                    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE)
            if p > 0.48:
                x, y = pts[-1]
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=WHITE)
    # сканирующая полоса: внутри неё логотип показан пиксельной сеткой
    m = mask
    sp = ph / 0.45
    if 0 <= sp <= 1:
        y0 = int(175 + 450 * smooth(sp))
        band = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(band).rectangle([0, y0 - 45, SIZE, y0 + 45], fill=255)
        m = ImageChops.add(ImageChops.multiply(mask, ImageChops.invert(band)), ImageChops.multiply(pix, band))
        d.rectangle([150, y0 - 1, SIZE - 150, y0 + 1], fill=WHITE)
    im.paste(Image.new("RGBA", (SIZE, SIZE), WHITE + (255,)), (0, 0), m)
    return im


def main():
    mask = load_mask(sys.argv[1])
    base, pix = static_layer(), pixel_logo(mask)
    n = int(LOOP * FPS)
    common = ["ffmpeg", "-v", "error", "-y", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-f", "rawvideo"]
    green = subprocess.Popen(common + ["-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", "logo_loop_green.mp4"],
                             stdin=subprocess.PIPE)
    alpha = subprocess.Popen(common + ["-pix_fmt", "rgba", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                                       "-pix_fmt", "yuva444p10le", "logo_loop_alpha.mov"], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (SIZE, SIZE), GREEN + (255,))
    for i in range(n):
        im = frame(i / FPS, mask, base, pix)
        alpha.stdin.write(im.tobytes())
        green.stdin.write(Image.alpha_composite(bg, im).convert("RGB").tobytes())
    for p in (green, alpha):
        p.stdin.close()
        p.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
