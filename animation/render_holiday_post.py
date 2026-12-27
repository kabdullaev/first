"""Пост-картинка 1080x1350: LOGTECH ACADEMY на новогодних выходных 28.12–03.01, с 4 января снова работаем.
Два языка (русский + узбекский), стиль новогодних роликов (снег, гирлянда, шары, подарки).

python3 render_holiday_post.py <logo.png>  ->  holiday_post.png
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

import render_newyear_ru as ny
from render import BLACK, WHITE, YELLOW, font, rrect, text_w
from render_newyear_ru import DARKRED, RED

W, H = 1080, 1350
ny.H = H                      # снег под формат поста 4:5
ny.BAUBLES = [(110, 120, 40, RED), (290, 200, 30, YELLOW), (800, 190, 36, RED), (975, 110, 30, WHITE)]


def background():
    import numpy as np
    y = np.linspace(0, 1, H)[:, None, None]
    xx = np.linspace(-1, 1, W)[None, :, None]
    base = np.zeros((H, W, 3), np.float32) + np.array([12, 12, 14])
    base = base + (1 - y) * np.array([10, 10, 6])
    base = base + np.exp(-((xx ** 2) / 0.35 + ((y - 0.4) ** 2) / 0.12)) * 26 * np.array([1.0, 0.85, 0.0])
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    for cx, r, col in ((130, 200, (235, 235, 235)), (560, 260, (250, 250, 250)), (980, 210, (238, 238, 238))):
        d.ellipse([cx - r * 1.7, H - 60 - r * 0.3, cx + r * 1.7, H - 60 + r * 1.6], fill=col)
    return im


def gift(d, gx, gy, gw, gh):
    d.rounded_rectangle([gx, gy, gx + gw, gy + gh], 12, fill=RED)
    d.rectangle([gx, gy, gx + gw, gy + 26], fill=DARKRED)
    d.rectangle([gx + gw / 2 - 12, gy, gx + gw / 2 + 12, gy + gh], fill=YELLOW)
    cx = gx + gw / 2
    d.polygon([(cx, gy), (cx - 46, gy - 34), (cx - 40, gy + 6)], fill=YELLOW)
    d.polygon([(cx, gy), (cx + 46, gy - 34), (cx + 40, gy + 6)], fill=YELLOW)
    d.ellipse([cx - 12, gy - 12, cx + 12, gy + 12], fill=YELLOW)


def calendar(num, mon_ru, mon_uz, head, label, label_col, w=270, h=262):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 30, WHITE)
    rrect(d, [0, 0, w - 1, 84], 30, head)
    d.rectangle([0, 54, w - 1, 84], fill=head)
    d.text((w / 2, 44), label, font=font("Black", 30), fill=label_col, anchor="mm")
    d.text((w / 2, 150), num, font=font("Black", 104), fill=BLACK, anchor="mm")
    d.text((w / 2, 214), mon_ru, font=font("Black", 32), fill=BLACK, anchor="mm")
    d.text((w / 2, 244), mon_uz, font=font("Bold", 24), fill=(110, 110, 110), anchor="mm")
    for x in (70, w - 70):     # кольца календаря
        rrect(d, [x - 9, -14, x + 9, 26], 9, (60, 60, 60))
    return im


def center_text(d, y, text, f, col):
    d.text((W / 2, y), text, font=f, fill=col, anchor="mm")


def rich_line(c, y, parts, f):
    """Строка по центру из кусков [(текст, цвет, маркер?)]."""
    d = ImageDraw.Draw(c)
    total = sum(text_w(f, p[0]) + (28 if p[2] else 0) for p in parts)
    x = W / 2 - total / 2
    for txt, col, mark in parts:
        tw = text_w(f, txt)
        if mark:
            x += 14
            rrect(d, [x - 12, y - f.size * 0.66, x + tw + 12, y + f.size * 0.66], 14, YELLOW)
        d.text((x, y), txt, font=f, fill=col, anchor="lm")
        x += tw + (14 if mark else 0)


def main():
    c = background()
    d = ImageDraw.Draw(c)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ny.draw_garland(d, 0.35, glow)
    ny.draw_baubles(d, 0.6)
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    snow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ny.draw_snow(ImageDraw.Draw(snow), 3.3)      # снег — за текстом, чтобы не мешал читать
    c.alpha_composite(snow)

    # логотип
    lg = ny.load_logo(sys.argv[1])
    lw = 165
    lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS)
    lglow = Image.new("RGBA", (lg.width + 160, lg.height + 160), (0, 0, 0, 0))
    yc = Image.new("RGBA", lg.size, YELLOW + (0,))
    yc.putalpha(lg.getchannel("A").point(lambda v: int(v * 0.8)))
    lglow.alpha_composite(yc, (80, 80))
    lglow = lglow.filter(ImageFilter.GaussianBlur(24))
    ly = 140
    c.alpha_composite(lglow, (int(W / 2 - lglow.width / 2), ly - 80))
    c.alpha_composite(lg, (int(W / 2 - lg.width / 2), ly))
    top = ly + lg.height

    # заголовки
    d = ImageDraw.Draw(c)
    center_text(d, top + 52, "ПРАЗДНИЧНЫЕ ВЫХОДНЫЕ", font("Black", 62), WHITE)
    center_text(d, top + 108, "BAYRAM DAM OLISH KUNLARI", font("Black", 40), YELLOW)

    # календари: 28 дек — 3 янв (отдых) → 4 янв (работаем)
    cy = top + 160
    cals = [calendar("28", "ДЕКАБРЯ", "DEKABR", RED, "ОТДЫХ · DAM", WHITE),
            calendar("3", "ЯНВАРЯ", "YANVAR", RED, "ОТДЫХ · DAM", WHITE),
            calendar("4", "ЯНВАРЯ", "YANVAR", YELLOW, "РАБОТАЕМ · ISH", BLACK)]
    xs = [70, 405, 740]
    for im, x in zip(cals, xs):
        c.alpha_composite(im, (x, cy))
    d = ImageDraw.Draw(c)
    # тире между 28 и 3, стрелка к 4
    d.rounded_rectangle([348, cy + 140, 396, cy + 152], 6, fill=WHITE)
    ax = 683
    d.rounded_rectangle([ax - 6, cy + 140, ax + 44, cy + 152], 6, fill=YELLOW)
    d.polygon([(ax + 38, cy + 126), (ax + 58, cy + 146), (ax + 38, cy + 166)], fill=YELLOW)

    # текст на двух языках
    ty = cy + 320
    fb = font("Bold", 38)
    fk = font("Black", 38)
    center_text(d, ty, "Отдыхаем с 28 декабря по 3 января.", fb, WHITE)
    rich_line(c, ty + 58, [("С ", WHITE, False), ("4 января", BLACK, True), (" снова ждём вас!", WHITE, False)], fk)
    d = ImageDraw.Draw(c)
    d.line([(W / 2 - 160, ty + 104), (W / 2 + 160, ty + 104)], fill=(80, 80, 80), width=2)
    center_text(d, ty + 150, "28-dekabrdan 3-yanvargacha dam olamiz.", fb, WHITE)
    rich_line(c, ty + 208, [("4-yanvardan", BLACK, True), (" yana sizni kutamiz!", WHITE, False)], fk)

    # подарки на снегу
    d = ImageDraw.Draw(c)
    for g in ((40, 1225, 150, 115), (180, 1260, 100, 85), (880, 1220, 150, 120)):
        gift(d, *g)

    # поздравление
    f = font("Black", 40)
    txt = "С Новым годом!  ·  Yangi yil muborak!"
    pw = text_w(f, txt) + 70
    py = ty + 262
    pill = Image.new("RGBA", (pw, 80), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pill)
    rrect(pd, [0, 0, pw - 1, 79], 24, RED)
    pd.text((pw / 2, 42), txt, font=f, fill=WHITE, anchor="mm")
    c.alpha_composite(pill, (int(W / 2 - pw / 2), py))

    c.convert("RGB").save("holiday_post.png", quality=95)
    print("saved holiday_post.png", c.size)


if __name__ == "__main__":
    main()
