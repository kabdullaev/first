"""Официальный пост 1080x1350: график работы LOGTECH ACADEMY в праздничные дни (RU + UZ).
Минимализм: чёрный фон, логотип, типографика, жёлтый акцент.

python3 render_holiday_post_strict.py <logo.png>  ->  holiday_post_strict.png
"""
import sys

from PIL import Image, ImageDraw

from render import WHITE, YELLOW, font, text_w
from render_newyear_ru import load_logo

W, H = 1080, 1350
BG = (13, 13, 13)
LINE = (52, 52, 52)
MUTED = (140, 140, 140)
M = 96                          # поля
TW = W - 2 * M


def para(d, y, text, f, col, lh):
    """Текст с переносом по ширине TW; возвращает y после последней строки."""
    line = ""
    for w in text.split():
        test = (line + " " + w).strip()
        if text_w(f, test) > TW and line:
            d.text((M, y), line, font=f, fill=col, anchor="ls")
            y += lh
            line = w
        else:
            line = test
    d.text((M, y), line, font=f, fill=col, anchor="ls")
    return y + lh


def main():
    c = Image.new("RGBA", (W, H), BG + (255,))
    d = ImageDraw.Draw(c)

    # шапка: логотип + пометка «официальное уведомление»
    lg = load_logo(sys.argv[1])
    lw = 90
    lg = lg.resize((lw, int(lw * lg.height / lg.width)), Image.LANCZOS)
    c.alpha_composite(lg, (M, 56))
    mid = 56 + lg.height / 2
    d.text((W - M, mid - 16), "ОФИЦИАЛЬНОЕ УВЕДОМЛЕНИЕ", font=font("Bold", 24), fill=WHITE, anchor="rm")
    d.text((W - M, mid + 18), "RASMIY XABARNOMA", font=font("Bold", 24), fill=MUTED, anchor="rm")
    y = 56 + lg.height + 34
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    # заголовок
    y += 44
    d.rectangle([M, y - 4, M + 64, y + 4], fill=YELLOW)
    y += 80
    d.text((M, y), "График работы", font=font("Black", 78), fill=WHITE, anchor="ls")
    y += 78
    d.text((M, y), "в праздничные дни", font=font("Black", 78), fill=WHITE, anchor="ls")
    y += 48
    d.text((M, y), "Bayram kunlaridagi ish tartibi", font=font("SemiBold", 36), fill=YELLOW, anchor="ls")

    # обращение
    y += 60
    y = para(d, y, "Уважаемые учащиеся и родители! Сообщаем о графике работы LOGTECH ACADEMY "
                   "в период новогодних праздников.", font("SemiBold", 29), WHITE, 37)
    y += 6
    y = para(d, y, "Hurmatli oʻquvchilar va ota-onalar! Yangi yil bayrami munosabati bilan "
                   "LOGTECH ACADEMY ish tartibi haqida maʼlum qilamiz.", font("SemiBold", 29), MUTED, 37)

    # таблица
    y += 14
    rows = [
        ("Нерабочие дни", "Dam olish kunlari", "28.12 — 03.01", WHITE),
        ("Начало работы", "Ish boshlanishi", "04.01", YELLOW),
    ]
    for ru, uz, val, col in rows:
        d.line([(M, y), (W - M, y)], fill=LINE, width=2)
        d.text((M, y + 52), ru, font=font("Bold", 36), fill=WHITE, anchor="ls")
        d.text((M, y + 90), uz, font=font("SemiBold", 30), fill=MUTED, anchor="ls")
        d.text((W - M, y + 66), val, font=font("Black", 64), fill=col, anchor="rm")
        y += 116
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)

    # заключение
    y += 50
    y = para(d, y, "Занятия возобновятся 4 января в штатном режиме. Благодарим за понимание!",
             font("SemiBold", 29), WHITE, 37)
    y = para(d, y, "4-yanvardan darslar odatdagi tartibda davom etadi. Tushunganingiz uchun rahmat!",
             font("SemiBold", 29), MUTED, 37)

    # подпись
    fy = H - 66
    d.line([(M, fy - 84), (W - M, fy - 84)], fill=LINE, width=2)
    d.text((M, fy - 36), "С уважением, администрация LOGTECH ACADEMY", font=font("Bold", 27), fill=WHITE,
           anchor="ls")
    d.text((M, fy), "Hurmat bilan, LOGTECH ACADEMY maʼmuriyati", font=font("Bold", 27), fill=MUTED, anchor="ls")

    print("content bottom:", y, "footer line:", fy - 84)
    c.convert("RGB").save("holiday_post_strict.png")
    print("saved", c.size)


if __name__ == "__main__":
    main()
