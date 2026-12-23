"""Ролик 6 (девушка рассказывает родителям про академию), русский: субтитры + карточки по теме сверху.
Стиль как render_robokit_uz.py (чёрно-жёлто-белый, всё сжато к центру под Instagram).

Выход: parents_green_ru.mp4 (зелёный фон, вся длина 44.375 с)
"""
import math
import subprocess

from PIL import Image, ImageDraw

import render_grant_uz as g
from render import BLACK, GREEN, GREY, H, W, WHITE, YELLOW, ease_back, ease_out, font, icon_tile, place, rrect, text_w
from render_grant_uz import card, ftext, marker, pill, safe
from render_robokit_uz import itile as rk_itile

FPS = 30
DURATION = 44.375

g.SUBS = [
    (0.00, 1.52, [("Родители,", 0.00), ("сколько", 0.84), ("часов", 1.18)]),
    (1.52, 2.68, [("в", 1.52), ("день", 1.78), ("ваш", 1.92), ("ребёнок", 2.14)]),
    (2.68, 3.72, [("сидит", 2.68), ("в", 2.98), ("телефоне?", 3.08)]),
    (3.72, 5.24, [("Только", 3.72), ("честно.", 4.06)]),
    (5.24, 8.00, [("Игры,", 5.24), ("TikTok,", 5.92), ("бесконечные", 6.52), ("видео.", 7.26)]),
    (8.00, 10.30, [("Время", 8.00), ("уходит,", 8.68), ("а", 9.18), ("пользы", 9.40), ("ноль.", 9.84)]),
    (10.30, 11.78, [("Мы —", 10.30), ("академия", 10.78), ("LOGTECH,", 11.36)]),
    (11.78, 14.12, [("находимся", 11.78), ("напротив", 12.32), ("37-й", 12.90), ("школы.", 13.66)]),
    (14.12, 15.92, [("И", 14.12), ("сейчас", 14.50), ("я", 14.80), ("вам", 15.10), ("расскажу,", 15.26)]),
    (15.92, 17.34, [("как", 15.92), ("можно", 16.26), ("сделать", 16.52), ("так,", 16.88)]),
    (17.34, 18.70, [("чтобы", 17.34), ("у", 17.64), ("вашего", 17.78), ("ребёнка", 18.16)]),
    (18.70, 20.36, [("появился", 18.70), ("интерес", 19.20), ("к", 19.66), ("чему-то", 19.92)]),
    (20.36, 22.54, [("новому", 20.36), ("и", 20.86), ("полезному.", 21.12)]),
    (22.54, 24.16, [("Робототехника,", 22.54), ("детское", 23.28), ("IT,", 23.66)]),
    (24.16, 26.34, [("мобилография", 24.16), ("и", 24.98), ("другие", 25.46), ("курсы,", 25.76)]),
    (26.34, 28.76, [("которые", 26.34), ("помогут", 26.84), ("ребёнку", 27.76), ("найти", 28.24), ("своё.", 28.40)]),
    (28.76, 31.02, [("Всего", 28.76), ("за", 29.66), ("два", 29.76), ("месяца", 29.94), ("ребёнку", 30.52)]),
    (31.02, 33.32, [("станет", 31.02), ("интереснее", 31.38), ("свой", 32.14), ("проект,", 32.62)]),
    (33.32, 35.58, [("а", 33.32), ("не", 33.66), ("просто", 33.76), ("игры", 34.02), ("в", 34.44),
                    ("телефоне.", 34.64)]),
    (35.58, 36.90, [("Мы", 35.58), ("учим", 35.92), ("детей", 36.26), ("не", 36.44), ("просто", 36.68)]),
    (36.90, 39.52, [("пользоваться", 36.90), ("технологиями,", 37.50), ("а", 38.30), ("создавать", 38.50),
                    ("их.", 39.00)]),
    (39.52, 41.62, [("Успейте", 39.52), ("записать", 40.20), ("своего", 40.76), ("ребёнка", 40.94)]),
    (41.62, 44.38, [("на", 41.62), ("любой", 41.74), ("курс", 42.18), ("и", 42.60), ("получить", 42.76),
                    ("скидку!", 43.12)]),
]
g.KEY = {"Родители,", "телефоне?", "честно.", "TikTok,", "ноль.", "LOGTECH,", "37-й", "школы.", "интерес",
         "новому", "полезному.", "Робототехника,", "IT,", "мобилография", "своё.", "два", "месяца", "проект,",
         "создавать", "скидку!"}


