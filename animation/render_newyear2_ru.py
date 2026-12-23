"""Новогодняя анимация №2: «Хочешь создавать собственные компьютерные игры?..» (русский).
Тот же стиль, что render_newyear_ru.py: снег, гирлянда, шары, подарки, финал с логотипом.

python3 render_newyear2_ru.py <logo.png> <voice.mov>  ->  newyear2_ru.mp4
"""
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter

import render_newyear_ru as ny
from render import BLACK, GREY, H, W, WHITE, YELLOW, clamp, ease_back, ease_out, font, rrect, text_w
from render_newyear_ru import DARKRED, RED, SAFE, headline, ic_tile, put

FPS = 30
DURATION = 20.0
END = 18.05          # с этого момента — финал с логотипом

# ------------------------------------------------------------------ заголовки
# (t_in, t_out, cy, [(слово, t0)], size, mark)
HEADS = [
    (0.00, 2.05, 470, [("Хочешь", 0.0), ("создавать", 0.2), ("собственные", 0.6), ("компьютерные", 1.12),
                       ("игры?", 1.64)], 66, "игры?"),
    (2.10, 3.95, 430, [("Добро", 2.14), ("пожаловать", 2.48), ("в", 2.90)], 60, None),
    (2.10, 3.95, 560, [("программирование", 2.96)], 84, "программирование"),
    (3.98, 5.84, 470, [("Интересуешься", 4.0), ("искусственным", 4.6), ("интеллектом?", 5.22)], 66, None),
    (5.86, 9.45, 430, [("Научим", 5.88), ("использовать", 6.28)], 60, None),
    (5.86, 9.45, 560, [("AI", 6.56)], 120, "AI"),
    (9.46, 12.26, 470, [("А", 9.48), ("если", 9.72), ("мечтаешь", 9.90), ("собирать", 10.34), ("роботов", 10.74)],
     66, "роботов"),
    (12.26, 13.76, 430, [("Попробуй", 12.28), ("себя", 12.70), ("в", 12.84)], 60, None),
    (12.26, 13.76, 560, [("робототехнике", 12.98)], 88, "робототехнике"),
    (13.76, END, 400, [("Короче", 13.78), ("говоря,", 14.2)], 52, None),
    (13.76, END, 500, [("не", 14.46), ("просто", 14.58), ("сидим", 14.82), ("за", 15.22), ("компьютером,", 15.34)],
     46, None),
    (15.92, END, 630, [("а", 15.94), ("учимся", 16.14), ("СОЗДАВАТЬ", 16.44)], 70, "СОЗДАВАТЬ"),
]


def draw_heads(fg, t):
    for t_in, t_out, cy, parts, size, mark in HEADS:
        if not (t_in <= t < t_out + 0.25):
            continue
        a = 1 - clamp((t - t_out) / 0.25)
        put(fg, headline(parts, t, size, mark=mark), W / 2, cy, a)
    # зачёркивание «не просто сидим за компьютером»
    if 15.92 <= t < END + 0.25:
        f = font("Black", 46)
        words = ["не", "просто", "сидим", "за", "компьютером,"]
        lw = sum(text_w(f, w) for w in words) + 0.3 * 46 * 4
        p = ease_out((t - 15.92) / 0.35)
        a = 1 - clamp((t - END) / 0.25)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).line([(W / 2 - lw / 2 - 10, 500), (W / 2 - lw / 2 - 10 + (lw + 20) * p, 500)],
                                 fill=RED + (int(255 * a),), width=9)
        fg.alpha_composite(lay)


# ------------------------------------------------------------------ карточка-окно
CWID, CHEI = 820, 700


