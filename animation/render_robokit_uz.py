"""Ролик 5 (наборы робототехники), узбекский: субтитры + карточки по теме сверху.
Стиль как render_grant_uz.py (чёрно-жёлто-белый, всё сжато к центру под Instagram).

Выход: robokit_green_uz.mp4 (зелёный фон, вся длина 69 с)
Текст субтитров — в SUBS ниже (распознан автоматически, диалект — проверить).
"""
import math
import subprocess

from PIL import Image, ImageDraw

import render_grant_uz as g
from render import BLACK, GREEN, GREY, H, W, WHITE, YELLOW, ease_back, ease_out, font, place, rrect, text_w
from render_grant_uz import card, ftext, marker, pill, safe, tile

FPS = 60
DURATION = 69.0

g.SUBS = [
    (0.00, 1.62, [("Maktabda", 0.00), ("oldin", 0.64), ("ham,", 1.44)]),
    (1.62, 3.18, [("35", 1.62), ("yil", 1.86), ("maktabda,", 2.20), ("yaʼni,", 2.64)]),
    (3.18, 4.68, [("ajoyib", 3.18), ("ish", 3.96), ("boshlagan-da.", 4.20)]),
    (4.68, 5.96, [("Robototexnika,", 4.68), ("bu", 5.48), ("ichida,", 5.62)]),
    (5.96, 7.98, [("men", 5.96), ("oʻzimdan,", 6.40), ("deylik,", 6.94), ("odamlar", 7.22), ("soʻragan:", 7.52)]),
    (7.98, 10.52, [("fizikani", 8.12), ("oʻqitasan,", 8.54), ("amaliyotini", 9.16)]),
    (10.52, 13.10, [("qanday?", 10.52), ("Masalan,", 11.12), ("oʻqitsak", 11.46), ("boʻlmaydimi", 12.22)]),
    (13.10, 15.10, [("degan", 13.10), ("odamlarga,", 13.58), ("savollarga", 14.22), ("javob:", 14.76)]),
    (15.10, 17.66, [("robototexnika", 15.10), ("bu", 16.06), ("ichida", 17.36)]),
    (17.66, 19.10, [("koʻp", 17.66), ("asboblarni", 17.92), ("yigʻib", 18.42), ("qoʻyibdi.", 18.68)]),
    (19.10, 21.06, [("Endi", 19.10), ("masalan,", 19.38), ("buni", 19.80), ("qaraydigan", 19.98), ("boʻlsak,", 20.72)]),
    (21.06, 22.32, [("men", 21.06), ("hammasini", 21.16), ("tushuntiraman,", 21.68)]),
    (22.32, 24.66, [("agar", 22.32), ("buni", 23.42), ("oʻrganadigan", 23.66), ("boʻlsak,", 24.34)]),
    (24.66, 27.14, [("uyda", 24.66), ("lampa,", 24.96), ("elektrni", 25.20), ("oʻzi", 26.00), ("qila", 26.14),
                    ("oladi.", 26.50)]),
    (27.14, 29.28, [("Doʻstlar,", 27.14), ("men", 27.86), ("endi", 28.08), ("fizikadan", 28.46)]),
    (29.28, 30.96, [("oʻzim", 29.28), ("qizil", 29.64), ("diplomli", 29.94), ("turgan", 30.40), ("men,", 30.66)]),
    (30.96, 33.52, [("juda", 30.96), ("maqtanmayman,", 31.68), ("lekin", 32.16), ("birinchi", 32.50),
                    ("boʻlganman,", 32.80)]),
    (33.52, 36.96, [("oʻzim", 33.52), ("ham", 34.04), ("fizikman,", 34.30), ("dunyoqarashim", 34.92), ("ham", 35.62),
                    ("bor.", 36.24)]),
    (36.96, 40.12, [("Bir", 36.96), ("xil", 37.30), ("brenddagi", 37.78), ("priborlarni", 38.62), ("tanladik.", 39.04)]),
    (40.12, 43.02, [("Mana", 40.12), ("bu", 40.38), ("yerdagi", 40.56), ("jihozlar,", 41.04), ("elementlar", 42.22)]),
    (43.02, 46.02, [("inson", 43.02), ("salomatligiga,", 43.68), ("ishlasa", 44.62), ("yoki", 45.18), ("ushlasa,", 45.42)]),
    (46.02, 47.86, [("namoyish", 46.02), ("qiladigan", 46.72), ("boʻlsak", 47.16), ("ham,", 47.54)]),
    (47.86, 49.98, [("salomatlikka", 47.86), ("umuman", 48.50), ("salbiy", 48.88), ("taʼsir", 49.14), ("qilmaydi.", 49.48)]),
    (49.98, 53.24, [("Yaʼni,", 49.98), ("hammasi", 50.20), ("3–4", 50.94), ("volt", 51.86), ("kuchlanishda.", 52.12)]),
    (53.24, 55.48, [("Undan", 53.24), ("ziyod", 53.46), ("birorta", 53.76), ("pribor", 54.32), ("yoʻq.", 54.82)]),
    (55.48, 58.04, [("Shuning", 55.48), ("uchun", 55.66), ("qoʻrqmasdan", 55.96), ("ishlatishingiz", 56.84),
                    ("mumkin.", 57.50)]),
    (58.04, 60.46, [("Oʻgʻil", 58.04), ("bola", 58.66), ("boʻladimi,", 58.94), ("qiz", 59.44), ("bola", 59.58),
                    ("boʻladimi,", 59.90)]),
    (60.46, 63.66, [("masalan,", 60.46), ("birortasi", 61.06), ("xohlasa,", 61.48), ("hatto", 62.16), ("qizlar", 63.02),
                    ("ham", 63.22)]),
    (63.66, 65.64, [("bemalol", 63.66), ("shugʻullansa", 64.28), ("boʻladi", 65.24)]),
    (65.64, DURATION, [("va", 65.64), ("farzandingiz", 66.16), ("kasbni", 67.02), ("qoʻlga", 67.34), ("oladi.", 67.54)]),
]
g.KEY = {"35", "yil", "Robototexnika,", "robototexnika", "fizikani", "amaliyotini", "qanday?", "asboblarni",
         "uyda", "elektrni", "fizikadan", "qizil", "diplomli", "fizikman,", "jihozlar,", "elementlar",
         "salomatligiga,", "salbiy", "3–4", "volt", "qoʻrqmasdan", "Oʻgʻil", "qiz", "qizlar", "bemalol",
         "farzandingiz", "kasbni"}