# ------------------------------------------------------------------ иконки
def itile(size, kind, t=0.0, glow=0.0):
    if kind not in ("clock", "pin", "camera", "percent", "rocket"):
        if kind in ("code", "robot", "phone", "cap"):
            return icon_tile(size, kind)
        return rk_itile(size, kind, glow)
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    lw = max(3, s // 16)
    if kind == "clock":
        c = s / 2
        d.ellipse([s * .2, s * .2, s * .8, s * .8], outline=YELLOW, width=lw + 1)
        a = t * 4.0
        d.line([(c, c), (c + s * .2 * math.sin(a), c - s * .2 * math.cos(a))], fill=WHITE, width=lw)
        d.line([(c, c), (c + s * .13 * math.sin(a / 12), c - s * .13 * math.cos(a / 12))], fill=YELLOW, width=lw + 1)
        d.ellipse([c - lw, c - lw, c + lw, c + lw], fill=YELLOW)
    elif kind == "pin":
        d.ellipse([s * .3, s * .16, s * .7, s * .56], fill=YELLOW)
        d.polygon([(s * .33, s * .44), (s * .67, s * .44), (s * .5, s * .82)], fill=YELLOW)
        d.ellipse([s * .42, s * .28, s * .58, s * .44], fill=BLACK)
    elif kind == "camera":
        rrect(d, [s * .16, s * .32, s * .84, s * .74], s * .07, YELLOW)
        d.rectangle([s * .36, s * .24, s * .56, s * .34], fill=YELLOW)
        d.ellipse([s * .36, s * .38, s * .64, s * .66], fill=BLACK)
        d.ellipse([s * .43, s * .45, s * .57, s * .59], fill=WHITE)
        d.ellipse([s * .7, s * .37, s * .77, s * .44], fill=BLACK)
    elif kind == "percent":
        d.text((s * .5, s * .52), "%", font=font("Black", int(s * .6)), fill=YELLOW, anchor="mm")
    elif kind == "rocket":
        d.polygon([(s * .5, s * .14), (s * .64, s * .36), (s * .64, s * .66), (s * .36, s * .66), (s * .36, s * .36)],
                  fill=YELLOW)
        d.polygon([(s * .36, s * .5), (s * .24, s * .7), (s * .36, s * .66)], fill=WHITE)
        d.polygon([(s * .64, s * .5), (s * .76, s * .7), (s * .64, s * .66)], fill=WHITE)
        d.ellipse([s * .44, s * .34, s * .56, s * .46], fill=BLACK)
        fl = 0.1 + 0.04 * math.sin(t * 30)
        d.polygon([(s * .42, s * .68), (s * .58, s * .68), (s * .5, s * (.7 + fl))], fill=WHITE)
    return im


def pop_icon(im, kind, size, x, y, t, t0, glow=0.0):
    if t < t0:
        return
    s = int(size * (0.6 + 0.4 * ease_back((t - t0) / 0.3)))
    if s > 4:
        ic = itile(size, kind, t, glow).resize((s, s))
        im.alpha_composite(ic, (int(x + size / 2 - s / 2), int(y + size / 2 - s / 2)))


def badge_sprite():
    h = 96
    f1, f2 = font("Bold", 42), font("SemiBold", 15)
    t1, t2 = "LOGTECH ACADEMY", "РОБОТОТЕХНИКА  ·  IT-КУРСЫ"
    w = 104 + max(text_w(f1, t1), text_w(f2, t2) + 6) + 34
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 20, BLACK)
    im.alpha_composite(icon_tile(64, "cap"), (22, 16))
    d.text((104, 14), t1, font=f1, fill=WHITE)
    d.text((106, 64), t2, font=f2, fill=YELLOW)
    return im


BADGE = badge_sprite()

# ------------------------------------------------------------------ карточки сцен
CW, HH = 900, 56
FB = font("Black", 64)


