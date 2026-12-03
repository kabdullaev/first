"""Ролик 3 («100% chegirma»), узбекский. Стиль как render.py: UI-карточки сверху,
субтитры-плашки снизу, а на пустом месте ролика (4.96–12.83 с) — полноэкранная анимация.

Речь:
  Endi Logtech Academy’da 100% chegirma asosida taʼlim olishingiz mumkin.
  Agar siz ijtimoiy reestrda boʻlsangiz yoki 18 yoshdan katta ishsiz fuqaro boʻlsangiz,
  bu imkoniyat aynan siz uchun.
  Dasturlash, AI, kompyuter savodxonligi, ingliz tili va boshqa zamonaviy kasblarni bepul oʻrganing.
  Imkoniyatni qoʻldan boy bermang. Barcha kurslarimiz uchun qabullar ochiq.
Выход: grant_green_uz.mp4 и grant_alpha_uz.mov
"""
import math
import subprocess

from PIL import Image, ImageDraw

from render import (BADGE, BLACK, GREEN, GREY, H, W, WHITE, YELLOW, clamp, dots, ease_back, ease_out, font,
                    icon_tile, place, rrect, text_w)

FPS = 60
DURATION = 24.167
GAP = (4.96, 12.83)   # пустое место в исходном ролике

# ------------------------------------------------------------------ субтитры
KEY = {"100%", "chegirma", "ijtimoiy", "reestrda", "18", "ishsiz", "aynan", "siz", "uchun.", "bepul",
       "ochiq.", "Logtech", "Academy’da"}
SUBS = [
    (0.00, 1.78, [("Endi,", 0.00), ("Logtech", 0.64), ("Academy’da", 1.18)]),
    (1.78, 3.16, [("100%", 1.78), ("chegirma", 2.34), ("asosida", 2.84)]),
    (3.16, 4.56, [("taʼlim", 3.16), ("olishingiz", 3.70), ("mumkin.", 4.00)]),
    (4.56, 7.10, [("Agar", 4.56), ("siz", 5.12), ("ijtimoiy", 5.30), ("reestrda", 6.08), ("boʻlsangiz,", 6.60)]),
    (7.10, 8.88, [("yoki", 7.12), ("18", 7.62), ("yoshdan", 7.98), ("katta", 8.48)]),
    (8.88, 10.10, [("ishsiz", 8.88), ("fuqaro", 9.20), ("boʻlsangiz,", 9.52)]),
    (10.10, 12.40, [("bu", 10.10), ("imkoniyat", 10.26), ("aynan", 10.98), ("siz", 11.42), ("uchun.", 11.74)]),
    (13.48, 14.84, [("Dasturlash,", 13.48), ("AI,", 14.26)]),
    (14.84, 16.02, [("kompyuter", 14.84), ("savodxonligi,", 15.38)]),
    (16.02, 17.32, [("ingliz", 16.02), ("tili", 16.30), ("va", 16.78), ("boshqa", 16.92), ("zamonaviy", 17.08)]),
    (17.32, 19.20, [("kasblarni", 17.32), ("bepul", 17.88), ("oʻrganing.", 18.62)]),
    (19.28, 21.20, [("Imkoniyatni", 19.28), ("qoʻldan", 19.98), ("boy", 20.58), ("bermang.", 20.82)]),
    (21.22, DURATION, [("Barcha", 21.22), ("kurslarimiz", 21.60), ("uchun", 22.08), ("qabullar", 22.42),
                       ("ochiq.", 23.10)]),
]
SUB_CY = 1580


def subtitle(t):
    seg = next((s for s in SUBS if s[0] <= t < s[1]), None)
    if not seg:
        return None, None
    start, end, words = seg
    f = font("Black", 64)
    space, pad_x, pad_y, lh = 20, 34, 22, 84
    lines, cur, cw = [], [], 0
    for wd, t0 in words:
        ww = text_w(f, wd)
        if cur and cw + space + ww > 880:
            lines.append((cur, cw)); cur, cw = [], 0
        cw += (space if cur else 0) + ww
        cur.append((wd, t0, ww))
    lines.append((cur, cw))
    bw = max(c for _, c in lines) + 2 * pad_x
    bh = len(lines) * lh + 2 * pad_y - 10
    im = Image.new("RGBA", (bw + 14, bh + 14), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [10, 12, bw + 10, bh + 12], 30, YELLOW)        # жёлтая «тень»-подложка
    rrect(d, [0, 0, bw, bh], 30, BLACK)
    times = [w[1] for w in words] + [end]
    k = 0
    for i, (ln, lw) in enumerate(lines):
        x = (bw - lw) / 2
        y = pad_y + i * lh + lh / 2 - 6
        for wd, t0, ww in ln:
            active = t0 <= t < times[k + 1]
            if active:
                p = ease_back((t - t0) / 0.16)
                rrect(d, [x - 10, y - 38 * p, x + ww + 10, y + 38 * p], 14, YELLOW)
                col = BLACK
            else:
                col = YELLOW if wd in KEY else WHITE
            d.text((x, y), wd, font=f, fill=col, anchor="lm")
            x += ww + space
            k += 1
    return im, start


