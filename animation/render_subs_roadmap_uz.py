"""Ролик 4: субтитры на весь ролик (узбекский), стиль как в render_grant_uz.py.

Выход:
  subs_roadmap_green_uz.mp4      — только субтитры на зелёном
  subs_roadmap_full_green_uz.mp4 — субтитры + анимация пустого места одним файлом
"""
import subprocess

from PIL import Image

import render_grant_uz as g
import render_roadmap_uz as rm
from render import GREEN, H, W, place

FPS = 60
DURATION = rm.DURATION

g.SUBS = [
    (0.00, 1.50, [("2", 0.00), ("oy", 0.32), ("ichida", 0.54), ("shunaqa", 0.82)]),
    (1.50, 2.94, [("mashina", 1.50), ("sotib", 1.80), ("olishni", 1.98), ("xohlaysizmi?", 2.24)]),
    (2.94, 4.56, [("Unda", 2.94), ("sunʼiy", 3.70), ("intellekt", 4.08), ("va", 4.48)]),
    (4.56, 6.60, [("dasturlashni", 4.56), ("oʻrganishni", 5.18), ("birga", 5.84), ("boshlaylik.", 6.08)]),
    (6.60, 8.72, [("Logtech", 6.60), ("Akademiyasida", 7.30), ("siz", 7.96)]),
    (8.72, 10.08, [("IT'ni", 8.72), ("noldan", 9.18), ("oʻrganasiz", 9.50), ("va", 9.96)]),
    (10.08, 11.90, [("real", 10.08), ("loyihalar", 10.42), ("yordamida", 10.98), ("oʻrganasiz", 11.36)]),
    (11.90, 13.72, [("va", 11.90), ("mehnat", 12.42), ("bozorida", 12.76), ("talab", 13.18), ("yuqori", 13.44)]),
    (13.72, 15.94, [("boʻlgan", 13.72), ("koʻnikmalarga", 14.12), ("ega", 15.14), ("boʻlasiz.", 15.34)]),
    (15.94, 17.60, [("Yuqori", 15.94), ("texnologiyalar", 16.50), ("olamiga", 17.20)]),
    (17.60, 18.72, [("yoʻlingiz", 17.60), ("aynan", 18.04), ("shu", 18.36), ("yerdan", 18.52)]),
    (18.72, DURATION, [("Logtech", 18.72), ("Akademiyasidan", 19.50), ("boshlanadi.", 20.16)]),
]
g.KEY = {"2", "oy", "mashina", "sunʼiy", "intellekt", "dasturlashni", "Logtech", "Akademiyasida", "IT'ni", "noldan",
         "real", "loyihalar", "talab", "yuqori", "koʻnikmalarga", "Yuqori", "texnologiyalar", "aynan",
         "Akademiyasidan"}

SUB_CY = 1580       # обычная позиция (в координатах до сжатия к центру)
SUB_CY_GAP = 1815   # во вставке — ниже, чтобы не налезать на финальный блок анимации


def subs_layer(t):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sp, st = g.subtitle(t)
    if sp is not None:
        cy = SUB_CY_GAP if rm.GAP[0] <= t < rm.GAP[1] else SUB_CY
        place(c, sp, W / 2, cy, t, st, anchor="c", dy=30, from_scale=0.92)
    return g.safe(c)


def main():
    n = int(round(DURATION * FPS))
    outs = []
    for name in ("subs_roadmap_green_uz.mp4", "subs_roadmap_full_green_uz.mp4"):
        outs.append(subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-s", f"{W}x{H}", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "rgb24",
             "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-movflags", "+faststart", name],
            stdin=subprocess.PIPE))
    bg = Image.new("RGBA", (W, H), GREEN + (255,))
    for i in range(n):
        t = i / FPS
        s = subs_layer(t)
        a = Image.alpha_composite(bg, s)
        outs[0].stdin.write(a.convert("RGB").tobytes())
        b = Image.alpha_composite(bg, rm.frame_rgba(t))
        b.alpha_composite(s)
        outs[1].stdin.write(b.convert("RGB").tobytes())
    for p in outs:
        p.stdin.close()
        p.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
