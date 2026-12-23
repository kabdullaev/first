"""Новогодняя анимация под озвучку «И наверняка уже многие придумали свой план...» (русский).
Полноэкранный ролик 1080x1920, чёрно-жёлто-белый + снег, гирлянда, логотип LOGTECH в финале.

python3 render_newyear_ru.py <logo.png> <voice.mov>  ->  newyear_ru.mp4
"""
import math
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from render import BLACK, GREY, H, W, WHITE, YELLOW, clamp, ease_back, ease_out, font, icon_tile, rrect, text_w

FPS = 30
DURATION = 7.6
SAFE = 0.86
RED = (222, 32, 48)
DARKRED = (150, 14, 28)

# ------------------------------------------------------------------ фон: снег + гирлянда + сугробы
rnd = random.Random(7)
FLAKES = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2, 7), rnd.uniform(40, 140), rnd.uniform(0, 6.28))
          for _ in range(170)]


def bg_static():
    y = np.linspace(0, 1, H)[:, None, None]
    base = np.zeros((H, W, 3), np.float32)
    base[:] = np.array([12, 12, 14])
    base += (1 - y) * np.array([10, 10, 6])
    xx = np.linspace(-1, 1, W)[None, :, None]
    glow = np.exp(-((xx ** 2) / 0.35 + ((y - 0.45) ** 2) / 0.12)) * 26
    base += glow * np.array([1.0, 0.85, 0.0])
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # сугробы
    for cx, r, col in ((150, 260, (235, 235, 235)), (560, 330, (250, 250, 250)), (980, 280, (238, 238, 238))):
        d.ellipse([cx - r * 1.6, H - 170 - r * 0.35, cx + r * 1.6, H - 170 + r * 1.6], fill=col)
    for gx, gy, gw, gh in ((70, 1650, 190, 150), (250, 1700, 130, 110), (830, 1640, 180, 160)):
        d.rounded_rectangle([gx, gy, gx + gw, gy + gh], 12, fill=RED)
        d.rectangle([gx, gy, gx + gw, gy + 26], fill=DARKRED)
        d.rectangle([gx + gw / 2 - 12, gy, gx + gw / 2 + 12, gy + gh], fill=YELLOW)
        cx = gx + gw / 2
        d.polygon([(cx, gy), (cx - 46, gy - 34), (cx - 40, gy + 6)], fill=YELLOW)
        d.polygon([(cx, gy), (cx + 46, gy - 34), (cx + 40, gy + 6)], fill=YELLOW)
        d.ellipse([cx - 12, gy - 12, cx + 12, gy + 12], fill=YELLOW)
    return im


BG = bg_static()

GARLAND = []
for row, (y0, sag) in enumerate(((60, 90), (40, 60))):
    pts = [(x, y0 + sag * (1 - ((x - W / 2) / (W / 2)) ** 2)) for x in range(-20, W + 21, 12)]
    GARLAND.append(pts)


def draw_garland(d, t, glow_layer):
    gd = ImageDraw.Draw(glow_layer)
    for k, pts in enumerate(GARLAND):
        d.line(pts, fill=(60, 60, 60), width=3)
        for i in range(k, len(pts), 7):
            x, y = pts[i]
            on = 0.5 + 0.5 * math.sin(t * 5 + i * 0.9 + k)
            col = (YELLOW, RED, WHITE)[(i // 7) % 3]
            c = tuple(int(v * (0.45 + 0.55 * on)) for v in col)
            d.ellipse([x - 8, y + 4, x + 8, y + 24], fill=c)
            d.rectangle([x - 4, y - 2, x + 4, y + 6], fill=(80, 80, 80))
            r = 22 * on
            gd.ellipse([x - r, y + 14 - r, x + r, y + 14 + r], fill=col + (int(120 * on),))


BAUBLES = [(120, 150, 44, RED), (300, 250, 34, YELLOW), (790, 220, 40, RED), (965, 130, 32, WHITE),
           (560, 120, 28, RED)]


def draw_baubles(d, t):
    for i, (x0, ln, r, col) in enumerate(BAUBLES):
        y0 = 60 + 90 * (1 - ((x0 - W / 2) / (W / 2)) ** 2)
        a = 0.12 * math.sin(t * 1.8 + i * 1.7)
        x1, y1 = x0 + ln * math.sin(a), y0 + ln * math.cos(a)
        d.line([(x0, y0), (x1, y1)], fill=(150, 150, 150), width=2)
        d.rectangle([x1 - 8, y1 - 4, x1 + 8, y1 + 8], fill=(200, 170, 40))
        cy = y1 + 6 + r
        dark = tuple(int(v * 0.6) for v in col)
        d.ellipse([x1 - r, cy - r, x1 + r, cy + r], fill=dark)
        d.ellipse([x1 - r * 0.9, cy - r * 0.95, x1 + r * 0.85, cy + r * 0.8], fill=col)
        d.ellipse([x1 - r * 0.55, cy - r * 0.6, x1 - r * 0.2, cy - r * 0.25], fill=(255, 255, 255, 220))


def draw_snow(d, t, speed=1.0):
    for x0, y0, r, v, ph in FLAKES:
        y = (y0 + v * t * speed) % (H + 20) - 10
        x = x0 + 22 * math.sin(t * 1.3 + ph)
        a = int(150 + 100 * (r / 7))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))


