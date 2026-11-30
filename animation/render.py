"""Инфографика-карточки (UI-стиль) над головой спикера, чёрно-жёлто-белая гамма.

Выход:
  subtitles_green.mp4  — на зелёном фоне #00FF00 (хромакей)
  subtitles_alpha.mov  — ProRes 4444 с прозрачностью (лучше для монтажа: без зелёной каймы)
Запуск: python3 render.py
Тексты и тайминги — в функции build_timeline().
"""
import math
import subprocess

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 60
DURATION = 8.384
GREEN = (0, 255, 0)
BLACK = (14, 14, 14)
YELLOW = (255, 210, 0)
WHITE = (255, 255, 255)
GREY = (110, 110, 110)
FD = "/usr/share/fonts/opentype/inter/"


def font(weight, size):
    return ImageFont.truetype(FD + f"InterDisplay-{weight}.otf", size)


# ---------------------------------------------------------------- easing
def clamp(x):
    return min(max(x, 0.0), 1.0)


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_back(x, k=1.6):
    x = clamp(x) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


# ---------------------------------------------------------------- drawing helpers
def rrect(d, box, r, fill):
    d.rounded_rectangle(box, radius=r, fill=fill)


def dots(d, x, cy, r=7):
    for i, c in enumerate((YELLOW, WHITE, WHITE)):
        cx = x + i * (r * 2 + 9)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    return x + 3 * (r * 2 + 9) + 8


