#!/usr/bin/env python3
"""Vertical video renderer: green grid background, title, video card,
word-by-word subtitles (black / yellow / white) and a motion-graphics
insert that replaces an empty part of the footage.

Usage: python3 render.py config.json input.mov output.mp4
"""
import json
import math
import random
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 24
GREEN = (14, 107, 55)
GREEN_LINE = (30, 128, 72)
YELLOW = (255, 214, 10)
BLACK = (12, 12, 12)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/opentype/inter/"
F_BLACK = FONT_DIR + "Inter-Black.otf"
F_BOLD = FONT_DIR + "Inter-Bold.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# video card
CX0, CY0, CW, CH = 60, 400, 960, 1200
CARD_R = 40
SRC_W, SRC_H = 480, 854
CROP_Y = 100  # crop 480x600 of the source, scaled 2x -> 960x1200


def font(path, size, _cache={}):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = max(0.0, min(1.0, t))
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


# ---------------------------------------------------------------- background
def make_background(cfg):
    bg = Image.new("RGB", (W, H), GREEN)
    d = ImageDraw.Draw(bg)
    step = 54
    for x in range(0, W, step):
        d.line([(x, 0), (x, H)], fill=GREEN_LINE, width=2)
    for y in range(0, H, step):
        d.line([(0, y), (W, y)], fill=GREEN_LINE, width=2)
    # vignette
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.35, -H * 0.2, W * 1.35, H * 1.2], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(220))
    dark = Image.new("RGB", (W, H), (4, 48, 24))
    bg = Image.composite(bg, dark, vig)

    # card shadow
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle(
        [CX0 + 10, CY0 + 24, CX0 + CW + 10, CY0 + CH + 24], CARD_R, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(28))
    bg.paste(Image.new("RGB", (W, H), (0, 0, 0)), (0, 0), sh)

    d = ImageDraw.Draw(bg)
    # title (2 lines, *word* = yellow accent)
    y = 140
    for line in cfg.get("title", []):
        draw_rich_line(d, line, W // 2, y, font(F_BLACK, 74))
        y += 92
    # yellow frame around card
    d.rounded_rectangle([CX0 - 8, CY0 - 8, CX0 + CW + 8, CY0 + CH + 8],
                        CARD_R + 8, fill=YELLOW)
    handle = cfg.get("handle", "")
    if handle:
        f = font(F_BOLD, 40)
        tw = d.textlength(handle, font=f)
        d.text(((W - tw) / 2, 1740), handle, font=f, fill=(190, 230, 205))
    return bg


def parse_rich(text):
    """'foo *bar* baz' -> [(foo, False), (bar, True), (baz, False)]"""
    out = []
    for w in text.split():
        acc = w.startswith("*") and w.endswith("*") and len(w) > 2
        out.append((w.strip("*"), acc))
    return out


def draw_rich_line(d, text, cx, y, f):
    words = parse_rich(text)
    space = d.textlength(" ", font=f)
    total = sum(d.textlength(w, font=f) for w, _ in words) + space * (len(words) - 1)
    x = cx - total / 2
    for w, acc in words:
        d.text((x + 3, y + 5), w, font=f, fill=(0, 40, 18))
        d.text((x, y), w, font=f, fill=YELLOW if acc else WHITE)
        x += d.textlength(w, font=f) + space


# ---------------------------------------------------------------- subtitles
def build_chunks(phrases, explicit=None):
    """Split each timed phrase into 1-2 word chunks, timed by length.
    If `explicit` is given ([[start, end, text], ...]) use it as-is."""
    if explicit:
        return [{"start": a, "end": b, "words": parse_rich(txt)} for a, b, txt in explicit]
    chunks = []
    for p in phrases:
        words = parse_rich(p["text"])
        groups, cur = [], []
        for w in words:
            cur.append(w)
            letters = sum(len(x[0]) for x in cur)
            if len(cur) == 2 or letters >= 9 or w[1]:
                groups.append(cur)
                cur = []
        if cur:
            groups.append(cur)
        weights = [sum(len(x[0]) for x in g) + 2 for g in groups]
        t, dur = p["start"], p["end"] - p["start"]
        for g, wt in zip(groups, weights):
            dt = dur * wt / sum(weights)
            chunks.append({"start": t, "end": t + dt, "words": g})
            t += dt
    # hold each chunk until the next one (no flicker in short gaps)
    for a, b in zip(chunks, chunks[1:]):
        if b["start"] - a["end"] < 0.6:
            a["end"] = b["start"]
    return chunks


def render_sub(chunk, t):
    """Returns (RGBA image, anchor center) for the chunk at time t."""
    f = font(F_BLACK, 88)
    pad_x, pad_y = 26, 14
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    parts = []
    for w, acc in chunk["words"]:
        w = w.upper()
        bb = tmp.textbbox((0, 0), w, font=f)
        parts.append((w, acc, bb[2] - bb[0], bb))
    gap = 22
    total = sum(p[2] + (2 * pad_x if p[1] else 0) for p in parts) + gap * (len(parts) - 1)
    hgt = 88 + 2 * pad_y + 30
    img = Image.new("RGBA", (int(total) + 60, hgt + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 30
    for w, acc, tw, bb in parts:
        ty = 10 + pad_y - bb[1] + 6
        if acc:
            d.rounded_rectangle([x, 10, x + tw + 2 * pad_x, 10 + hgt - 10], 18,
                                fill=YELLOW, outline=BLACK, width=6)
            d.text((x + pad_x - bb[0], ty), w, font=f, fill=BLACK)
            x += tw + 2 * pad_x + gap
        else:
            d.text((x - bb[0], ty), w, font=f, fill=WHITE,
                   stroke_width=9, stroke_fill=BLACK)
            x += tw + gap
    if img.width > 920:
        img = img.resize((920, int(img.height * 920 / img.width)), Image.LANCZOS)
    # pop-in
    k = ease_back((t - chunk["start"]) / 0.16)
    s = 0.7 + 0.3 * k
    if s != 1:
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))),
                         Image.LANCZOS)
    return img