# ------------------------------------------------------------------ иконки
def tile(size, kind):
    if kind in ("code", "robot", "phone", "cap"):
        return icon_tile(size, kind)
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    lw = max(3, s // 16)
    if kind == "ai":
        rrect(d, [s * .27, s * .27, s * .73, s * .73], s * .06, YELLOW)
        for i in range(3):
            o = s * (.36 + i * .14)
            for a, b, c, e in ((o, .14, o, .27), (o, .73, o, .86), (.14, o, .27, o), (.73, o, .86, o)):
                pass
            d.line([o, s * .15, o, s * .27], fill=YELLOW, width=lw)
            d.line([o, s * .73, o, s * .85], fill=YELLOW, width=lw)
            d.line([s * .15, o, s * .27, o], fill=YELLOW, width=lw)
            d.line([s * .73, o, s * .85, o], fill=YELLOW, width=lw)
        d.text((s * .5, s * .51), "AI", font=font("Black", int(s * .24)), fill=BLACK, anchor="mm")
    elif kind == "monitor":
        rrect(d, [s * .16, s * .22, s * .84, s * .66], s * .05, YELLOW)
        rrect(d, [s * .22, s * .28, s * .78, s * .6], s * .02, BLACK)
        d.rectangle([s * .45, s * .66, s * .55, s * .76], fill=YELLOW)
        rrect(d, [s * .32, s * .74, s * .68, s * .8], s * .02, YELLOW)
    elif kind == "en":
        d.text((s * .5, s * .5), "EN", font=font("Black", int(s * .4)), fill=YELLOW, anchor="mm")
    elif kind == "doc":
        rrect(d, [s * .25, s * .15, s * .75, s * .85], s * .05, YELLOW)
        for i in range(3):
            d.rectangle([s * .33, s * (.28 + i * .12), s * .67, s * (.28 + i * .12) + lw], fill=BLACK)
        d.line([(s * .38, s * .68), (s * .47, s * .76), (s * .64, s * .58)], fill=BLACK, width=lw + 2)
    elif kind == "person":
        d.ellipse([s * .37, s * .18, s * .63, s * .44], fill=YELLOW)
        d.pieslice([s * .22, s * .5, s * .78, s * 1.06], 180, 360, fill=YELLOW)
    elif kind == "check":
        d.line([(s * .26, s * .52), (s * .43, s * .68), (s * .74, s * .34)], fill=YELLOW, width=lw * 2)
    return im


# ------------------------------------------------------------------ карточки
def card(w, h, label, hh=64, label_size=30):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 26, WHITE)
    rrect(d, [0, 0, w - 1, hh + 26], 26, BLACK)
    d.rectangle([0, hh, w - 1, hh + 26], fill=WHITE)
    x = dots(d, 28, hh // 2, 6 if hh < 60 else 7)
    d.text((x, hh // 2), label, font=font("Bold", label_size), fill=WHITE, anchor="lm")
    return im, d


def ftext(im, xy, text, f, col, t, t0, anchor="ls", rise=20):
    if t < t0:
        return
    p = ease_out((t - t0) / 0.22)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0], xy[1] + rise * (1 - p)), text, font=f, fill=col + (int(255 * p),),
                               anchor=anchor)
    im.alpha_composite(layer)


def marker(d, f, text, x, y_top, y_bot, t, t0):
    mw = int((text_w(f, text) + 24) * ease_out((t - t0 - 0.05) / 0.25))
    if t >= t0 and mw > 0:
        rrect(d, [x - 12, y_top, x - 12 + mw, y_bot], 14, YELLOW)