def wcard(title, icon):
    im = Image.new("RGBA", (CWID, CHEI), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, CWID - 1, CHEI - 1], 36, WHITE)
    rrect(d, [0, 0, CWID - 1, 130], 36, BLACK)
    d.rectangle([0, 100, CWID - 1, 130], fill=WHITE)
    im.alpha_composite(ic_tile(84, icon), (36, 10))
    d.text((140, 54), title, font=font("Black", 46), fill=WHITE, anchor="lm")
    bx, by = CWID - 70, 64
    d.polygon([(bx, by), (bx - 52, by - 34), (bx - 52, by + 34)], fill=RED)
    d.polygon([(bx, by), (bx + 52, by - 34), (bx + 52, by + 34)], fill=RED)
    d.polygon([(bx - 6, by), (bx - 30, by + 66), (bx - 14, by + 60)], fill=DARKRED)
    d.polygon([(bx + 6, by), (bx + 30, by + 66), (bx + 14, by + 60)], fill=DARKRED)
    d.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=DARKRED)
    return im, d


# --- 1. своя игра
def card_game(t):
    im, d = wcard("МОЯ ИГРА", "game")
    x0, y0, x1, y1 = 40, 160, CWID - 40, CHEI - 40
    rrect(d, [x0, y0, x1, y1], 24, (16, 16, 18))
    gy = y1 - 90
    d.rectangle([x0 + 20, gy, x1 - 20, gy + 8], fill=YELLOW)
    for k in range(12):   # мелкие «звёзды» на заднем плане
        sx = x0 + 30 + (k * 97 - t * 40) % (x1 - x0 - 60)
        sy = y0 + 60 + (k * 53) % 200
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(90, 90, 90))
    speed, gap = 260, 330
    cx = x0 + 170
    near = 1e9
    for k in range(6):
        bx = x1 - 20 - ((t * speed + k * gap) % (gap * 3))
        if x0 + 20 < bx < x1 - 60:
            d.rectangle([bx, gy - 56, bx + 48, gy], fill=RED)
            d.rectangle([bx + 6, gy - 50, bx + 42, gy - 44], fill=(255, 120, 120))
        near = min(near, abs(bx + 24 - cx))
    jump = 150 * max(0.0, 1 - (near / 110) ** 2)
    py = gy - 60 - jump
    d.rounded_rectangle([cx - 30, py, cx + 30, py + 60], 10, fill=YELLOW)
    d.rectangle([cx + 2, py + 16, cx + 12, py + 28], fill=BLACK)
    d.rectangle([cx + 18, py + 16, cx + 28, py + 28], fill=BLACK)
    d.polygon([(cx - 30, py + 6), (cx - 4, py - 30), (cx + 22, py + 6)], fill=RED)   # новогодний колпак
    d.ellipse([cx - 12, py - 40, cx + 4, py - 24], fill=WHITE)
    d.text((x0 + 30, y0 + 30), f"SCORE {int(t * 37):04d}", font=font("Black", 34), fill=WHITE, anchor="lt")
    d.text((x1 - 30, y0 + 30), "♥♥♥", font=font("Black", 34), fill=RED, anchor="rt")
    return im


# --- 2. AI-чат
def bubble(d, x, y, text, me, f):
    w = text_w(f, text) + 56
    if me:
        rrect(d, [x - w, y, x, y + 84], 28, YELLOW)
        d.text((x - w / 2, y + 44), text, font=f, fill=BLACK, anchor="mm")
    else:
        rrect(d, [x, y, x + w, y + 84], 28, BLACK)
        d.text((x + w / 2, y + 44), text, font=f, fill=WHITE, anchor="mm")