# ------------------------------------------------------------------ спрайты
def ic_tile(s, kind):
    if kind == "phone":
        return icon_tile(s, "phone")
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    lw = max(3, s // 14)
    if kind == "game":
        rrect(d, [s * .14, s * .32, s * .86, s * .68], s * .16, YELLOW)
        d.rectangle([s * .27, s * .47, s * .41, s * .53], fill=BLACK)
        d.rectangle([s * .31, s * .43, s * .37, s * .57], fill=BLACK)
        d.ellipse([s * .6, s * .42, s * .67, s * .49], fill=BLACK)
        d.ellipse([s * .68, s * .5, s * .75, s * .57], fill=BLACK)
    elif kind == "tiktok":
        d.text((s * .52, s * .52), "♪", font=font("Black", int(s * .62)), fill=WHITE, anchor="mm")
        d.text((s * .48, s * .5), "♪", font=font("Black", int(s * .62)), fill=YELLOW, anchor="mm")
    elif kind == "tv":
        rrect(d, [s * .16, s * .26, s * .84, s * .7], s * .06, YELLOW)
        rrect(d, [s * .22, s * .32, s * .78, s * .64], s * .03, BLACK)
        d.polygon([(s * .44, s * .4), (s * .44, s * .56), (s * .58, s * .48)], fill=WHITE)
        d.rectangle([s * .4, s * .72, s * .6, s * .76], fill=YELLOW)
    elif kind == "tree":
        for i, (w, y) in enumerate(((.18, .2), (.26, .36), (.34, .52))):
            d.polygon([(s * .5, s * y), (s * (.5 + w), s * (y + .24)), (s * (.5 - w), s * (y + .24))], fill=YELLOW)
        d.rectangle([s * .45, s * .76, s * .55, s * .86], fill=WHITE)
        d.text((s * .5, s * .17), "★", font=font("Black", int(s * .2)), fill=WHITE, anchor="mm")
    return im


ITEMS = [("phone", "Телефон", 2.72), ("game", "Игры", 3.26), ("tiktok", "TikTok", 3.70), ("tv", "Сериалы", 4.16)]
NW, NH = 800, 760


def notepad(t):
    im = Image.new("RGBA", (NW, NH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, NW - 1, NH - 1], 36, WHITE)
    rrect(d, [0, 0, NW - 1, 130], 36, BLACK)
    d.rectangle([0, 100, NW - 1, 130], fill=WHITE)
    im.alpha_composite(ic_tile(84, "tree"), (36, 10))
    d.text((140, 54), "ПЛАН НА КАНИКУЛЫ", font=font("Black", 46), fill=WHITE, anchor="lm")
    bx, by = NW - 70, 64     # красный бант
    d.polygon([(bx, by), (bx - 52, by - 34), (bx - 52, by + 34)], fill=RED)
    d.polygon([(bx, by), (bx + 52, by - 34), (bx + 52, by + 34)], fill=RED)
    d.polygon([(bx - 6, by), (bx - 30, by + 66), (bx - 14, by + 60)], fill=DARKRED)
    d.polygon([(bx + 6, by), (bx + 30, by + 66), (bx + 14, by + 60)], fill=DARKRED)
    d.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=DARKRED)
    for i in range(4):   # пружинки блокнота
        x = 220 + i * 120
        d.rounded_rectangle([x, -14, x + 22, 30], 10, fill=YELLOW)
    for i, (ic, label, t0) in enumerate(ITEMS):
        y = 160 + i * 145
        d.line([(40, y + 130), (NW - 40, y + 130)], fill=(225, 225, 225), width=3)
        if t < t0:
            continue
        p = ease_back((t - t0) / 0.3)
        q = ease_out((t - t0) / 0.25)
        s = max(4, int(104 * (0.5 + 0.5 * p)))
        im.alpha_composite(ic_tile(104, ic).resize((s, s)), (int(52 + 52 - s / 2), int(y + 12 + 52 - s / 2)))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((190, y + 66 + 18 * (1 - q)), label, font=font("Black", 64),
                                 fill=BLACK + (int(255 * q),), anchor="lm")
        im.alpha_composite(lay)
        # чекбокс
        bx, by = NW - 130, y + 30
        rrect(d, [bx, by, bx + 72, by + 72], 16, BLACK)
        if t >= t0 + 0.15:
            c = ease_out((t - t0 - 0.15) / 0.2)
            a = (bx + 16, by + 38)
            m = (bx + 30, by + 54)
            e = (bx + 58, by + 20)
            if c < 0.4:
                d.line([a, (a[0] + (m[0] - a[0]) * c / 0.4, a[1] + (m[1] - a[1]) * c / 0.4)], fill=YELLOW, width=9)
            else:
                k = (c - 0.4) / 0.6
                d.line([a, m, (m[0] + (e[0] - m[0]) * k, m[1] + (e[1] - m[1]) * k)], fill=YELLOW, width=9,
                       joint="curve")
    return im