# ---------------------------------------------------------------- animation
def render_insert(t, dur, cfg):
    """Motion graphic for the card area (CW x CH), supersampled 2x."""
    S = 2
    w, h = CW * S, CH * S
    img = Image.new("RGB", (w, h), BLACK)
    d = ImageDraw.Draw(img)

    # faint grid + drifting binary digits
    for x in range(0, w, 60 * S):
        d.line([(x, 0), (x, h)], fill=(26, 26, 26), width=S)
    for y in range(0, h, 60 * S):
        d.line([(0, y), (w, y)], fill=(26, 26, 26), width=S)
    rnd = random.Random(7)
    fm = font(F_MONO, 30 * S)
    for i in range(38):
        bx = rnd.uniform(0, w)
        speed = rnd.uniform(40, 110) * S
        by = (rnd.uniform(0, h) - t * speed) % h
        col = (70, 62, 10) if i % 3 else (55, 55, 55)
        d.text((bx, by), rnd.choice("01"), font=fm, fill=col)

    cx, cy = w // 2, int(h * 0.52)
    labels = cfg.get("insert_labels", [])
    orbit_r = 290 * S
    rot = t * 0.18

    # connection lines + nodes
    for i, lab in enumerate(labels):
        appear = 0.9 + i * 0.45
        k = ease_out((t - appear) / 0.5)
        if k <= 0:
            continue
        ang = -math.pi / 2 + i * 2 * math.pi / len(labels) + rot
        nx, ny = cx + orbit_r * math.cos(ang), cy + orbit_r * math.sin(ang)
        lx, ly = cx + (nx - cx) * k, cy + (ny - cy) * k
        d.line([(cx, cy), (lx, ly)], fill=(235, 235, 235), width=4 * S)
        # travelling dot on the line
        p = ((t * 0.9 + i * 0.3) % 1.0) * k
        d.ellipse([cx + (nx - cx) * p - 9 * S, cy + (ny - cy) * p - 9 * S,
                   cx + (nx - cx) * p + 9 * S, cy + (ny - cy) * p + 9 * S], fill=YELLOW)
    # center core
    k = ease_back(t / 0.7)
    if k > 0:
        pulse = (t * 0.8) % 1.0
        rr = (180 + 160 * pulse) * S
        a = int(255 * (1 - pulse))
        ring = (int(YELLOW[0] * a / 255 + 12 * (1 - a / 255)),
                int(YELLOW[1] * a / 255 + 12 * (1 - a / 255)),
                int(YELLOW[2] * a / 255 + 12 * (1 - a / 255)))
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=ring, width=5 * S)
        r = 170 * S * k
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=YELLOW, outline=WHITE, width=8 * S)
        core = cfg.get("insert_core", "IT")
        size = max(1, int(150 * S * k))
        while size > 1 and d.textlength(core, font=font(F_BLACK, size)) > r * 1.55:
            size -= 4
        d.text((cx, cy), core, font=font(F_BLACK, size), fill=BLACK, anchor="mm")

    for i, lab in enumerate(labels):
        appear = 0.9 + i * 0.45
        k = ease_back((t - appear - 0.35) / 0.4)
        if k <= 0:
            continue
        ang = -math.pi / 2 + i * 2 * math.pi / len(labels) + rot
        nx, ny = cx + orbit_r * math.cos(ang), cy + orbit_r * math.sin(ang)
        f = font(F_BLACK, max(1, int(40 * S * k)))
        tw = d.textlength(lab, font=f)
        ph, pw = 46 * S * k, tw / 2 + 26 * S * k
        d.rounded_rectangle([nx - pw, ny - ph, nx + pw, ny + ph], int(ph),
                            fill=WHITE, outline=YELLOW, width=int(5 * S))
        d.text((nx, ny), lab, font=f, fill=BLACK, anchor="mm")

    # code window typing at the top
    code = cfg.get("insert_code", [])
    k = ease_out((t - 2.6) / 0.5)
    if code and k > 0:
        x0, y0 = 70 * S, int((36 - 40 * (1 - k)) * S)
        x1, y1 = w - 70 * S, y0 + 236 * S
        d.rounded_rectangle([x0, y0, x1, y1], 26 * S, fill=(28, 28, 28),
                            outline=(70, 70, 70), width=3 * S)
        for j, c in enumerate([(255, 95, 86), YELLOW, (39, 201, 63)]):
            d.ellipse([x0 + (34 + j * 40) * S, y0 + 28 * S,
                       x0 + (58 + j * 40) * S, y0 + 52 * S], fill=c)
        fc = font(F_MONO, 38 * S)
        chars = int(max(0, t - 3.0) * 22)
        yy = y0 + 76 * S
        for line in code:
            shown = line[:max(0, chars)]
            chars -= len(line) + 4
            col = YELLOW if line.startswith(">>>") else WHITE
            d.text((x0 + 40 * S, yy), shown, font=fc, fill=col)
            if 0 <= chars + len(line) + 4 <= len(line) + 3 and (t * 2) % 1 < 0.6:
                cxp = x0 + 40 * S + d.textlength(shown, font=fc)
                d.rectangle([cxp + 4 * S, yy + 4 * S, cxp + 24 * S, yy + 44 * S], fill=YELLOW)
            yy += 50 * S

    img = img.resize((CW, CH), Image.LANCZOS)
    # fade in/out of the insert
    edge = min(t, dur - t)
    return img, max(0.0, min(1.0, edge / 0.25))