def card_ai(t):
    im, d = wcard("AI ПОМОЩНИК", "ai")
    f = font("Bold", 38)
    if t < 6.3:   # пульсирующий «мозг» AI до начала чата
        a = 1 - clamp((t - 5.9) / 0.4)
        p = ease_back(clamp((t - 4.2) / 0.4)) * (1 + 0.06 * math.sin(t * 5))
        sz = max(4, int(260 * p))
        ic = ic_ai(260).resize((sz, sz))
        if a < 1:
            ic.putalpha(ic.getchannel("A").point(lambda v: int(v * a)))
        im.alpha_composite(ic, (int(CWID / 2 - sz / 2), int(410 - sz / 2)))
        for k in range(8):
            ang = t * 1.5 + k * math.pi / 4
            r = 190 + 12 * math.sin(t * 4 + k)
            x, y = CWID / 2 + r * math.cos(ang), 410 + r * math.sin(ang) * 0.8
            col = (RED, YELLOW)[k % 2]
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=col + (int(255 * a * min(1, p)),))
    if t >= 6.0:
        bubble(d, CWID - 40, 170, "Придумай мне проект", True, f)
    if 6.5 <= t < 7.4:
        rrect(d, [40, 290, 190, 374], 28, BLACK)
        for i in range(3):
            a = 0.5 + 0.5 * math.sin(t * 12 - i)
            c = tuple(int(255 * (0.4 + 0.6 * a)) for _ in range(3))
            d.ellipse([72 + i * 36, 320, 94 + i * 36, 342], fill=c)
    items = [("🎮 игра", 7.4), ("🤖 бот", 7.84), ("🌐 сайт", 8.36)]
    if t >= 7.4:
        bubble(d, 40, 290, "Готово! Вот идеи:", False, f)
        for i, (txt, t0) in enumerate(items):
            if t < t0:
                continue
            p = ease_back((t - t0) / 0.3)
            label = txt.split(" ", 1)[1].upper()
            tw = 220
            x = 40 + i * (tw + 30)
            y = 420 + 40 * (1 - p)
            rrect(d, [x, y, x + tw, y + 200], 26, YELLOW if i != 1 else RED)
            ic = ic_tile(90, ("game", "robot", "tv")[i]) if i != 1 else None
            if ic is not None:
                im.alpha_composite(ic, (int(x + tw / 2 - 45), int(y + 22)))
            else:
                from render import icon_tile
                im.alpha_composite(icon_tile(90, "robot"), (int(x + tw / 2 - 45), int(y + 22)))
            d.text((x + tw / 2, y + 160), label, font=font("Black", 40),
                   fill=BLACK if i != 1 else WHITE, anchor="mm")
    return im


# --- 3. робот
def card_robot(t):
    im, d = wcard("РОБОТОТЕХНИКА", "game")
    from render import icon_tile
    im.alpha_composite(icon_tile(84, "robot"), (36, 10))
    gx, gy = CWID / 2, CHEI - 90
    d.rectangle([60, gy + 40, CWID - 60, gy + 48], fill=(220, 220, 220))
    move = 0.0
    if t >= 11.24:
        move = 170 * math.sin((t - 11.24) * 2.4)
    cx = gx + move

    def drop(t0):
        return -400 * (1 - ease_back(clamp((t - t0) / 0.35))) if t >= t0 else None

    o = drop(10.34)          # колёса
    if o is not None:
        rot = (t - 11.24) * 6 if t >= 11.24 else 0
        for wx in (-80, 80):
            x, y = cx + wx, gy + o
            d.ellipse([x - 40, y - 40, x + 40, y + 40], fill=BLACK)
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=YELLOW)
            d.line([(x, y), (x + 34 * math.cos(rot), y + 34 * math.sin(rot))], fill=YELLOW, width=6)
    o = drop(10.60)          # корпус
    if o is not None:
        y = gy - 40 + o
        rrect(d, [cx - 120, y - 170, cx + 120, y], 26, YELLOW)
        rrect(d, [cx - 70, y - 130, cx + 70, y - 50], 14, BLACK)
        for i in range(3):
            on = 0.5 + 0.5 * math.sin(t * 6 + i * 2)
            d.ellipse([cx - 50 + i * 40, y - 100, cx - 30 + i * 40, y - 80],
                      fill=(RED, YELLOW, WHITE)[i] if on > 0.4 else (60, 60, 60))
        wave = math.sin((t - 11.24) * 8) * 0.6 if t >= 11.24 else 0
        for side in (-1, 1):
            ax, ay = cx + side * 120, y - 140
            ex = ax + side * 70 * math.cos(wave * side)
            ey = ay + 70 * math.sin(-0.4 + wave * side)
            d.line([(ax, ay), (ex, ey)], fill=BLACK, width=14)
            d.ellipse([ex - 16, ey - 16, ex + 16, ey + 16], fill=RED)
    o = drop(10.90)          # голова
    if o is not None:
        y = gy - 210 + o
        rrect(d, [cx - 90, y - 130, cx + 90, y], 30, BLACK)
        blink = (t % 2.2) > 2.05
        for ex in (-40, 40):
            if blink:
                d.rectangle([cx + ex - 18, y - 70, cx + ex + 18, y - 62], fill=YELLOW)
            else:
                d.ellipse([cx + ex - 20, y - 88, cx + ex + 20, y - 48], fill=YELLOW)
        d.arc([cx - 30, y - 50, cx + 30, y - 20], 20, 160, fill=WHITE, width=5)
        # новогодний колпак
        d.polygon([(cx - 92, y - 118), (cx + 20, y - 230), (cx + 92, y - 118)], fill=RED)
        d.rounded_rectangle([cx - 100, y - 134, cx + 100, y - 106], 14, fill=WHITE)
        d.ellipse([cx + 4, y - 250, cx + 40, y - 214], fill=WHITE)
    return im


