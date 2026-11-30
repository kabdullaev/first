"""Анимированные субтитры на зелёном фоне (хромакей) в чёрно-жёлто-белой гамме.

Запуск:  python3 render.py [out.mp4]
Текст и тайминги — в списке SEGMENTS ниже, их можно поправить и перерендерить.
"""
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 60
DURATION = 8.384
GREEN = (0, 255, 0)
YELLOW = (255, 212, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
CENTER_Y = 1260          # вертикальная позиция субтитров (ниже лица)
MAX_LINE_W = 940

# (начало, конец, тип, [(слово, время появления), ...])
# тип "words" — пословные белые субтитры с жёлтым активным словом
# тип "box"   — акцентная жёлтая плашка с чёрным текстом
SEGMENTS = [
    (0.00, 0.98, "words", [("ВЫ", 0.00), ("ДУМАЕТЕ,", 0.30)]),
    (0.98, 2.55, "words", [("ЧТО", 1.00), ("Я", 1.12), ("СЕГОДНЯ", 1.20),
                           ("В", 1.30), ("ТЕЛЕФОНЕ", 1.40), ("ИГРАЮ?", 1.88)]),
    (2.60, 4.00, "words", [("ДЛЯ", 2.70), ("ВАС", 3.20), ("ЕСТЬ", 3.60)]),
    (4.00, 5.10, "box", [("LOGIX", 4.00), ("ACADEMY", 4.30)]),
    (5.10, 6.20, "box", [("РОБОТОТЕХНИКА", 5.12)]),
    (6.20, DURATION + 1, "box", [("И", 6.20), ("IT-КУРСЫ!", 6.40)]),
]


def ease_out_back(x, k=2.2):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


_cache = {}


def word_sprite(text, size, fill):
    """Белое/жёлтое слово с толстой чёрной обводкой и жёсткой чёрной тенью."""
    key = (text, size, fill)
    if key in _cache:
        return _cache[key]
    font = ImageFont.truetype(FONT, size)
    sw, sh_off = max(8, size // 9), max(6, size // 12)
    l, t, r, b = font.getbbox(text, stroke_width=sw)
    im = Image.new("RGBA", (r - l + sh_off + 4, b - t + sh_off + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((-l + sh_off, -t + sh_off), text, font=font, fill=BLACK, stroke_width=sw, stroke_fill=BLACK)
    d.text((-l, -t), text, font=font, fill=fill, stroke_width=sw, stroke_fill=BLACK)
    _cache[key] = im
    return im


def box_sprite(text, size):
    """Жёлтая плашка с чёрной рамкой, чёрной тенью-блоком и чёрным текстом."""
    key = ("box", text, size)
    if key in _cache:
        return _cache[key]
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)
    px, py, border, shadow = size // 3, size // 4, max(6, size // 14), max(12, size // 7)
    bw, bh = r - l + 2 * px, b - t + 2 * py
    im = Image.new("RGBA", (bw + shadow, bh + shadow), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([shadow, shadow, bw + shadow - 1, bh + shadow - 1], fill=BLACK)
    d.rectangle([0, 0, bw - 1, bh - 1], fill=BLACK)
    d.rectangle([border, border, bw - 1 - border, bh - 1 - border], fill=YELLOW)
    d.text((px - l, py - t), text, font=font, fill=BLACK)
    _cache[key] = im
    return im


def hazard_sprite(w, h):
    key = ("hz", w, h)
    if key in _cache:
        return _cache[key]
    im = Image.new("RGBA", (w, h), BLACK + (255,))
    d = ImageDraw.Draw(im)
    step = h
    for x in range(-2 * h, w + 2 * h, 2 * step):
        d.polygon([(x, h), (x + step, h), (x + 2 * step, 0), (x + step, 0)], fill=YELLOW)
    b = max(4, h // 10)
    d.rectangle([0, 0, w - 1, b - 1], fill=BLACK)
    d.rectangle([0, h - b, w - 1, h - 1], fill=BLACK)
    _cache[key] = im
    return im


def paste_scaled(canvas, sprite, cx, cy, scale, rot=0.0):
    if scale <= 0.02:
        return
    w, h = sprite.size
    im = sprite.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    canvas.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def fit_size(texts, base, maker, limit):
    size = base
    while size > 40 and max(maker(tx, size).width for tx in texts) > limit:
        size -= 4
    return size


def layout_words(words, size):
    """Раскладывает слова по строкам, возвращает [(слово, t0, cx, cy)]."""
    space = int(size * 0.28)
    lines, cur, cur_w = [], [], 0
    for wd, t0 in words:
        w = word_sprite(wd, size, WHITE).width
        add = w if not cur else space + w
        if cur and cur_w + add > MAX_LINE_W:
            lines.append((cur, cur_w))
            cur, cur_w = [], 0
            add = w
        cur.append((wd, t0, w))
        cur_w += add
    lines.append((cur, cur_w))
    lh = int(size * 1.22)
    y0 = CENTER_Y - (len(lines) - 1) * lh / 2
    out = []
    for i, (ln, lw) in enumerate(lines):
        x = W / 2 - lw / 2
        for wd, t0, w in ln:
            out.append((wd, t0, x + w / 2, y0 + i * lh))
            x += w + space
    return out


def draw_burst(d, cx, cy, radius, p, color):
    """Комикс-«вспышка» из лучей при появлении плашки."""
    if p <= 0 or p >= 1:
        return
    for i in range(10):
        a = i * math.tau / 10 + 0.3
        r0 = radius * (0.75 + 0.55 * ease_out(p))
        r1 = r0 + radius * 0.28 * (1 - p)
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a) * 0.55),
                (cx + r1 * math.cos(a), cy + r1 * math.sin(a) * 0.55)],
               fill=color, width=max(2, int(16 * (1 - p))))


def render_segment(canvas, seg, t):
    start, end, kind, words = seg
    out = ease_out((end - t) / 0.08) if t > end - 0.08 else 1.0  # быстрое схлопывание
    d = ImageDraw.Draw(canvas)
    if kind == "words":
        size = fit_size([w for w, _ in words], 128, lambda tx, s: word_sprite(tx, s, WHITE), MAX_LINE_W)
        placed = layout_words(words, size)
        times = [p[1] for p in placed] + [end]
        for i, (wd, t0, cx, cy) in enumerate(placed):
            if t < t0:
                continue
            active = t0 <= t < times[i + 1]
            s = ease_out_back((t - t0) / 0.18) * out
            if active:
                s *= 1.08
            lift = -8 * (1 - ease_out((t - t0) / 0.18)) * 4
            paste_scaled(canvas, word_sprite(wd, size, YELLOW if active else WHITE), cx, cy + lift, s)
        return

    # --- акцентные плашки ---
    texts = [w for w, _ in words]
    size = fit_size(texts, 150, box_sprite, W - 80)
    sprites = [box_sprite(tx, size) for tx in texts]
    gap = int(size * 0.18)
    total_h = sum(s.height for s in sprites) + gap * (len(sprites) - 1)
    y = CENTER_Y - total_h / 2
    tilts = [-3.0, 2.0, -2.0]
    for i, ((wd, t0), sp) in enumerate(zip(words, sprites)):
        cy = y + sp.height / 2
        y += sp.height + gap
        if t < t0:
            continue
        p = (t - t0) / 0.22
        # въезд сбоку + пружинящий масштаб
        side = -1 if i % 2 == 0 else 1
        cx = W / 2 + side * (W * 0.9) * (1 - ease_out(p))
        s = (0.85 + 0.15 * ease_out_back(p)) * out
        pulse = 1 + 0.025 * math.sin((t - t0) * 9) if p >= 1 else 1
        paste_scaled(canvas, sp, cx, cy, s * pulse, tilts[i % 3])
        draw_burst(d, W / 2, cy, sp.width * 0.55, (t - t0 - 0.12) / 0.35, WHITE)
    # чёрно-жёлтая «лента» под плашками
    t_first = words[0][1]
    hp = ease_out((t - t_first - 0.1) / 0.25)
    if hp > 0:
        bar = hazard_sprite(W + 200, 54)
        shift = int(((t - t_first) * 160) % (2 * 54))
        bar_moving = bar.crop((shift, 0, shift + W + 40, 54))
        visible = int(bar_moving.width * hp)
        if visible > 2:
            part = bar_moving.crop((bar_moving.width - visible, 0, bar_moving.width, 54))
            band = Image.new("RGBA", (bar_moving.width, 54), (0, 0, 0, 0))
            band.paste(part, (bar_moving.width - visible, 0))
            paste_scaled(canvas, band, W / 2, CENTER_Y + total_h / 2 + 80, out, 1.5)


def frame(t):
    canvas = Image.new("RGBA", (W, H), GREEN + (255,))
    for seg in SEGMENTS:
        if seg[0] <= t < seg[1]:
            render_segment(canvas, seg, t)
    return canvas.convert("RGB")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "subtitles_green.mp4"
    n = int(round(DURATION * FPS))
    ff = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14",
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE)
    for i in range(n):
        ff.stdin.write(frame(i / FPS).tobytes())
    ff.stdin.close()
    ff.wait()
    print("saved", out, n, "frames")


if __name__ == "__main__":
    main()