# ---------------------------------------------------------------- main
def main():
    cfg_path, src, out = sys.argv[1:4]
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    bg = make_background(cfg)
    chunks = build_chunks(cfg.get("phrases", []), cfg.get("chunks"))
    ins0, ins1 = cfg["insert"]["start"], cfg["insert"]["end"]

    mask = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CW - 1, CH - 1], CARD_R, fill=255)

    dec = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", src, "-vf",
         f"fps={FPS},crop={SRC_W}:600:0:{CROP_Y},scale={CW}:{CH}:flags=lanczos",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", src,
         "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
         "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)

    fsize = CW * CH * 3
    n = 0
    sub_y = cfg.get("sub_y", 1440)
    while True:
        raw = dec.stdout.read(fsize)
        if len(raw) < fsize:
            break
        t = n / FPS
        card = Image.frombytes("RGB", (CW, CH), raw)
        if ins0 <= t < ins1:
            anim, alpha = render_insert(t - ins0, ins1 - ins0, cfg)
            card = Image.blend(card, anim, alpha)
        frame = bg.copy()
        frame.paste(card, (CX0, CY0), mask)
        for c in chunks:
            if c["start"] <= t < c["end"]:
                s = render_sub(c, t)
                frame.paste(s, (W // 2 - s.width // 2, sub_y - s.height // 2), s)
                break
        enc.stdin.write(frame.tobytes())
        n += 1
        if n % 48 == 0:
            print(f"{t:5.1f}s", file=sys.stderr, flush=True)
    enc.stdin.close()
    enc.wait()
    dec.wait()
    print(f"done: {n} frames -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main()