# ------------------------------------------------------------------ новые иконки
def itile(size, kind, glow=0.0):
    if kind not in ("question", "gear", "battery", "bulb", "shield", "diploma", "boy", "girl", "wires"):
        return tile(size, kind)
    s = size
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    lw = max(3, s // 16)
    if kind == "question":
        d.text((s * .5, s * .52), "?", font=font("Black", int(s * .62)), fill=YELLOW, anchor="mm")
    elif kind == "gear":
        cx = cy = s / 2
        for i in range(8):
            a = i * math.tau / 8
            d.rectangle([cx + s * .3 * math.cos(a) - s * .06, cy + s * .3 * math.sin(a) - s * .06,
                         cx + s * .3 * math.cos(a) + s * .06, cy + s * .3 * math.sin(a) + s * .06], fill=YELLOW)
        d.ellipse([cx - s * .27, cy - s * .27, cx + s * .27, cy + s * .27], fill=YELLOW)
        d.ellipse([cx - s * .1, cy - s * .1, cx + s * .1, cy + s * .1], fill=BLACK)
    elif kind == "battery":
        rrect(d, [s * .2, s * .3, s * .76, s * .7], s * .05, YELLOW)
        d.rectangle([s * .76, s * .42, s * .84, s * .58], fill=YELLOW)
        d.text((s * .48, s * .5), "+", font=font("Black", int(s * .3)), fill=BLACK, anchor="mm")
    elif kind == "bulb":
        if glow > 0:
            r = s * (.3 + .1 * glow)
            d.ellipse([s * .5 - r, s * .42 - r, s * .5 + r, s * .42 + r], fill=(int(90 * glow), int(80 * glow), 0))
        col = YELLOW if glow > 0.3 else WHITE
        d.ellipse([s * .3, s * .2, s * .7, s * .6], fill=col)
        d.rectangle([s * .4, s * .56, s * .6, s * .72], fill=col)
        d.rectangle([s * .4, s * .74, s * .6, s * .8], fill=col)
    elif kind == "shield":
        d.polygon([(s * .5, s * .16), (s * .8, s * .28), (s * .76, s * .58), (s * .5, s * .84), (s * .24, s * .58),
                   (s * .2, s * .28)], fill=YELLOW)
        d.line([(s * .37, s * .5), (s * .47, s * .6), (s * .65, s * .4)], fill=BLACK, width=lw + 2)
    elif kind == "diploma":
        rrect(d, [s * .16, s * .24, s * .84, s * .66], s * .04, YELLOW)
        for i in range(3):
            d.rectangle([s * .26, s * (.33 + i * .09), s * .62, s * (.33 + i * .09) + lw], fill=BLACK)
        d.ellipse([s * .58, s * .52, s * .78, s * .72], fill=WHITE)
        d.polygon([(s * .6, s * .68), (s * .64, s * .86), (s * .68, s * .76), (s * .72, s * .86), (s * .76, s * .68)],
                  fill=WHITE)
    elif kind in ("boy", "girl"):
        d.ellipse([s * .37, s * .18, s * .63, s * .44], fill=YELLOW)
        if kind == "girl":
            d.ellipse([s * .3, s * .2, s * .42, s * .34], fill=YELLOW)
            d.ellipse([s * .58, s * .2, s * .7, s * .34], fill=YELLOW)
            d.polygon([(s * .5, s * .48), (s * .78, s * .84), (s * .22, s * .84)], fill=YELLOW)
        else:
            rrect(d, [s * .28, s * .5, s * .72, s * .84], s * .1, YELLOW)
    elif kind == "wires":
        for k, yv in enumerate((.32, .5, .68)):
            pts = [(s * .18 + i * s * .064, s * yv + s * .06 * math.sin(i * 1.3 + k)) for i in range(11)]
            d.line(pts, fill=YELLOW if k != 1 else WHITE, width=lw)
    return im


def pop_icon(im, kind, size, x, y, t, t0, glow=0.0):
    if t < t0:
        return
    s = int(size * (0.6 + 0.4 * ease_back((t - t0) / 0.3)))
    if s > 4:
        ic = itile(size, kind, glow).resize((s, s))
        im.alpha_composite(ic, (int(x + size / 2 - s / 2), int(y + size / 2 - s / 2)))


# ------------------------------------------------------------------ карточки сцен
CW, HH = 900, 56


def scene_experience(t):
    im, d = card(CW, 240, "TAJRIBA", HH, 28)
    pop_icon(im, "cap", 128, 30, HH + 22, t, 0.3)
    fb = font("Black", 96)
    if t >= 1.62:
        n = int(round(35 * ease_out((t - 1.62) / 0.6)))
        marker(d, fb, "35 yil", 186, HH + 26, HH + 128, t, 1.86)
        ftext(im, (186, HH + 110), f"{n} yil", fb, BLACK, t, 1.62, rise=0)
    ftext(im, (190, HH + 180), "maktabda", font("Bold", 38), GREY, t, 2.20)
    return im


def scene_direction(t):
    im, d = card(CW, 240, "YOʻNALISH", HH, 28)
    pop_icon(im, "robot", 128, 30, HH + 22, t, 4.68)
    ftext(im, (186, HH + 96), "Robototexnika", font("Black", 74), BLACK, t, 4.75)
    ftext(im, (190, HH + 148), "fizika + amaliyot", font("Bold", 38), GREY, t, 5.60)
    return im


def scene_question(t):
    im, d = card(CW, 240, "SAVOL", HH, 28)
    pop_icon(im, "question", 128, 30, HH + 22, t, 8.0)
    ftext(im, (186, HH + 70), "Fizikani oʻqitasiz,", font("SemiBold", 40), GREY, t, 8.12)
    fb = font("Black", 64)
    ftext(im, (186, HH + 150), "amaliyoti", fb, BLACK, t, 9.16)
    x2 = 186 + text_w(fb, "amaliyoti") + 24
    marker(d, fb, "qanday?", x2, HH + 92, HH + 168, t, 10.52)
    ftext(im, (x2, HH + 150), "qanday?", fb, BLACK, t, 10.52)
    return im


KIT = [("gear", "Motor", 17.66), ("battery", "Batareya", 17.92), ("bulb", "Lampa", 18.20), ("wires", "Simlar", 18.42)]


def kit_tile(icon, label, t, t0):
    w, h = 205, 130
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 22, WHITE)
    im.alpha_composite(itile(70, icon, 1.0 if icon == "bulb" else 0), (int(w / 2 - 35), 10))
    d.text((w / 2, 116), label, font=font("Black", 30), fill=BLACK, anchor="ms")
    return im


