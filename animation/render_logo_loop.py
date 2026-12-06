"""Зацикленный водяной знак LOGTECH на зелёном фоне (и с прозрачностью).

Белый логотип с тонкой чёрной обводкой; раз в цикл по нему проходит жёлтый блик
и вспыхивает искра. Длина цикла 4 с — первый и последний кадр стыкуются без шва.
Запуск: python3 render_logo_loop.py путь/к/logo.png
Выход: logo_loop_green.mp4, logo_loop_alpha.mov
"""
import math
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = 800            # квадратный кадр
FPS = 60
LOOP = 4.0            # секунд
GREEN = (0, 255, 0)
YELLOW = (255, 210, 0)
WHITE = (255, 255, 255)
BLACK = (14, 14, 14)


def load_mask(path):
    a = Image.open(path).convert("RGBA").split()[3]
    a = a.crop((270, 222, 756, 720))            # LT + LOGTECH, без мусорных пикселей ниже
    scale = 600 / a.height
    a = a.resize((int(a.width * scale), 600), Image.LANCZOS)
    m = Image.new("L", (SIZE, SIZE), 0)
    m.paste(a, ((SIZE - a.width) // 2, (SIZE - a.height) // 2))
    return m


def build(mask):
    outline = mask.filter(ImageFilter.MaxFilter(9))             # обводка ~4 px
    return mask, outline


def frame(t, mask, outline):
    ph = (t % LOOP) / LOOP
    # лёгкое «дыхание» масштаба — периодичное, без шва
    s = 1 + 0.015 * math.sin(ph * math.tau)
    im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    black = Image.new("RGBA", (SIZE, SIZE), BLACK + (255,))
    im.paste(black, (0, 0), outline)
    im.paste(Image.new("RGBA", (SIZE, SIZE), WHITE + (255,)), (0, 0), mask)
    # жёлтый блик: диагональная полоса проходит с 0.15 до 0.55 цикла
    sp = (ph - 0.15) / 0.40
    if 0 <= sp <= 1:
        band = Image.new("L", (SIZE, SIZE), 0)
        d = ImageDraw.Draw(band)
        x = -300 + (SIZE + 600) * sp
        d.polygon([(x - 70, SIZE), (x + 70, SIZE), (x + 70 + 400, 0), (x - 70 + 400, 0)], fill=255)
        band = band.filter(ImageFilter.GaussianBlur(18))
        band = ImageChops.multiply(band, mask)
        im.paste(Image.new("RGBA", (SIZE, SIZE), YELLOW + (255,)), (0, 0), band)
    # искра на правом верхнем углу «T» после блика
    kp = (ph - 0.5) / 0.25
    if 0 < kp < 1:
        d = ImageDraw.Draw(im)
        cx, cy = 662, 288
        r = 52 * math.sin(kp * math.pi)
        for ang in (0, math.pi / 2):
            pts = []
            for k in range(4):
                a = ang + k * math.pi / 2
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
                a2 = a + math.pi / 4
                pts.append((cx + r * 0.22 * math.cos(a2), cy + r * 0.22 * math.sin(a2)))
            d.polygon(pts, fill=YELLOW)
    if abs(s - 1) > 1e-4:
        n = int(SIZE * s)
        big = im.resize((n, n), Image.LANCZOS)
        im = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        o = (SIZE - n) // 2
        im.alpha_composite(big, (o, o)) if o >= 0 else im.alpha_composite(big.crop((-o, -o, -o + SIZE, -o + SIZE)))
    return im


def main():
    mask, outline = build(load_mask(sys.argv[1]))
    n = int(LOOP * FPS)
    common = ["ffmpeg", "-v", "error", "-y", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-f", "rawvideo"]
    green = subprocess.Popen(common + ["-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart", "logo_loop_green.mp4"],
                             stdin=subprocess.PIPE)
    alpha = subprocess.Popen(common + ["-pix_fmt", "rgba", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                                       "-pix_fmt", "yuva444p10le", "logo_loop_alpha.mov"], stdin=subprocess.PIPE)
    bg = Image.new("RGBA", (SIZE, SIZE), GREEN + (255,))
    for i in range(n):
        im = frame(i / FPS, mask, outline)
        alpha.stdin.write(im.tobytes())
        green.stdin.write(Image.alpha_composite(bg, im).convert("RGB").tobytes())
    for p in (green, alpha):
        p.stdin.close()
        p.wait()
    print("done", n, "frames")


if __name__ == "__main__":
    main()