def big_marked(im, d, plain, marked, x, base, t, t_plain, t_mark, f=FB):
    """«plain» чёрным + «marked» на жёлтом маркере в одну строку."""
    ftext(im, (x, base), plain, f, BLACK, t, t_plain)
    x2 = x + (text_w(f, plain) + 22 if plain else 0)
    marker(d, f, marked, x2, base - 58 * f.size / 64, base + 18 * f.size / 64, t, t_mark)
    ftext(im, (x2, base), marked, f, BLACK, t, t_mark)


def scene_hook(t):
    im, d = card(CW, 240, "ВОПРОС", HH, 28)
    pop_icon(im, "phone", 128, 30, HH + 22, t, 0.2)
    ftext(im, (186, HH + 70), "Сколько часов в день", font("SemiBold", 40), GREY, t, 0.84)
    big_marked(im, d, "ребёнок", "в телефоне?", 186, HH + 150, t, 2.14, 2.98)
    return im


def chip(text, t, t0):
    f = font("Black", 36)
    w = text_w(f, text) + 44
    im = Image.new("RGBA", (w, 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, 59], 18, BLACK)
    d.text((22, 31), text, font=f, fill=YELLOW, anchor="lm")
    return im


def scene_waste(t):
    im, d = card(CW, 240, "КУДА УХОДИТ ВРЕМЯ", HH, 28)
    pop_icon(im, "clock", 128, 30, HH + 22, t, 5.24)
    x = 186
    for txt, t0 in (("Игры", 5.24), ("TikTok", 5.92), ("Видео", 6.52)):
        c = chip(txt, t, t0)
        if t >= t0:
            p = ease_back((t - t0) / 0.3)
            s = max(0.05, 0.5 + 0.5 * p)
            cc = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))))
            im.alpha_composite(cc, (int(x + c.width / 2 - cc.width / 2), int(HH + 34 + 30 - cc.height / 2)))
        x += c.width + 16
    big_marked(im, d, "Пользы —", "НОЛЬ", 186, HH + 170, t, 9.40, 9.84)
    return im


def scene_place(t):
    im, d = card(CW, 240, "ГДЕ МЫ", HH, 28)
    pop_icon(im, "pin", 128, 30, HH + 22, t, 10.30)
    ftext(im, (186, HH + 96), "LOGTECH ACADEMY", font("Black", 62), BLACK, t, 10.78)
    fs = font("SemiBold", 40)
    ftext(im, (190, HH + 162), "напротив", fs, GREY, t, 12.32)
    fm = font("Black", 46)
    x2 = 190 + text_w(fs, "напротив") + 24
    marker(d, fm, "37-й школы", x2, HH + 118, HH + 174, t, 12.90)
    ftext(im, (x2, HH + 162), "37-й школы", fm, BLACK, t, 12.90)
    return im


def scene_interest(t):
    im, d = card(CW, 240, "ИНТЕРЕС", HH, 28)
    glow = ease_out((t - 19.2) / 0.4) if t >= 19.2 else 0.0
    if glow > 0:
        glow *= 0.85 + 0.15 * math.sin((t - 19.2) * 8)
    pop_icon(im, "bulb", 128, 30, HH + 22, t, 14.50, glow)
    ftext(im, (186, HH + 70), "Как пробудить у ребёнка", font("SemiBold", 40), GREY, t, 15.92)
    big_marked(im, d, "", "интерес", 186, HH + 150, t, 19.20, 19.20)
    x2 = 186 + text_w(FB, "интерес") + 22
    ftext(im, (x2, HH + 150), "к новому", FB, BLACK, t, 20.36)
    return im


COURSES = [("robot", "Робототехника", 22.54), ("code", "Детское IT", 23.28), ("camera", "Мобилография", 24.16),
           ("plus", "Другие курсы", 25.46)]


def course_tile(icon, label, t):
    w, h = 440, 120
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 24, WHITE)
    if icon == "plus":
        rrect(d, [20, 20, 99, 99], 16, YELLOW)
        d.text((60, 60), "+", font=font("Black", 64), fill=BLACK, anchor="mm")
    else:
        im.alpha_composite(itile(80, icon, t), (20, 20))
    d.text((120, 60), label, font=font("Black", 40), fill=BLACK, anchor="lm")
    return im


