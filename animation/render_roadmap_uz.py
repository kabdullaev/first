"""Ролик 4: анимация на пустое место (6.96–16.13 с), узбекский, чёрно-жёлто-белая.

Речь в этом месте: «Logtech Akademiyasida siz IT'ni noldan oʻrganasiz, real loyihalar
yordamida oʻrganasiz va mehnat bozorida talab yuqori boʻlgan koʻnikmalarga ega boʻlasiz.»
Выход (вся длина ролика, вне вставки — зелёный): roadmap_green_uz.mp4
"""
import math
import subprocess

from PIL import Image, ImageDraw

from render import BLACK, GREEN, GREY, H, W, WHITE, YELLOW, ease_back, ease_out, font, place, rrect, text_w
from render_grant_uz import card, ftext, marker, pill, safe, tile

FPS = 60
DURATION = 21.375
GAP = (6.96, 16.125)
NODES_Y = [560, 905, 1250]
LINE_X = 150


def bg(t):
    im = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(im)
    off = ((t - GAP[0]) * 40) % 90
    for gy in range(-90, H + 90, 90):
        for gx in range(0, W + 90, 90):
            x, y = gx - off * .5, gy + off
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(70, 62, 10))
    return im


def chart_tile(size, t, t0):
    """Плитка с растущими столбиками (спрос на рынке труда)."""
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    hs = [.25, .4, .55, .72]
    bw = s * .13
    for i, hh in enumerate(hs):
        p = ease_back((t - t0 - i * 0.12) / 0.35)
        if p <= 0:
            continue
        x = s * .18 + i * s * .17
        top = s * .82 - s * .62 * hh * p
        rrect(d, [x, top, x + bw, s * .82], s * .03, YELLOW)
    if t > t0 + 0.6:  # стрелка вверх
        a = ease_out((t - t0 - 0.6) / 0.3)
        d.line([(s * .2, s * .62), (s * .45, s * .45), (s * .58, s * .52), (s * .2 + s * .6 * a, s * .52 - s * .3 * a)],
               fill=WHITE, width=max(3, s // 22))
    return im


def step_card(n, t, t_in, icon, title_parts, sub_parts, extra=None):
    w, hh, h = 780, 60, 250
    im, d = card(w, h, f"{n}-QADAM", hh, 28)
    if t >= t_in:
        s = int(130 * (0.6 + 0.4 * ease_back((t - t_in) / 0.3)))
        ic = icon(t) if callable(icon) else tile(130, icon)
        im.alpha_composite(ic.resize((s, s)), (int(30 + 65 - s / 2), int(hh + 34 + 65 - s / 2)))
    fb = font("Black", 60)
    x = 196
    for txt, t0, mark in title_parts:
        if mark:
            marker(d, fb, txt, x, hh + 46, hh + 118, t, t0)
        ftext(im, (x, hh + 104), txt, fb, BLACK, t, t0)
        x += text_w(fb, txt) + 22
    fs = font("Bold", 38)
    x = 198
    for txt, t0 in sub_parts:
        ftext(im, (x, hh + 160), txt, fs, GREY, t, t0)
        x += text_w(fs, txt) + 14
    return im


def content(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # заголовок
    place(im, pill([("LOGTECH ", 7.00, BLACK, YELLOW), ("ACADEMY", 7.30, BLACK)], t, 64), W / 2, 300, t, 7.00,
          anchor="c")
    ftext(im, (W / 2, 420), "da siz:", font("Bold", 44), WHITE, t, 7.96, anchor="ms")
    # линия маршрута рисуется сверху вниз
    seg = [(8.60, NODES_Y[0] - 70, NODES_Y[0]), (9.95, NODES_Y[0], NODES_Y[1]), (12.25, NODES_Y[1], NODES_Y[2]),
           (14.0, NODES_Y[2], NODES_Y[2] + 200)]
    for t0, y0, y1 in seg:
        if t >= t0:
            y = y0 + (y1 - y0) * ease_out((t - t0) / 0.35)
            d.rectangle([LINE_X - 5, y0, LINE_X + 5, y], fill=YELLOW)
    # узлы с номерами
    for i, (y, t0) in enumerate(zip(NODES_Y, (8.70, 10.05, 12.35))):
        if t >= t0:
            r = 40 * ease_back((t - t0) / 0.3)
            if r > 2:
                d.ellipse([LINE_X - r - 8, y - r - 8, LINE_X + r + 8, y + r + 8], fill=BLACK)
                d.ellipse([LINE_X - r, y - r, LINE_X + r, y + r], fill=YELLOW)
                if r > 20:
                    d.text((LINE_X, y + 2), str(i + 1), font=font("Black", int(r * 1.1)), fill=BLACK, anchor="mm")
    # шаги
    c1 = step_card(1, t, 8.72, "code", [("IT'ni", 8.72, False), ("noldan", 9.18, True)], [("oʻrganasiz", 9.50)])
    place(im, c1, 230, NODES_Y[0] - 125, t, 8.72)
    c2 = step_card(2, t, 10.08, "monitor", [("Real", 10.08, False), ("loyihalar", 10.42, True)],
                   [("yordamida", 10.98), ("oʻrganasiz", 11.36)])
    place(im, c2, 230, NODES_Y[1] - 125, t, 10.08)
    c3 = step_card(3, t, 12.42, lambda tt: chart_tile(130, tt, 12.76), [("Talab", 13.18, False), ("yuqori", 13.44, True)],
                   [("mehnat bozorida", 12.42)])
    place(im, c3, 230, NODES_Y[2] - 125, t, 12.42)
    # финал: «KOʻNIKMALARGA EGA BOʻLASIZ»
    if t >= 14.12:
        blk = Image.new("RGBA", (860, 230), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blk)
        rrect(bd, [14, 16, 859, 229], 30, WHITE)
        rrect(bd, [0, 0, 845, 213], 30, YELLOW)
        bd.text((40, 78), "KOʻNIKMALARGA", font=font("Black", 72), fill=BLACK, anchor="lm")
        if t >= 15.14:
            p = ease_out((t - 15.14) / 0.2)
            lay = Image.new("RGBA", blk.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((40, 156), "EGA BOʻLASIZ", font=font("Black", 72),
                                     fill=BLACK + (int(255 * p),), anchor="lm")
            blk.alpha_composite(lay)
        chk = tile(120, "check")
        if t >= 15.34:
            s = int(120 * ease_back((t - 15.34) / 0.3))
            if s > 4:
                blk.alpha_composite(chk.resize((s, s)), (int(760 - s / 2), int(110 - s / 2)))
        place(im, blk, W / 2, 1560, t, 14.12, anchor="c", from_scale=0.6)
        # искры вокруг
        p = (t - 14.12) / 0.6
        if 0 < p < 1:
            for i in range(12):
                a = i * math.tau / 12
                r0, r1 = 460 + 120 * p, 500 + 160 * p
                d.line([(W / 2 + r0 * math.cos(a), 1560 + r0 * math.sin(a) * 0.4),
                        (W / 2 + r1 * math.cos(a), 1560 + r1 * math.sin(a) * 0.4)],
                       fill=YELLOW, width=max(2, int(12 * (1 - p))))
    return im


def full(t):
    im = bg(t)
    im.alpha_composite(safe(content(t)))
    return im


def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g0, g1 = GAP
    if t < g0 - 0.25 or t >= g1 + 0.3:
        return c
    dr = ImageDraw.Draw(c)
    if t < g0 + 0.25:                       # вход: жёлтая шторка снизу, за ней сцена
        p = ease_out((t - (g0 - 0.25)) / 0.5)
        dr.rectangle([0, int(H * (1 - p)), W, H], fill=YELLOW)
        if t >= g0:
            q = ease_out((t - g0) / 0.25)
            y = int(H * (1 - q))
            c.alpha_composite(full(t).crop((0, y, W, H)), (0, y))
    elif t < g1:
        c.alpha_composite(full(t))
    else:                                   # выход: уезжает вверх
        q = ease_out((t - g1) / 0.3)
        off = int(H * q)
        dr.rectangle([0, 0, W, H - off], fill=YELLOW)
        if q < 0.85:
            c.alpha_composite(full(g1 - 1e-3).crop((0, off + int(80 * (1 - q)), W, H)), (0, 0))
    return c


def main():
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", "roadmap_green_uz.mp4"], stdin=subprocess.PIPE)
    bgc = Image.new("RGBA", (W, H), GREEN + (255,))
    for i in range(n):
        t = i / FPS
        im = frame_rgba(t)
        ff.stdin.write(Image.alpha_composite(bgc, im).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