def scene_home(t):
    im, d = card(CW, 240, "UYDA HAM", HH, 28)
    glow = ease_out((t - 25.2) / 0.4) if t >= 25.2 else 0.0
    if glow > 0:
        glow *= 0.85 + 0.15 * math.sin((t - 25.2) * 8)
    pop_icon(im, "bulb", 128, 30, HH + 22, t, 19.1, glow)
    ftext(im, (186, HH + 70), "Buni oʻrgansa, uyda lampa, elektrni", font("SemiBold", 36), GREY, t, 22.32)
    fb = font("Black", 64)
    ftext(im, (186, HH + 150), "oʻzi", fb, BLACK, t, 26.00)
    x2 = 186 + text_w(fb, "oʻzi") + 24
    marker(d, fb, "qila oladi", x2, HH + 92, HH + 168, t, 26.14)
    ftext(im, (x2, HH + 150), "qila oladi", fb, BLACK, t, 26.14)
    return im


def scene_teacher(t):
    im, d = card(CW, 240, "USTOZ", HH, 28)
    pop_icon(im, "diploma", 128, 30, HH + 22, t, 27.14)
    ftext(im, (186, HH + 96), "Fizika", font("Black", 74), BLACK, t, 28.46)
    fs = font("Black", 42)
    marker(d, fs, "qizil diplom", 190, HH + 114, HH + 166, t, 29.64)
    ftext(im, (190, HH + 154), "qizil diplom", fs, BLACK, t, 29.64)
    ftext(im, (190 + text_w(fs, "qizil diplom") + 34, HH + 154), "35 yil tajriba", font("Bold", 36), GREY, t, 34.30)
    return im