def card_discount(t):
    w, hh, h = 900, 64, 300
    im, d = card(w, h, "IMKONIYAT", hh)
    ftext(im, (40, hh + 64), "Logtech Academy’da", font("SemiBold", 40), GREY, t, 0.64)
    fb = font("Black", 96)
    if t >= 1.78:
        n = int(round(100 * ease_out((t - 1.78) / 0.55)))
        ftext(im, (40, hh + 168), f"{n}%", fb, BLACK, t, 1.78, rise=0)
    fx = 40 + text_w(fb, "100%") + 34
    fm = font("Black", 56)
    marker(d, fm, "chegirma", fx, hh + 106, hh + 170, t, 2.34)
    ftext(im, (fx, hh + 158), "chegirma", fm, BLACK, t, 2.34)
    # прогресс-бар
    rrect(d, [40, hh + 196, w - 220, hh + 214], 9, (232, 232, 232))
    if t >= 1.78:
        pw = (w - 260) * ease_out((t - 1.78) / 0.55)
        if pw > 18:
            rrect(d, [40, hh + 196, 40 + pw, hh + 214], 9, YELLOW)
    if t >= 0.3:
        s = int(150 * (0.6 + 0.4 * ease_back((t - 0.3) / 0.3)))
        im.alpha_composite(tile(150, "cap").resize((s, s)), (int(w - 185 + 75 - s / 2), int(hh + 52 + 75 - s / 2)))
    return im


COURSES = [("Dasturlash", "code", 13.48), ("AI", "ai", 14.26), ("Kompyuter savodxonligi", "monitor", 14.84),
           ("Ingliz tili", "en", 16.02)]


def course_mini(title, icon):
    w, hh, h = 490, 46, 144
    im, d = card(w, h, "KURS", hh, 24)
    im.alpha_composite(tile(76, icon), (22, hh + 12))
    f = font("Black", 40)
    words = title.split()
    if text_w(f, title) > w - 140:
        f = font("Black", 32)
        if text_w(f, title) > w - 140 and len(words) > 1:
            d.text((116, hh + 44), words[0], font=f, fill=BLACK, anchor="ls")
            d.text((116, hh + 82), " ".join(words[1:]), font=f, fill=BLACK, anchor="ls")
            return im
    d.text((116, hh + 66), title, font=f, fill=BLACK, anchor="ls")
    return im


MINIS = [course_mini(n, i) for n, i, _ in COURSES]