def calendar(day):
    w, h = 250, 270
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 30, WHITE)
    rrect(d, [0, 0, w - 1, 80], 30, RED)
    d.rectangle([0, 50, w - 1, 80], fill=RED)
    d.text((w / 2, 42), "ЯНВАРЬ", font=font("Black", 36), fill=WHITE, anchor="mm")
    d.text((w / 2, 176), str(day), font=font("Black", 140), fill=BLACK, anchor="mm")
    return im


def headline(parts, t, size=62, maxw=900, mark=None):
    """parts: [(word, t0)], mark — слово на жёлтом маркере. Возвращает спрайт по центру."""
    f = font("Black", size)
    sp = size * 0.3
    lines, cur, cw = [], [], 0
    for wd, t0 in parts:
        ww = text_w(f, wd)
        if cur and cw + sp + ww > maxw:
            lines.append((cur, cw)); cur, cw = [], 0
        cw += (sp if cur else 0) + ww
        cur.append((wd, t0, ww))
    lines.append((cur, cw))
    lh = int(size * 1.32)
    im = Image.new("RGBA", (maxw + 60, lh * len(lines) + 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (ln, lw) in enumerate(lines):
        x = (im.width - lw) / 2
        y = 15 + i * lh + lh / 2
        for wd, t0, ww in ln:
            if t >= t0:
                q = ease_out((t - t0) / 0.22)
                if wd == mark:
                    mw = (ww + 36) * ease_out((t - t0) / 0.25)
                    rrect(d, [x - 18, y - size * 0.62, x - 18 + mw, y + size * 0.62], 18, YELLOW)
                lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
                col = BLACK if wd == mark else WHITE
                ImageDraw.Draw(lay).text((x, y + 16 * (1 - q)), wd, font=f, fill=col + (int(255 * q),), anchor="lm")
                im.alpha_composite(lay)
            x += ww + sp
    return im


def put(c, sp, cx, cy, alpha=1.0, scale=1.0):
    if sp is None or alpha <= 0:
        return
    if scale != 1.0:
        sp = sp.resize((max(1, int(sp.width * scale)), max(1, int(sp.height * scale))))
    if alpha < 1:
        a = sp.getchannel("A").point(lambda v: int(v * alpha))
        sp = sp.copy(); sp.putalpha(a)
    c.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))


def load_logo(path):
    im = Image.open(path).convert("RGBA")
    a = im.getchannel("A")
    bb = a.getbbox()
    a = a.crop(bb)
    white = Image.new("RGBA", a.size, WHITE + (0,))
    white.putalpha(a)
    return white


