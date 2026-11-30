"""Ролик 2 (расписание), узбекский. Тот же стиль, что render.py.

Речь: «Haftasiga 3 marta 1,5 soatdan darslar oʻtiladi. 3 kunlarda vaqtingiz
boʻlmasa, shanba kuni 3 soatlik mashgʻulotlarimiz ham bor.»
Выход: schedule_green_uz.mp4 и schedule_alpha_uz.mov
"""
import subprocess

from PIL import Image, ImageDraw

from render import (BLACK, GREEN, GREY, H, W, WHITE, YELLOW, dots, ease_out, font, icon_tile, place,
                    rrect, text_w, BADGE)

FPS = 60
DURATION = 11.208
END = 8.95  # дальше в ролике идёт заставка CapCut — всё уходит


def tile(size, kind):
    if kind not in ("calendar", "clock", "star"):
        return icon_tile(size, kind)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size
    rrect(d, [0, 0, s - 1, s - 1], s // 5, BLACK)
    if kind in ("calendar", "star"):
        rrect(d, [s * .2, s * .26, s * .8, s * .8], s * .07, YELLOW)
        d.rectangle([s * .2, s * .38, s * .8, s * .42], fill=BLACK)
        for x in (.34, .66):
            rrect(d, [s * (x - .03), s * .16, s * (x + .03), s * .32], s * .02, YELLOW)
        if kind == "calendar":
            for i in range(3):
                for j in range(2):
                    cx, cy = s * (.32 + i * .18), s * (.53 + j * .15)
                    d.rectangle([cx - s * .04, cy - s * .04, cx + s * .04, cy + s * .04], fill=BLACK)
        else:
            f = font("Black", int(s * .34))
            d.text((s * .5, s * .62), "SH", font=f, fill=BLACK, anchor="mm")
    else:
        w = max(4, s // 14)
        d.ellipse([s * .18, s * .18, s * .82, s * .82], outline=YELLOW, width=w)
        d.line([s * .5, s * .5, s * .5, s * .3], fill=YELLOW, width=w)
        d.line([s * .5, s * .5, s * .65, s * .58], fill=YELLOW, width=w)
        d.ellipse([s * .46, s * .46, s * .54, s * .54], fill=YELLOW)
    return im


def card_frame(w, h, label, hh=64):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, w - 1, h - 1], 26, WHITE)
    rrect(d, [0, 0, w - 1, hh + 26], 26, BLACK)
    d.rectangle([0, hh, w - 1, hh + 26], fill=WHITE)
    x = dots(d, 30, hh // 2)
    d.text((x, hh // 2), label, font=font("Bold", 30), fill=WHITE, anchor="lm")
    return im, d


def fade_text(im, xy, text, f, col, t, t0, anchor="ls", rise=22):
    if t < t0:
        return
    p = ease_out((t - t0) / 0.22)
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).text((xy[0], xy[1] + rise * (1 - p)), text, font=f, fill=col + (int(255 * p),),
                               anchor=anchor)
    im.alpha_composite(layer)


def schedule_card(t):
    """«DARSLAR JADVALI»: 3 marta haftasiga | 1,5 soat har bir dars."""
    w, hh, h = 900, 64, 262
    im, d = card_frame(w, h, "DARSLAR JADVALI", hh)
    d.line([w // 2, hh + 46, w // 2, h - 34], fill=(225, 225, 225), width=3)
    fb, fs = font("Black", 64), font("Bold", 30)
    cols = [(30, "calendar", "3 marta", "haftasiga", 0.76, 1.48),
            (w // 2 + 26, "clock", "1,5 soat", "har bir dars", 2.28, 2.60)]
    for x, ic, big, small, t_ic, t_big in cols:
        if t >= t_ic:
            p = ease_out((t - t_ic) / 0.25)
            ti = tile(120, ic)
            sz = max(1, int(120 * (0.6 + 0.4 * p)))
            ti = ti.resize((sz, sz))
            im.alpha_composite(ti, (int(x + 60 - sz / 2), int(hh + 26 + 32 + 60 - sz / 2)))
        bx = x + 140
        if t >= t_big:
            mw = int((text_w(fb, big) + 24) * ease_out((t - t_big - 0.05) / 0.25))
            if mw > 0:
                rrect(d, [bx - 10, hh + 52, bx - 10 + mw, hh + 128], 14, YELLOW)
        fade_text(im, (bx, hh + 114), big, fb, BLACK, t, t_big)
        fade_text(im, (bx + 2, hh + 166), small, fs, GREY, t, t_ic)
    return im


PILL_PARTS = [("Vaqtingiz", 4.30, WHITE), (" boʻlmasa —", 5.00, WHITE), (" SHANBA", 5.86, YELLOW)]


def pill(t):
    f = font("Bold", 58)
    vis = [p for p in PILL_PARTS if t >= p[1]]
    if not vis:
        return None
    last = vis[-1][1]
    prev_w = text_w(f, "".join(p[0] for p in vis[:-1])) if len(vis) > 1 else 0
    cur_w = text_w(f, "".join(p[0] for p in vis))
    pw = prev_w + (cur_w - prev_w) * ease_out((t - last) / 0.22)
    pad, h = 34, 104
    full = text_w(f, "".join(p[0] for p in PILL_PARTS))
    im = Image.new("RGBA", (int(full + 2 * pad + 4), h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rrect(d, [0, 0, int(pw + 2 * pad), h - 1], 24, BLACK)
    x = pad
    for txt, t0, col in vis:
        fade_text(im, (x, h / 2 + 2), txt, f, col, t, t0, anchor="lm", rise=0)
        x += f.getlength(txt)
    return im


def saturday_card(t):
    """«QOʻSHIMCHA»: Shanba kuni — 3 soatlik mashgʻulot."""
    w, hh, h = 900, 64, 236
    im, d = card_frame(w, h, "QOʻSHIMCHA", hh)
    im.alpha_composite(tile(116, "star"), (30, hh + 34))
    fb, fs = font("Black", 60), font("Bold", 30)
    fade_text(im, (170, hh + 92), "Shanba kuni", fb, BLACK, t, 6.30)
    t3 = 6.62
    if t >= t3:
        label = "3 soatlik"
        mw = int((text_w(fs, label) + 24) * ease_out((t - t3 - 0.05) / 0.25))
        if mw > 0:
            rrect(d, [160, hh + 106, 160 + mw, hh + 150], 10, YELLOW)
    fade_text(im, (172, hh + 140), "3 soatlik", fs, BLACK, t, t3)
    fade_text(im, (172 + text_w(fs, "3 soatlik") + 26, hh + 140), "mashgʻulotlar", fs, GREY, t, 7.38)
    return im


def frame_rgba(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    place(c, BADGE, 44, 40, t, 0.0, t_out=END, dy=20)
    place(c, schedule_card(t), 90, 160, t, 0.70, t_out=4.12)
    place(c, pill(t), 44, 160, t, 4.30, t_out=END, dy=24, from_scale=0.95)
    place(c, saturday_card(t), 90, 284, t, 6.20, t_out=END)
    return c


def main():
    n = int(round(DURATION * FPS))
    common = ["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo"]
    green = subprocess.Popen(common + ["-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                       "schedule_green_uz.mp4"], stdin=subprocess.PIPE)
    alpha = subprocess.Popen(common + ["-pix_fmt", "rgba", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                                       "-pix_fmt", "yuva444p10le", "schedule_alpha_uz.mov"], stdin=subprocess.PIPE)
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