def pill(parts, t, size=56):
    f = font("Black", size)
    vis = [p for p in parts if t >= p[1]]
    if not vis:
        return None
    pad, h = 32, int(size * 1.75)
    full = text_w(f, "".join(p[0] for p in parts))
    prev = text_w(f, "".join(p[0] for p in vis[:-1])) if len(vis) > 1 else 0
    cur = text_w(f, "".join(p[0] for p in vis))
    pw = prev + (cur - prev) * ease_out((t - vis[-1][1]) / 0.22)
    im = Image.new("RGBA", (int(full + 2 * pad + 4), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bg = parts[0][3] if len(parts[0]) > 3 else BLACK
    rrect(d, [0, 0, int(pw + 2 * pad), h - 1], 24, bg)
    x = pad
    for p in vis:
        ftext(im, (x, h / 2 + 2), p[0], f, p[2], t, p[1], anchor="lm", rise=0)
        x += f.getlength(p[0])
    return im


def card_admission(t):
    w, hh, h = 900, 64, 250
    im, d = card(w, h, "QABUL", hh)
    # пульсирующая жёлтая точка «онлайн»
    if t >= 21.22:
        r = 16 + 6 * (0.5 + 0.5 * math.sin((t - 21.22) * 6))
        d.ellipse([w - 70 - r, hh / 2 - r, w - 70 + r, hh / 2 + r], fill=YELLOW)
    ftext(im, (40, hh + 66), "Barcha kurslarimiz uchun", font("SemiBold", 40), GREY, t, 21.22)
    fb = font("Black", 84)
    ftext(im, (40, hh + 160), "Qabullar", fb, BLACK, t, 22.42)
    x2 = 40 + text_w(fb, "Qabullar") + 30
    marker(d, fb, "ochiq", x2, hh + 86, hh + 178, t, 23.10)
    ftext(im, (x2, hh + 160), "ochiq", fb, BLACK, t, 23.10)
    return im


# ------------------------------------------------------------------ полноэкранная вставка (пустое место)
def gap_scene(t):
    t0, t1 = GAP
    lt = t - t0
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # заголовок
    place(im, pill([("KIMLAR UCHUN?", t0 + 0.15, BLACK, YELLOW)], t, 54), W / 2, 330, t, t0 + 0.15,
          t_out=10.0, anchor="c")
    # карточка 1: ijtimoiy reestr
    c1, d1 = card(880, 270, "1-SHART", 64)
    c1.alpha_composite(tile(150, "doc"), (36, 64 + 40))
    fb = font("Black", 64)
    ftext(c1, (214, 64 + 104), "Ijtimoiy reestr", fb, BLACK, t, 5.30)
    marker(d1, font("Bold", 40), "roʻyxatida", 214, 64 + 128, 64 + 182, t, 6.08)
    ftext(c1, (214, 64 + 170), "roʻyxatida", font("Bold", 40), BLACK, t, 6.08)
    ftext(c1, (214 + text_w(font("Bold", 40), "roʻyxatida") + 30, 64 + 170), "boʻlsangiz", font("Bold", 40),
          GREY, t, 6.60)
    place(im, c1, 100, 450, t, 5.12, t_out=10.0)
    # «YOKI»
    if t >= 7.12:
        s = ease_back((t - 7.12) / 0.3)
        if t > 10.0:
            s *= 1 - ease_out((t - 10.0) / 0.3)
        r = 74 * s
        if r > 1:
            d.ellipse([W / 2 - r, 850 - r, W / 2 + r, 850 + r], fill=YELLOW)
            if s > 0.5:
                d.text((W / 2, 852), "YOKI", font=font("Black", int(40 * s)), fill=BLACK, anchor="mm")
    # карточка 2: 18+ ishsiz fuqaro
    c2, d2 = card(880, 330, "2-SHART", 64)
    if t >= 7.62:
        n = int(round(18 * ease_out((t - 7.62) / 0.5)))
        rrect(d2, [36, 64 + 40, 286, 64 + 250], 24, YELLOW)
        d2.text((161, 64 + 145), f"{n}+", font=font("Black", 110), fill=BLACK, anchor="mm")
    ftext(c2, (320, 64 + 96), "yoshdan katta", font("Bold", 44), GREY, t, 7.98)
    ftext(c2, (320, 64 + 176), "ishsiz", font("Black", 76), BLACK, t, 8.88)
    ftext(c2, (320, 64 + 240), "fuqaro", font("Black", 56), BLACK, t, 9.20)
    if t >= 9.0:
        s = int(110 * ease_back((t - 9.0) / 0.3))
        if s > 4:
            c2.alpha_composite(tile(110, "person").resize((s, s)), (int(880 - 150 + 55 - s / 2), int(64 + 90 + 55 - s / 2)))
    place(im, c2, 100, 950, t, 7.62, t_out=10.0)
    # финал вставки: «Bu imkoniyat AYNAN SIZ UCHUN»
    if t >= 10.10:
        p = (t - 10.10)
        cx, cy = W / 2, 860
        # вращающиеся лучи
        rot = p * 0.6
        rays = ease_out(p / 0.4)
        for i in range(16):
            a = rot + i * math.tau / 16
            r0, r1 = 260, 260 + 420 * rays
            pts = [(cx + r0 * math.cos(a - .06), cy + r0 * math.sin(a - .06)),
                   (cx + r1 * math.cos(a - .1), cy + r1 * math.sin(a - .1)),
                   (cx + r1 * math.cos(a + .1), cy + r1 * math.sin(a + .1)),
                   (cx + r0 * math.cos(a + .06), cy + r0 * math.sin(a + .06))]
            d.polygon(pts, fill=(60, 52, 6))
        ft = font("Bold", 64)
        place(im, txt_sprite("Bu imkoniyat", ft, WHITE), cx, cy - 190, t, 10.26, anchor="c")
        blk = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
        bd = ImageDraw.Draw(blk)
        rrect(bd, [16, 18, 899, 299], 34, WHITE)
        rrect(bd, [0, 0, 883, 281], 34, YELLOW)
        bd.text((442, 92), "AYNAN", font=font("Black", 96), fill=BLACK, anchor="mm")
        bd.text((442, 200), "SIZ UCHUN", font=font("Black", 96), fill=BLACK, anchor="mm")
        place(im, blk, cx, cy + 20, t, 10.98, anchor="c", from_scale=0.6)
        chk = tile(130, "check")
        place(im, chk, cx + 400, cy - 150, t, 11.74, anchor="c", from_scale=0.3)
    return im


def gap_bg(t):
    """Фон вставки на весь кадр: чёрный + бегущая сетка из жёлтых точек."""
    im = Image.new("RGBA", (W, H), BLACK + (255,))
    d = ImageDraw.Draw(im)
    off = ((t - GAP[0]) * 40) % 90
    for gy in range(-90, H + 90, 90):
        for gx in range(0, W + 90, 90):
            x, y = gx - off * .5, gy + off
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(70, 62, 10))
    return im


SAFE = 0.86  # всё содержимое сжато к центру: Instagram обрезает края


def safe(layer):
    sw, sh = int(W * SAFE), int(H * SAFE)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(layer.resize((sw, sh), Image.LANCZOS), ((W - sw) // 2, (H - sh) // 2))
    return out


def gap_full(t):
    bg = gap_bg(t)
    bg.alpha_composite(safe(gap_scene(t)))
    return bg


def txt_sprite(text, f, col):
    w = text_w(f, text) + 20
    im = Image.new("RGBA", (w, int(f.size * 1.4)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, im.height / 2), text, font=f, fill=col, anchor="lm")
    return im


# ------------------------------------------------------------------ сборка кадра
def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g0, g1 = GAP
    # полноэкранная вставка с «шторками»
    if g0 - 0.25 <= t < g1 + 0.3:
        if t < g0 + 0.25:          # вход: жёлтая шторка снизу, за ней чёрная
            p = ease_out((t - (g0 - 0.25)) / 0.5)
            yy = int(H * (1 - p))
            ImageDraw.Draw(c).rectangle([0, yy, W, H], fill=YELLOW)
            if t >= g0:
                q = ease_out((t - g0) / 0.25)
                scene = gap_full(t).crop((0, int(H * (1 - q)), W, H))
                c.alpha_composite(scene, (0, int(H * (1 - q))))
        elif t < g1:
            c.alpha_composite(gap_full(t))
        else:                       # выход: уезжает вверх
            q = ease_out((t - g1) / 0.3)
            off = int(H * q)
            ImageDraw.Draw(c).rectangle([0, 0, W, H - off], fill=YELLOW)
            if q < 0.85:
                sc = gap_full(g1 - 1e-3).crop((0, off + int(80 * (1 - q)), W, H))
                c.alpha_composite(sc, (0, 0))
    base, c = c, Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # бейдж бренда (во вставке — тоже)
    place(c, BADGE, 44, 40, t, 0.0, dy=20)
    # сцена 1 — карточка скидки
    place(c, card_discount(t), 90, 160, t, 0.10, t_out=4.75)
    # сцена 3 — курсы 2×2 + «BEPUL»
    pos = [(40, 160), (550, 160), (40, 320), (550, 320)]
    for (n, ic, t0), sp, (x, y) in zip(COURSES, MINIS, pos):
        place(c, sp, x, y, t, t0, t_out=19.1)
    place(c, pill([("Hammasi ", 17.32, WHITE), ("BEPUL!", 17.88, YELLOW)], t, 50), 40, 474, t, 17.32,
          t_out=19.1, from_scale=0.95, dy=24)
    # сцена 4 — призыв + приём открыт
    place(c, pill([("Imkoniyatni ", 19.28, WHITE), ("qoʻldan boy bermang!", 19.98, YELLOW)], t, 50),
          40, 160, t, 19.28, from_scale=0.95, dy=24)
    place(c, card_admission(t), 40, 280, t, 21.22)
    # субтитры
    sp, st = subtitle(t)
    if sp is not None:
        place(c, sp, W / 2, SUB_CY, t, st, anchor="c", dy=30, from_scale=0.92)
    base.alpha_composite(safe(c))
    return base


def main():
    n = int(round(DURATION * FPS))
    common = ["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo"]
    green = subprocess.Popen(common + ["-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                       "grant_green_uz.mp4"], stdin=subprocess.PIPE)
    alpha = subprocess.Popen(common + ["-pix_fmt", "rgba", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                                       "-pix_fmt", "yuva444p10le", "grant_alpha_uz.mov"], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (W, H), GREEN + (255,))
    for i in range(n):
        im = frame_rgba(i / FPS)
        alpha.stdin.write(im.tobytes())
        green.stdin.write(Image.alpha_composite(bg, im).convert("RGB").tobytes())
    for p in (green, alpha):
        p.stdin.close()
        p.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