# ------------------------------------------------------------------ кадр
def frame(t, logo, logo_glow):
    c = BG.copy()
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 1) заголовок
    p1 = [("И", 0.0), ("наверняка", 0.62), ("уже", 1.02), ("многие", 1.14), ("придумали", 1.36)]
    if t < 4.70:
        out = clamp((t - 4.45) / 0.25)
        put(fg, headline(p1, t, 58), W / 2, 470 - 40 * ease_out(clamp((t - 2.5) / 0.4)), 1 - out)
        put(fg, headline([("свой", 1.90), ("план", 2.04)], t, 120, mark="план"), W / 2,
            660 - 40 * ease_out(clamp((t - 2.5) / 0.4)), 1 - out)
    else:
        fo = 1 - clamp((t - 5.95) / 0.3)
        put(fg, headline([("И", 4.78), ("так", 5.02)], t, 64), W / 2, 440, fo)
        hl = headline([("КАЖДЫЙ", 5.16), ("ДЕНЬ", 5.16)], t, 96, mark=None)
        if t >= 5.16:
            p = ease_back((t - 5.16) / 0.35)
            box = Image.new("RGBA", (hl.width, hl.height), (0, 0, 0, 0))
            rrect(ImageDraw.Draw(box), [40, 0, hl.width - 40, hl.height - 1], 30, YELLOW)
            hl2 = headline([("КАЖДЫЙ", 0), ("ДЕНЬ", 0)], 9, 96)
            px = np.array(hl2)
            px[..., :3] = np.where(px[..., 3:4] > 0, 14, px[..., :3])
            box.alpha_composite(Image.fromarray(px))
            put(fg, box, W / 2, 570, fo, 0.6 + 0.4 * p)

    # 2) блокнот
    if 2.30 <= t < 6.3:
        tin = ease_back(clamp((t - 2.30) / 0.45))
        tout = clamp((t - 5.95) / 0.35)
        shake = 0
        if 4.78 <= t < 5.95:
            shake = 6 * math.sin(t * 40) * (1 - clamp((t - 4.78) / 1.1))
        put(fg, notepad(t), W / 2 + shake, 1180 + 500 * (1 - tin) + 200 * ease_out(tout), 1 - tout)
        if 4.78 <= t:
            day = 1 + min(13, int((t - 4.78) / 0.085))
            p = ease_back(clamp((t - 4.78) / 0.3))
            cal = calendar(day).rotate(8, resample=Image.BICUBIC, expand=True)
            put(fg, cal, W / 2 + 300, 790 + 30 * (1 - p), 1 - tout, 0.5 + 0.5 * p)

    # 3) финал с логотипом
    if t >= 5.95:
        p = ease_out(clamp((t - 5.95) / 0.6))
        s = 0.82 + 0.18 * ease_back(clamp((t - 5.95) / 0.6))
        pulse = 0.75 + 0.25 * math.sin((t - 5.95) * 3)
        put(glow, logo_glow, W / 2, 860, p * pulse, s)
        put(fg, logo, W / 2, 860, p, s)
        f = font("Black", 58)
        if t >= 6.45:
            q = ease_back(clamp((t - 6.45) / 0.35))
            tag = Image.new("RGBA", (text_w(f, "КАНИКУЛЫ С ПОЛЬЗОЙ") + 80, 104), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            rrect(td, [0, 0, tag.width - 1, 103], 28, YELLOW)
            td.text((tag.width / 2, 54), "КАНИКУЛЫ С ПОЛЬЗОЙ", font=f, fill=BLACK, anchor="mm")
            put(fg, tag, W / 2, 1330, min(1, q), 0.7 + 0.3 * q)
        if t >= 6.75:
            q = ease_out(clamp((t - 6.75) / 0.3))
            f2 = font("Black", 54)
            ny = Image.new("RGBA", (text_w(f2, "С Новым годом!") + 70, 92), (0, 0, 0, 0))
            nd = ImageDraw.Draw(ny)
            rrect(nd, [0, 0, ny.width - 1, 91], 26, RED)
            nd.text((ny.width / 2, 48), "С Новым годом!", font=f2, fill=WHITE, anchor="mm")
            put(fg, ny, W / 2, 1460 + 20 * (1 - q), q)

    # сжатие к центру (безопасная зона Instagram), фон и снег — на весь кадр
    fg = fg.resize((int(W * SAFE), int(H * SAFE)), Image.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2))

    draw_garland(d, t, glow)
    draw_baubles(d, t)
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    c.alpha_composite(layer)
    snow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_snow(ImageDraw.Draw(snow), t)
    c.alpha_composite(snow)
    return c.convert("RGB")


def main():
    logo_path, voice = sys.argv[1], sys.argv[2]
    lg = load_logo(logo_path)
    lg = lg.resize((560, int(560 * lg.height / lg.width)), Image.LANCZOS)
    gl = Image.new("RGBA", (lg.width + 200, lg.height + 200), (0, 0, 0, 0))
    ycol = Image.new("RGBA", lg.size, YELLOW + (0,))
    ycol.putalpha(lg.getchannel("A"))
    gl.alpha_composite(ycol, (100, 100))
    gl = gl.filter(ImageFilter.GaussianBlur(30))
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-i", "-", "-i", voice, "-map", "0:v", "-map", "1:a",
                           "-af", f"atrim=0:6.1,afade=t=out:st=5.85:d=0.25,apad", "-t", str(DURATION),
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "newyear_ru.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS, lg, gl).tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
