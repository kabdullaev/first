"""Строгий пост 1080x1350: режим работы LOGTECH ACADEMY на праздники (RU + UZ).
Минимализм: чёрный фон, логотип, типографика, жёлтый акцент.

python3 render_holiday_post_strict.py <logo.png>  ->  holiday_post_strict.png
"""
import sys

from PIL import Image, ImageDraw

from render import WHITE, YELLOW, font
from render_newyear_ru import load_logo

W, H = 1080, 1350
BG = (13, 13, 13)
LINE = (52, 52, 52)
MUTED = (140, 140, 140)
M = 96                          # поля


def main():
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)

    # логотип + рамка-шапка
    lg = load_logo(sys.argv[1])
    lw = 120
    lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS)
    c.alpha_composite(lg, (M, 92))
    d.text((W - M, 92 + lg.height / 2 - 14), "ACADEMY", font=font("SemiBold", 26), fill=MUTED, anchor="rm")
    d.text((W - M, 92 + lg.height / 2 + 18), "2026 — 2027", font=font("SemiBold", 26), fill=MUTED, anchor="rm")
    y = 92 + lg.height + 56
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    # заголовок
    y += 72
    d.rectangle([M, y - 4, M + 64, y + 4], fill=YELLOW)
    y += 112
    d.text((M, y), "Праздничный", font=font("Black", 92), fill=WHITE, anchor="ls")
    y += 100
    d.text((M, y), "режим работы", font=font("Black", 92), fill=WHITE, anchor="ls")
    y += 58
    d.text((M, y), "Bayram kunlaridagi ish tartibi", font=font("SemiBold", 40), fill=MUTED, anchor="ls")

    # таблица
    y += 78
    rows = [
        ("Выходные", "Dam olish kunlari", "28.12 — 03.01", WHITE),
        ("Возобновляем работу", "Ish qayta boshlanadi", "04.01", YELLOW),
    ]
    for ru, uz, val, col in rows:
        d.line([(M, y), (W - M, y)], fill=LINE, width=2)
        d.text((M, y + 62), ru, font=font("Bold", 38), fill=WHITE, anchor="ls")
        d.text((M, y + 108), uz, font=font("SemiBold", 32), fill=MUTED, anchor="ls")
        d.text((W - M, y + 86), val, font=font("Black", 66), fill=col, anchor="rm")
        y += 150
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    # пояснение на двух языках
    y += 74
    d.text((M, y), "С 4 января занятия проходят в обычном режиме.", font=font("SemiBold", 34), fill=WHITE,
           anchor="ls")
    y += 50
    d.text((M, y), "4-yanvardan darslar odatdagi tartibda davom etadi.", font=font("SemiBold", 34), fill=MUTED,
           anchor="ls")

    # подвал
    fy = H - 96
    d.line([(M, fy - 62), (W - M, fy - 62)], fill=LINE, width=2)
    d.text((M, fy), "С Новым годом!", font=font("Bold", 34), fill=WHITE, anchor="ls")
    d.text((W - M, fy), "Yangi yil muborak!", font=font("Bold", 34), fill=YELLOW, anchor="rs")

    c.convert("RGB").save("holiday_post_strict.png")
    print("saved", c.size)


if __name__ == "__main__":
    main()