def scene_safe(t):
    im, d = card(CW, 240, "XAVFSIZ", HH, 28)
    pop_icon(im, "shield", 128, 30, HH + 22, t, 40.12)
    ftext(im, (186, HH + 70), "Inson salomatligiga", font("SemiBold", 40), GREY, t, 43.02)
    fb = font("Black", 64)
    marker(d, fb, "zararsiz", 186, HH + 92, HH + 168, t, 48.88)
    ftext(im, (186, HH + 150), "zararsiz", fb, BLACK, t, 48.88)
    if t >= 50.94:
        p = ease_back((t - 50.94) / 0.35)
        bx, by, bw, bh = CW - 300, HH + 24, 270, 150
        layer = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        rrect(ld, [0, 0, bw - 1, bh - 1], 22, YELLOW)
        n = min(4, 1 + int(3 * ease_out((t - 50.94) / 0.6)))
        ld.text((bw / 2, 66), f"3–{n} V" if n > 3 else f"{n} V", font=font("Black", 72), fill=BLACK, anchor="mm")
        ld.text((bw / 2, 124), "kuchlanish", font=font("Bold", 28), fill=BLACK, anchor="mm")
        s = max(0.05, p)
        layer = layer.resize((max(1, int(bw * s)), max(1, int(bh * s))))
        im.alpha_composite(layer, (int(bx + bw / 2 - layer.width / 2), int(by + bh / 2 - layer.height / 2)))
    return im


def kid_card(icon, label):
    w, h = 440, 150
    im, d = card(w, h, "KIMLAR UCHUN", 44, 22)
    im.alpha_composite(itile(80, icon), (22, 56))
    d.text((122, 112), label, font=font("Black", 40), fill=BLACK, anchor="ls")
    return im


KID_B, KID_G = kid_card("boy", "Oʻgʻil bolalar"), kid_card("girl", "Qiz bolalar")


def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    place(c, g.BADGE, 44, 40, t, 0.0, dy=20)
    X, Y = 90, 160
    place(c, scene_experience(t), X, Y, t, 0.20, t_out=4.50)
    place(c, scene_direction(t), X, Y, t, 4.68, t_out=7.85)
    place(c, scene_question(t), X, Y, t, 8.00, t_out=14.90)
    place(c, pill([("Javob — ", 15.10, WHITE), ("ROBOTOTEXNIKA", 15.30, YELLOW)], t, 54), X, Y, t, 15.10,
          t_out=18.95, from_scale=0.95, dy=24)
    for i, (ic, lb, t0) in enumerate(KIT):
        place(c, kit_tile(ic, lb, t, t0), X + i * 232, Y + 104, t, t0, t_out=18.95)
    place(c, scene_home(t), X, Y, t, 19.10, t_out=26.95)
    place(c, scene_teacher(t), X, Y, t, 27.14, t_out=39.90)
    place(c, scene_safe(t), X, Y, t, 40.12, t_out=55.30)
    place(c, pill([("Qoʻrqmasdan ", 55.48, WHITE), ("ishlating!", 55.96, YELLOW)], t, 60), X, Y + 40, t, 55.48,
          t_out=57.90, from_scale=0.95, dy=24)
    place(c, KID_B, X - 20, Y, t, 58.04, t_out=65.80)
    place(c, KID_G, X + 480, Y, t, 59.44, t_out=65.80)
    place(c, pill([("Farzandingiz ", 66.16, WHITE), ("kelajagi uchun!", 66.60, YELLOW)], t, 56), X, Y + 30, t,
          66.16, from_scale=0.95, dy=24)
    sp, st = g.subtitle(t)
    if sp is not None:
        place(c, sp, W / 2, g.SUB_CY, t, st, anchor="c", dy=30, from_scale=0.92)
    return safe(c)


def main():
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", "robokit_green_uz.mp4"], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (W, H), GREEN + (255,))
    for i in range(n):
        ff.stdin.write(Image.alpha_composite(bg, frame_rgba(i / FPS)).convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