def icon_tile(size, kind):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, size - 1, size - 1], size // 5, BLACK)
    s = size
    if kind == "phone":
        rrect(d, [s * .32, s * .18, s * .68, s * .82], s * .07, YELLOW)
        rrect(d, [s * .37, s * .26, s * .63, s * .68], s * .03, BLACK)
        d.ellipse([s * .47, s * .72, s * .53, s * .78], fill=BLACK)
    elif kind == "robot":
        d.line([s * .5, s * .16, s * .5, s * .28], fill=YELLOW, width=max(3, s // 18))
        d.ellipse([s * .45, s * .11, s * .55, s * .21], fill=YELLOW)
        rrect(d, [s * .2, s * .28, s * .8, s * .78], s * .1, YELLOW)
        d.ellipse([s * .32, s * .42, s * .44, s * .54], fill=BLACK)
        d.ellipse([s * .56, s * .42, s * .68, s * .54], fill=BLACK)
        rrect(d, [s * .36, s * .62, s * .64, s * .68], s * .02, BLACK)
        rrect(d, [s * .12, s * .44, s * .2, s * .62], s * .02, YELLOW)
        rrect(d, [s * .8, s * .44, s * .88, s * .62], s * .02, YELLOW)
    elif kind == "code":
        f = font("Black", int(s * .42))
        t = "</>"
        l, tp, r, b = f.getbbox(t)
        d.text(((s - (r - l)) / 2 - l, (s - (b - tp)) / 2 - tp), t, font=f, fill=YELLOW)
    elif kind == "cap":  # академическая шапочка
        d.polygon([(s * .5, s * .22), (s * .88, s * .4), (s * .5, s * .58), (s * .12, s * .4)], fill=YELLOW)
        d.polygon([(s * .28, s * .5), (s * .72, s * .5), (s * .72, s * .7), (s * .5, s * .78), (s * .28, s * .7)], fill=YELLOW)
        d.line([s * .82, s * .43, s * .82, s * .66], fill=YELLOW, width=max(3, s // 22))
    return im


def text_w(f, t):
    l, _, r, _ = f.getbbox(t)
    return r - l


# ---------------------------------------------------------------- sprites
def badge_sprite():
    """Постоянный бейдж бренда сверху слева (как логотип в референсе)."""
    h = 96
    f1, f2 = font("Bold", 42), font("SemiBold", 15)
    t1, t2 = "LOGIX ACADEMY", "РОБОТОТЕХНИКА  ·  IT-КУРСЫ"
    w = 104 + max(text_w(f1, t1), text_w(f2, t2) + 6) + 34
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 20, BLACK)
    im.alpha_composite(icon_tile(64, "cap").resize((64, 64)), (22, 16))
    # жёлтая обводка плитки
    d.text((104, 14), t1, font=f1, fill=WHITE)
    d.text((106, 64), t2, font=f2, fill=YELLOW)
    return im


def question_card(progress_words, t):
    """Карточка «ВОПРОС» с пословным появлением текста."""
    w, hh, h = 900, 64, 290
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 26, WHITE)
    rrect(d, [0, 0, w - 1, hh + 26], 26, BLACK)
    d.rectangle([0, hh, w - 1, hh + 26], fill=WHITE)
    x = dots(d, 30, hh // 2)
    d.text((x, hh // 2), "ВОПРОС", font=font("Bold", 30), fill=WHITE, anchor="lm")
    im.alpha_composite(icon_tile(150, "phone"), (w - 150 - 34, hh + 38))
    # строки
    f1, f2 = font("SemiBold", 42), font("Black", 66)
    lines = [(f1, hh + 40, [("Вы", 0.10), ("думаете,", 0.32), ("что", 1.00), ("я", 1.12), ("сегодня", 1.20)]),
             (f2, hh + 106, [("в", 1.30), ("телефоне", 1.40), ("играю?", 1.88)])]
    for f, y, ws in lines:
        x = 40
        for word, t0 in ws:
            ww = text_w(f, word)
            if t >= t0:
                p = ease_out((t - t0) / 0.2)
                col = BLACK if f is f1 else BLACK
                if word == "играю?":
                    # жёлтый маркер, протягивается слева направо
                    mw = int((ww + 28) * ease_out((t - t0 - 0.05) / 0.25))
                    if mw > 0:
                        rrect(d, [x - 12, y + 4, x - 12 + mw, y + 84], 14, YELLOW)
                layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
                ImageDraw.Draw(layer).text((x, y + 24 * (1 - p)), word, font=f,
                                           fill=(GREY if f is f1 else col) + (int(255 * p),))
                im.alpha_composite(layer)
            x += ww + (14 if f is f1 else 22)
    return im


def pill_sprite(t):
    """Чёрная плашка «Для вас есть — LOGIX ACADEMY», растёт по мере речи."""
    f = font("Bold", 58)
    parts = [("Для", 2.70, WHITE), (" вас", 3.20, WHITE), (" есть —", 3.60, WHITE),
             (" LOGIX", 4.00, YELLOW), (" ACADEMY", 4.30, YELLOW)]
    shown, target = "", 0
    for txt, t0, _ in parts:
        if t >= t0:
            shown += txt
    if not shown:
        return None
    # ширина плавно догоняет текст
    def width_at(tt):
        s = "".join(p[0] for p in parts if tt >= p[1])
        return text_w(f, s) if s else 0
    prev_t = max([p[1] for p in parts if t >= p[1]])
    prev_w = width_at(prev_t - 1e-3)
    cur_w = width_at(t)
    pw = prev_w + (cur_w - prev_w) * ease_out((t - prev_t) / 0.22)
    pad, h = 34, 104
    w = int(pw + 2 * pad)
    im = Image.new("RGBA", (int(text_w(f, "".join(p[0] for p in parts)) + 2 * pad + 4), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w, h - 1], 24, BLACK)
    x = pad
    for txt, t0, col in parts:
        if t < t0:
            break
        a = int(255 * ease_out((t - t0) / 0.18))
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((x, h / 2 + 2), txt, font=f, fill=col + (a,), anchor="lm")
        im.alpha_composite(layer)
        x += f.getlength(txt)
    return im


def course_card(title, sub, icon):
    w, hh, h = 490, 56, 210
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 22, WHITE)
    rrect(d, [0, 0, w - 1, hh + 22], 22, BLACK)
    d.rectangle([0, hh, w - 1, hh + 22], fill=WHITE)
    x = dots(d, 26, hh // 2, 6)
    d.text((x, hh // 2), "КУРС", font=font("Bold", 26), fill=WHITE, anchor="lm")
    im.alpha_composite(icon_tile(104, icon), (24, hh + 25))
    ft = font("Black", 44)
    while text_w(ft, title) > w - 160 - 20:
        ft = font("Black", ft.size - 2)
    d.text((148, hh + 68), title, font=ft, fill=BLACK, anchor="ls")
    d.text((150, hh + 112), sub, font=font("Bold", 26), fill=GREY, anchor="ls")
    # жёлтая полоска-прогресс снизу
    rrect(d, [150, hh + 126, w - 30, hh + 136], 5, (235, 235, 235))
    return im


# ---------------------------------------------------------------- compositing
def place(canvas, sprite, x, y, t, t_in, t_out=None, dy=40, from_scale=0.88, anchor="tl"):
    """Появление: подъём + пружина + прозрачность; исчезновение: размытие + прозрачность."""
    if sprite is None or t < t_in:
        return
    p = (t - t_in) / 0.35
    a = ease_out(p * 1.6)
    s = from_scale + (1 - from_scale) * ease_back(p)
    oy = dy * (1 - ease_out(p))
    blur = 0
    if t_out is not None and t > t_out:
        q = clamp((t - t_out) / 0.3)
        if q >= 1:
            return
        a *= 1 - ease_out(q)
        blur = 18 * q
        s *= 1 - 0.04 * q
    w, h = sprite.size
    im = sprite if abs(s - 1) < 1e-3 else sprite.resize((max(1, int(w * s)), max(1, int(h * s))), Image.BICUBIC)
    if blur > 0.5:
        padb = int(blur * 2)
        big = Image.new("RGBA", (im.width + 2 * padb, im.height + 2 * padb), (0, 0, 0, 0))
        big.paste(im, (padb, padb))
        im = big.filter(ImageFilter.GaussianBlur(blur))
        x0, y0 = -padb, -padb
    else:
        x0 = y0 = 0
    if a < 1:
        r, g, b, al = im.split()
        im = Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))
    cx = x + w / 2 if anchor == "tl" else x
    cy = y + h / 2
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2 + oy)))


BADGE = badge_sprite()
CARD_ROBO = course_card("Робототехника", "направление", "robot")
CARD_IT = course_card("IT-курсы", "направление", "code")


def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    place(c, BADGE, 44, 60, t, 0.0, dy=20)
    # сцена 1: вопрос
    place(c, question_card(None, t), 90, 190, t, 0.05, t_out=2.35)
    # сцена 2: плашка + курсы
    place(c, pill_sprite(t), 44, 190, t, 2.62, dy=24, from_scale=0.95)
    place(c, CARD_ROBO, 40, 330, t, 5.10)
    place(c, CARD_IT, 550, 330, t, 6.35)
    return c


def main():
    n = int(round(DURATION * FPS))
    green = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         "subtitles_green.mp4"], stdin=subprocess.PIPE)
    alpha = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
         "subtitles_alpha.mov"], stdin=subprocess.PIPE)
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