def scene_result(t):
    im, d = card(CW, 262, "РЕЗУЛЬТАТ", HH, 28)
    pop_icon(im, "rocket", 128, 30, HH + 22, t, 28.76)
    big_marked(im, d, "За", "2 месяца", 186, HH + 96, t, 29.66, 29.76, font("Black", 60))
    fm = font("Black", 50)
    marker(d, fm, "свой проект", 190, HH + 130, HH + 192, t, 32.14)
    ftext(im, (190, HH + 178), "свой проект", fm, BLACK, t, 32.14)
    fs = font("SemiBold", 40)
    x2 = 190 + text_w(fm, "свой проект") + 34
    ftext(im, (x2, HH + 176), "а не игры", fs, GREY, t, 33.66)
    if t >= 34.44:
        p = ease_out((t - 34.44) / 0.3)
        d.line([(x2 - 4, HH + 162), (x2 - 4 + (text_w(fs, "а не игры") + 8) * p, HH + 162)], fill=BLACK, width=5)
    return im


def scene_create(t):
    im, d = card(CW, 240, "МЫ УЧИМ", HH, 28)
    pop_icon(im, "gear", 128, 30, HH + 22, t, 35.58)
    fs = font("SemiBold", 40)
    ftext(im, (186, HH + 70), "не просто пользоваться", fs, GREY, t, 36.44)
    if t >= 37.5:
        p = ease_out((t - 37.5) / 0.35)
        d.line([(182, HH + 56), (182 + (text_w(fs, "не просто пользоваться") + 8) * p, HH + 56)], fill=BLACK, width=5)
    big_marked(im, d, "а", "СОЗДАВАТЬ", 186, HH + 154, t, 38.30, 38.50)
    return im


def scene_sale(t):
    im, d = card(CW, 240, "ЗАПИСЬ ОТКРЫТА", HH, 28)
    pop_icon(im, "percent", 128, 30, HH + 22, t, 39.52)
    ftext(im, (186, HH + 70), "Запишите на любой курс", font("SemiBold", 40), GREY, t, 40.20)
    big_marked(im, d, "и получите", "СКИДКУ", 186, HH + 154, t, 42.60, 43.12)
    return im


def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    place(c, BADGE, 44, 40, t, 0.0, dy=20)
    X, Y = 90, 160
    place(c, scene_hook(t), X, Y, t, 0.20, t_out=5.05)
    place(c, pill([("Только ", 3.72, WHITE), ("честно", 4.06, YELLOW)], t, 50), X, Y + 262, t,
          3.72, t_out=5.05, from_scale=0.95, dy=24)
    place(c, scene_waste(t), X, Y, t, 5.24, t_out=10.12)
    place(c, scene_place(t), X, Y, t, 10.30, t_out=14.30)
    place(c, scene_interest(t), X, Y, t, 14.50, t_out=22.35)
    place(c, pill([("Наши ", 22.54, WHITE), ("КУРСЫ", 22.70, YELLOW)], t, 44), X, Y, t, 22.54, t_out=28.66,
          from_scale=0.95, dy=24)
    for i, (ic, lb, t0) in enumerate(COURSES):
        place(c, course_tile(ic, lb, t), X + (i % 2) * 460, Y + 100 + (i // 2) * 136, t, t0, t_out=28.66)
    place(c, pill([("Помогут найти ", 26.84, WHITE), ("СВОЁ", 28.24, YELLOW)], t, 50), X, Y + 386, t,
          26.84, t_out=28.66, from_scale=0.95, dy=24)
    place(c, scene_result(t), X, Y, t, 28.76, t_out=35.40)
    place(c, scene_create(t), X, Y, t, 35.58, t_out=39.35)
    place(c, scene_sale(t), X, Y, t, 39.52)
    place(c, pill([("Успейте ", 39.52, WHITE), ("записаться!", 40.20, YELLOW)], t, 50), X, Y + 262, t, 39.52,
          from_scale=0.95, dy=24)
    sp, st = g.subtitle(t)
    if sp is not None:
        place(c, sp, W / 2, g.SUB_CY, t, st, anchor="c", dy=30, from_scale=0.92)
    return safe(c)


def main():
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", "parents_green_ru.mp4"], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (W, H), GREEN + (255,))
    for i in range(n):
        ff.stdin.write(Image.alpha_composite(bg, frame_rgba(i / FPS)).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
