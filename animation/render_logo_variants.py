"""Варианты зацикленного водяного знака LOGTECH (белый, IT-стиль).

  python3 render_logo_variants.py logo.png wave|terminal|data [alpha]
  wave     — по логотипу плавно бежит волна, в которой он рассыпается на точки (цикл 4 с)
  terminal — LT стоит, «LOGTECH» печатается с курсором, стирается и печатается снова (цикл 6 с)
  data     — логотип собирается из пикселей, держится, разлетается вверх потоком (цикл 6 с)
"""
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE, SS = 800, 2            # рисуем в 2× и уменьшаем — сглаженное, плавное движение
FPS = 60
GREEN = (0, 255, 0)
LOGO_H = 440


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def load_mask(path, size):
    a = Image.open(path).convert("RGBA").split()[3].crop((270, 222, 756, 720))
    h = LOGO_H * size // SIZE
    a = a.resize((int(a.width * h / a.height), h), Image.LANCZOS)
    m = Image.new("L", (size, size), 0)
    m.paste(a, ((size - a.width) // 2, (size - a.height) // 2))
    return m


def cells(mask, step):
    """Центры ячеек сетки, попадающих в логотип."""
    arr = np.asarray(mask, dtype=np.float32) / 255
    out = []
    for y in range(0, mask.height, step):
        for x in range(0, mask.width, step):
            if arr[y:y + step, x:x + step].mean() > 0.35:
                out.append((x + step / 2, y + step / 2))
    return out


# ------------------------------------------------------------------ 1. волна
def make_wave(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 12 * SS
    cs = cells(mask, step)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    diag = (xx * 0.75 + yy * 0.45) / S                      # направление волны

    def bump(v):                                            # мягкий горб 0..1..0
        return np.clip(np.sin(np.clip(v, 0, 1) * math.pi), 0, 1) ** 1.5

    def frame(t):
        ph = (t / 4.0) % 1.0
        fld = bump((ph * 1.6 - diag + 0.2) % 1.6 / 0.55)    # периодичная волна, без шва
        dots = Image.new("L", (S, S), 0)
        d = ImageDraw.Draw(dots)
        for cx, cy in cs:
            b = float(fld[int(cy), int(cx)])
            if b > 0.02:
                r = step * (0.62 - 0.42 * b)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        dt = np.asarray(dots, dtype=np.float32) / 255
        a = m * (1 - fld) + dt * fld
        return a
    return frame, 4.0


# ------------------------------------------------------------------ 2. терминал
def make_terminal(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    rows = np.where(m.max(axis=1) > 0.2)[0]
    # строка текста — нижний блок логотипа
    gaps = np.where(np.diff(rows) > 5 * SS)[0]
    ty0 = rows[gaps[-1] + 1]
    ty1 = rows[-1]
    cols = np.where(m[ty0:ty1 + 1].max(axis=0) > 0.2)[0]
    # границы букв по пустым столбцам
    letters, start = [], cols[0]
    for a, b in zip(cols[:-1], cols[1:]):
        if b - a > 3 * SS:
            letters.append((start, a)); start = b
    letters.append((start, cols[-1]))
    n = len(letters)
    LOOP = 6.0
    t_type0, t_type1, t_erase0, t_erase1 = 0.5, 2.3, 4.7, 5.3
    ch = ty1 - ty0

    def frame(t):
        tt = t % LOOP
        if tt < t_type0:
            k = 0.0
        elif tt < t_type1:
            k = (tt - t_type0) / (t_type1 - t_type0) * n
        elif tt < t_erase0:
            k = n
        elif tt < t_erase1:
            k = n * (1 - ease_io((tt - t_erase0) / (t_erase1 - t_erase0)))
        else:
            k = 0.0
        shown = int(math.floor(k + 1e-6))
        a = m.copy()
        x_cur = letters[0][0]
        if shown < n:
            cut = letters[shown][0] - 2 * SS if shown > 0 else letters[0][0]
            a[ty0 - 4 * SS:ty1 + 4 * SS, cut:] = 0
            x_cur = letters[shown][0] if shown > 0 else letters[0][0]
            if shown > 0:
                x_cur = letters[shown - 1][1] + 8 * SS
        else:
            x_cur = letters[-1][1] + 10 * SS
        # курсор: мигает, пока не печатает; плавно двигается
        typing = t_type0 <= tt < t_type1 or t_erase0 <= tt < t_erase1
        blink = 1.0 if typing else (0.5 + 0.5 * math.cos(tt * math.tau * 1.2)) ** 2
        img = Image.fromarray((a * 255).astype(np.uint8))
        if blink > 0.05:
            cur = Image.new("L", (S, S), 0)
            ImageDraw.Draw(cur).rectangle([x_cur, ty0 - 2 * SS, x_cur + int(ch * 0.55), ty1 + 2 * SS],
                                          fill=int(255 * blink))
            img = Image.fromarray(np.maximum(np.asarray(img), np.asarray(cur)))
        return np.asarray(img, dtype=np.float32) / 255
    return frame, LOOP


# ------------------------------------------------------------------ 3. сборка из данных
def make_data(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 9 * SS
    cs = cells(mask, step)
    rnd = random.Random(7)
    parts = []
    for cx, cy in cs:
        ang = rnd.uniform(0, math.tau)
        dist = rnd.uniform(140, 420) * SS
        sx, sy = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist * 0.7
        ex, ey = cx + rnd.uniform(-30, 80) * SS, cy - rnd.uniform(220, 520) * SS   # улёт вверх
        delay_in = (cx / S) * 0.55 + rnd.uniform(0, 0.15)
        delay_out = (1 - cy / S) * 0.35 + rnd.uniform(0, 0.2)
        parts.append((cx, cy, sx, sy, ex, ey, delay_in, delay_out))
    LOOP = 6.0
    IN0, IN_D, HOLD1, OUT_D = 0.1, 1.0, 4.0, 1.1

    def frame(t):
        tt = t % LOOP
        img = Image.new("L", (S, S), 0)
        d = ImageDraw.Draw(img)
        solid = 0.0
        if IN0 + IN_D + 0.7 <= tt < HOLD1:
            solid = smooth((tt - (IN0 + IN_D + 0.7)) / 0.25) * (1 - smooth((tt - (HOLD1 - 0.25)) / 0.25))
        for cx, cy, sx, sy, ex, ey, di, do in parts:
            if tt < HOLD1:
                p = ease_io((tt - IN0 - di) / IN_D)
                if p <= 0:
                    continue
                x, y = sx + (cx - sx) * p, sy + (cy - sy) * p
                r = step * 0.5 * (0.35 + 0.65 * p)
            else:
                q = ease_io((tt - HOLD1 - do) / OUT_D)
                if q >= 1:
                    continue
                x, y = cx + (ex - cx) * q, cy + (ey - cy) * q
                r = step * 0.5 * (1 - q)
            if r > 0.5:
                d.rectangle([x - r * 0.85, y - r * 0.85, x + r * 0.85, y + r * 0.85], fill=255)
        a = np.asarray(img, dtype=np.float32) / 255
        if solid > 0:
            a = a * (1 - solid) + m * solid
        return a
    return frame, LOOP


# ------------------------------------------------------------------ общие помощники
def particles(mask, step, seed=7):
    rnd = random.Random(seed)
    return [(cx, cy, rnd.random(), rnd.random(), rnd.random()) for cx, cy in cells(mask, step)]


def draw_squares(S, pts, step):
    img = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(img)
    for x, y, r in pts:
        if r > 0.5:
            d.rectangle([x - r, y - r, x + r, y + r], fill=255)
    return np.asarray(img, dtype=np.float32) / 255


# ------------------------------------------------------------------ 4. цифровой дождь
def make_rain(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 9 * SS
    ps = particles(mask, step, 3)
    LOOP, HOLD1 = 6.0, 4.2

    def frame(t):
        tt = t % LOOP
        pts = []
        for cx, cy, r1, r2, r3 in ps:
            if tt < HOLD1:
                di = 0.1 + (cx / S) * 0.5 + r1 * 0.5            # волна падения слева направо
                p = (tt - di) / 0.8
                if p <= 0:
                    continue
                p = min(p, 1.0)
                e = 1 - (1 - p) ** 3
                y = cy - (300 + 500 * r2) * SS * (1 - e)
                pts.append((cx, y, step * 0.42 * (0.4 + 0.6 * e)))
            else:
                do = (1 - cx / S) * 0.25 + r3 * 0.45
                q = (tt - HOLD1 - do) / 0.9
                if q >= 1:
                    continue
                q = max(q, 0.0)
                e = q ** 2.2
                pts.append((cx, cy + (250 + 450 * r2) * SS * e, step * 0.42 * (1 - q)))
        a = draw_squares(S, pts, step)
        solid = smooth((tt - 1.75) / 0.3) * (1 - smooth((tt - (HOLD1 - 0.1)) / 0.15))
        return a * (1 - solid) + m * solid
    return frame, LOOP


# ------------------------------------------------------------------ 5. радиальная волна
def make_ripple(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 12 * SS
    cs = cells(mask, step)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    cy0, cx0 = np.argwhere(m > 0.5).mean(axis=0)
    dist = np.hypot(xx - cx0, yy - cy0) / (S * 0.42)

    def frame(t):
        ph = (t / 4.0) % 1.0
        v = (dist - ph) % 1.0                                   # кольца расходятся из центра
        fld = np.clip(np.sin(np.clip(v / 0.32, 0, 1) * math.pi), 0, 1) ** 1.5
        dots = Image.new("L", (S, S), 0)
        d = ImageDraw.Draw(dots)
        for cx, cy in cs:
            b = float(fld[int(cy), int(cx)])
            if b > 0.02:
                r = step * (0.62 - 0.42 * b)
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        dt = np.asarray(dots, dtype=np.float32) / 255
        return m * (1 - fld) + dt * fld
    return frame, 4.0


# ------------------------------------------------------------------ 6. мерцание пикселей
def make_twinkle(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 12 * SS
    ps = particles(mask, step, 11)
    LOOP = 4.0

    def frame(t):
        ph = (t / LOOP) % 1.0
        field = Image.new("L", (S, S), 0)
        fd = ImageDraw.Draw(field)
        dots = Image.new("L", (S, S), 0)
        dd = ImageDraw.Draw(dots)
        for cx, cy, r1, r2, _ in ps:
            k = 1 + int(r2 * 2)                                   # 1–2 вспышки за цикл, шов не виден
            v = (ph * k + r1) % 1.0
            b = math.sin(min(v / 0.28, 1) * math.pi) ** 2 if v < 0.28 else 0.0
            if b > 0.02:
                h = step / 2
                fd.rectangle([cx - h, cy - h, cx + h, cy + h], fill=int(255 * b))
                r = step * (0.6 - 0.4 * b)
                dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        f = np.asarray(field, dtype=np.float32) / 255
        dt = np.asarray(dots, dtype=np.float32) / 255
        return m * (1 - f) + dt * f
    return frame, LOOP


# ------------------------------------------------------------------ 7. телепорт (спираль)
def make_swirl(path):
    S = SIZE * SS
    mask = load_mask(path, S)
    m = np.asarray(mask, dtype=np.float32) / 255
    step = 9 * SS
    ps = particles(mask, step, 5)
    cy0, cx0 = np.argwhere(m > 0.5).mean(axis=0)
    LOOP, OUT0, MID, IN1 = 6.0, 4.4, 5.2, 6.0

    def pos(cx, cy, s, r1):
        dx, dy = cx - cx0, cy - cy0
        a0, rad = math.atan2(dy, dx), math.hypot(dx, dy)
        a = a0 + s * (2.2 + r1)                                    # закрутка
        rr = rad * (1 + 0.9 * s) + s * 60 * SS
        return cx0 + rr * math.cos(a), cy0 + rr * math.sin(a) * 0.8

    def frame(t):
        tt = t % LOOP
        if tt < OUT0:
            return m
        if tt < MID:
            s = ease_io((tt - OUT0) / (MID - OUT0))
        else:
            s = 1 - ease_io((tt - MID) / (IN1 - MID))
        pts = []
        for cx, cy, r1, _, _ in ps:
            ss = min(1.0, s * (1 + 0.4 * r1))
            x, y = pos(cx, cy, ss, r1)
            pts.append((x, y, step * 0.42 * (1 - 0.5 * ss)))
        a = draw_squares(S, pts, step)
        solid = 1 - smooth(s / 0.15)
        return a * (1 - solid) + m * solid
    return frame, LOOP


VARIANTS = {"wave": make_wave, "terminal": make_terminal, "data": make_data, "rain": make_rain,
            "ripple": make_ripple, "twinkle": make_twinkle, "swirl": make_swirl}


def main():
    path, kind = sys.argv[1], sys.argv[2]
    want_alpha = len(sys.argv) > 3
    frame, loop = VARIANTS[kind](path)
    bg_name = os.environ.get("LOGO_BG", "green")
    n = int(round(loop * FPS))
    common = ["ffmpeg", "-v", "error", "-y", "-s", f"{SIZE}x{SIZE}", "-r", str(FPS), "-f", "rawvideo"]
    green = subprocess.Popen(common + ["-pix_fmt", "rgb24", "-i", "-", "-c:v", "libx264", "-crf", "14",
                                       "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                                       f"logo_{kind}_{bg_name}.mp4"], stdin=subprocess.PIPE)
    alpha = None
    if want_alpha:
        alpha = subprocess.Popen(common + ["-pix_fmt", "rgba", "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
                                           "-pix_fmt", "yuva444p10le", f"logo_{kind}_alpha.mov"],
                                 stdin=subprocess.PIPE)
    gr = np.array({"green": GREEN, "black": (0, 0, 0)}[bg_name], dtype=np.float32)
    for i in range(n):
        a = frame(i / FPS)
        a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((SIZE, SIZE), Image.LANCZOS),
                       dtype=np.float32) / 255
        rgb = gr * (1 - a[..., None]) + 255 * a[..., None]
        green.stdin.write(rgb.astype(np.uint8).tobytes())
        if alpha:
            rgba = np.dstack([np.full_like(a, 255), np.full_like(a, 255), np.full_like(a, 255), a * 255])
            alpha.stdin.write(rgba.astype(np.uint8).tobytes())
    for p in (green, alpha):
        if p:
            p.stdin.close()
            p.wait()
    print("done", kind, n)


if __name__ == "__main__":
    main()