# --- 4. итог: три направления
def card_sum(t):
    im = Image.new("RGBA", (CWID, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    from render import icon_tile
    tiles = [("code", "IT", 13.80), ("ai", "AI", 14.10), ("robot", "Роботы", 14.40)]
    for i, (ic, lb, t0) in enumerate(tiles):
        if t < t0:
            continue
        p = ease_back((t - t0) / 0.35)
        tw = 250
        x = i * (tw + 35)
        layer = Image.new("RGBA", (tw, 290), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        rrect(ld, [0, 0, tw - 1, 289], 30, WHITE)
        icn = icon_tile(120, ic) if ic in ("code", "robot") else ic_ai(120)
        layer.alpha_composite(icn, (int(tw / 2 - 60), 34))
        ld.text((tw / 2, 230), lb, font=font("Black", 48), fill=BLACK, anchor="mm")
        if t >= 16.44:
            q = ease_back((t - 16.44 - i * 0.12) / 0.3) if t >= 16.44 + i * 0.12 else 0
            if q > 0:
                r = 34 * q
                ld.ellipse([tw - 50 - r, 40 - r, tw - 50 + r, 40 + r], fill=RED)
                ld.line([(tw - 64, 40), (tw - 52, 52), (tw - 34, 28)], fill=WHITE, width=7)
        s = max(0.05, 0.5 + 0.5 * p)
        layer = layer.resize((max(1, int(tw * s)), max(1, int(290 * s))))
        im.alpha_composite(layer, (int(x + tw / 2 - layer.width / 2), int(150 - layer.height / 2)))
    return im


def ic_ai(s):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    rrect(d, [s * .26, s * .26, s * .74, s * .74], s * .08, YELLOW)
    for k in range(3):
        p = s * (.36 + k * .14)
        for a, b in (((p, s * .14), (p, s * .26)), ((p, s * .74), (p, s * .86)),
                     ((s * .14, p), (s * .26, p)), ((s * .74, p), (s * .86, p))):
            d.line([a, b], fill=WHITE, width=max(3, s // 22))
    d.text((s * .5, s * .5), "AI", font=font("Black", int(s * .26)), fill=BLACK, anchor="mm")
    return im


_orig_ic_tile = ny.ic_tile


def ic_tile2(s, kind):
    return ic_ai(s) if kind == "ai" else _orig_ic_tile(s, kind)


ic_tile = ic_tile2   # noqa: F811  (карточки используют AI-иконку)


SCENES = [(card_game, 0.25, 3.95), (card_ai, 4.0, 9.45), (card_robot, 9.48, 13.74)]


# ------------------------------------------------------------------ кадр
def frame(t, logo, logo_glow):
    c = ny.BG.copy()
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    if t < END + 0.3:
        draw_heads(fg, t)
    for fn, t_in, t_out in SCENES:
        if t_in <= t < t_out + 0.3:
            tin = ease_back(clamp((t - t_in) / 0.45))
            tout = clamp((t - t_out) / 0.3)
            put(fg, fn(t), W / 2, 1180 + 500 * (1 - tin) + 200 * ease_out(tout), 1 - tout)
    if 13.76 <= t < END + 0.3:
        put(fg, card_sum(t), W / 2, 1060, 1 - clamp((t - END) / 0.3))
        if t >= 16.92:
            q = ease_back(clamp((t - 16.92) / 0.35))
            f = font("Black", 62)
            txt = "СВОИМИ РУКАМИ"
            tag = Image.new("RGBA", (text_w(f, txt) + 90, 112), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            rrect(td, [0, 0, tag.width - 1, 111], 30, RED)
            td.text((tag.width / 2, 58), txt, font=f, fill=WHITE, anchor="mm")
            put(fg, tag, W / 2, 1330, min(1, q) * (1 - clamp((t - END) / 0.3)), 0.7 + 0.3 * q)

    # финал с логотипом (как в ролике 1)
    if t >= END:
        te = t - END
        p = ease_out(clamp(te / 0.6))
        s = 0.82 + 0.18 * ease_back(clamp(te / 0.6))
        pulse = 0.75 + 0.25 * math.sin(te * 3)
        put(glow, logo_glow, W / 2, 860, p * pulse, s)
        put(fg, logo, W / 2, 860, p, s)
        if te >= 0.5:
            q = ease_back(clamp((te - 0.5) / 0.35))
            f = font("Black", 58)
            tag = Image.new("RGBA", (text_w(f, "КАНИКУЛЫ С ПОЛЬЗОЙ") + 80, 104), (0, 0, 0, 0))
            td = ImageDraw.Draw(tag)
            rrect(td, [0, 0, tag.width - 1, 103], 28, YELLOW)
            td.text((tag.width / 2, 54), "КАНИКУЛЫ С ПОЛЬЗОЙ", font=f, fill=BLACK, anchor="mm")
            put(fg, tag, W / 2, 1330, min(1, q), 0.7 + 0.3 * q)
        if te >= 0.8:
            q = ease_out(clamp((te - 0.8) / 0.3))
            f2 = font("Black", 54)
            nyb = Image.new("RGBA", (text_w(f2, "С Новым годом!") + 70, 92), (0, 0, 0, 0))
            nd = ImageDraw.Draw(nyb)
            rrect(nd, [0, 0, nyb.width - 1, 91], 26, RED)
            nd.text((nyb.width / 2, 48), "С Новым годом!", font=f2, fill=WHITE, anchor="mm")
            put(fg, nyb, W / 2, 1460 + 20 * (1 - q), q)

    fg = fg.resize((int(W * SAFE), int(H * SAFE)), Image.LANCZOS)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.alpha_composite(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    ny.draw_garland(d, t, glow)
    ny.draw_baubles(d, t)
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    c.alpha_composite(layer)
    snow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ny.draw_snow(ImageDraw.Draw(snow), t)
    c.alpha_composite(snow)
    return c.convert("RGB")


def make_logo(path):
    lg = ny.load_logo(path)
    lg = lg.resize((560, int(560 * lg.height / lg.width)), Image.LANCZOS)
    gl = Image.new("RGBA", (lg.width + 200, lg.height + 200), (0, 0, 0, 0))
    ycol = Image.new("RGBA", lg.size, YELLOW + (0,))
    ycol.putalpha(lg.getchannel("A"))
    gl.alpha_composite(ycol, (100, 100))
    return lg, gl.filter(ImageFilter.GaussianBlur(30))


def main():
    lg, gl = make_logo(sys.argv[1])
    voice = sys.argv[2]
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-i", "-", "-i", voice, "-map", "0:v", "-map", "1:a",
                           "-af", "apad", "-t", str(DURATION),
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                           "-movflags", "+faststart", "newyear2_ru.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS, lg, gl).tobytes())
    ff.stdin.close()
    ff.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
