#!/usr/bin/env python3
"""Etsy listing-video generator for JapanAtlas workbooks.

Builds a ~10 s, silent, 1080x810 (4:3) MP4 in four segments:
  1. 0-2 s  title card (listing main image, slow zoom-in)
  2. 2-5 s  stroke-order animation from KanjiVG path data
            (light-grey completed guide, strokes drawn one by one,
             current stroke in orange, stroke numbers in red)
  3. 5-8 s  real workbook pages with slow zoom + caption chips
  4. 8-10 s end card (PRINTABLE PDF / INSTANT DOWNLOAD / shop name)

Frames are rendered with PIL, then encoded with ffmpeg (H.264, no audio).

Reuse for another product: copy the CONFIG block, change pdf_path,
title_image, pages (1-based page numbers + captions), anim_char and
end-card texts, then run:
    .venv/bin/python make_listing_video.py --config kana   (etc.)
Simplest: edit CONFIGS dict below and pass the key as argv[1].
"""
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import pymupdf
from PIL import Image, ImageDraw, ImageFont
from svgpathtools import parse_path

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)                       # 5-etsy-pdf/
WORKBOOK = os.path.join(ROOT, "workbook")
FONTS = os.path.join(WORKBOOK, "fonts")
KVG_DIR = os.path.join(WORKBOOK, "kanjivg")
FRAMES_DIR = "/tmp/listing_video_frames"

W, H = 1080, 810
FPS = 30

NAVY = (31, 58, 95)        # #1F3A5F
NAVY_HEX = "#1F3A5F"
TEAL = (46, 125, 107)      # #2E7D6B
ORANGE = (245, 166, 35)    # badge orange of the listing images
DARK_ORANGE = (211, 84, 0)  # #D35400 newest-stroke colour in the workbook
NUM_RED = (192, 57, 43)    # #C0392B stroke numbers
GUIDE = (201, 214, 228)    # #C9D6E4 light guide
LIGHT_BG = (242, 246, 250)  # #F2F6FA
GRID = (157, 178, 200)     # #9DB2C8
WHITE = (255, 255, 255)
MUTED_L = (185, 201, 218)

CONFIGS = {
    "kana": dict(
        pdf_path=os.path.join(WORKBOOK, "japanese-kana-workbook-v3.pdf"),
        title_image=os.path.join(ROOT, "listing-images", "main.png"),
        anim_char="あ",
        anim_label="あ  —  “a”",
        anim_heading="Watch the Stroke Order",
        pages=[  # (1-based page number, caption chip)
            (3, "Stroke Order & Tracing"),
            (50, "Hiragana & Katakana Charts"),
            (56, "Katakana Practice Pages"),
            (98, "Reading Quizzes + Answer Key"),
        ],
        end_lines=["PRINTABLE PDF", "INSTANT DOWNLOAD"],
        end_shop="JapanAtlas",
        end_sub="Japanese Learning Workbooks on Etsy",
        out=os.path.join(BASE, "kana-workbook-listing-video.mp4"),
    ),
    "kanji": dict(
        pdf_path=os.path.join(WORKBOOK, "japanese-kanji-n5-workbook-v5.pdf"),
        title_image=os.path.join(ROOT, "listing-images-kanji", "main.png"),
        anim_char="日",
        anim_label="日  —  “sun / day”",
        anim_heading="Watch the Stroke Order",
        pages=[  # (1-based page number, caption chip)
            (21, "Kanji Practice Pages"),       # 時 practice page
            (5, "All 103 Kanji at a Glance"),   # full-list chart
            (112, "Reading & Writing Quizzes"),  # Quiz 3 - Kanji Writing
            (114, "Full Answer Key"),
        ],
        end_lines=["PRINTABLE PDF", "INSTANT DOWNLOAD"],
        end_shop="JapanAtlas",
        end_sub="Japanese Learning Workbooks on Etsy",
        out=os.path.join(BASE, "kanji-workbook-listing-video.mp4"),
    ),
    "kanji_n4": dict(
        pdf_path=os.path.join(WORKBOOK, "japanese-kanji-n4-workbook-v3.pdf"),
        title_image=os.path.join(ROOT, "listing-images-kanji-n4", "main.png"),
        anim_char="字",
        anim_label="字  —  “character / letter”",
        anim_heading="Watch the Stroke Order",
        pages=[  # (1-based page number, caption chip)
            (161, "Kanji Practice Pages"),       # 旅 practice page
            (5, "All 181 Kanji at a Glance"),   # full-list chart
            (194, "Reading & Writing Quizzes"),  # Quiz 4 - Kanji Writing
            (195, "Full Answer Key"),
        ],
        end_lines=["PRINTABLE PDF", "INSTANT DOWNLOAD"],
        end_shop="JapanAtlas",
        end_sub="Japanese Learning Workbooks on Etsy",
        out=os.path.join(BASE, "kanji-n4-workbook-listing-video.mp4"),
    ),
    "vocab": dict(
        pdf_path=os.path.join(WORKBOOK, "japanese-vocab-n5-workbook-v4.2.pdf"),
        title_image=os.path.join(ROOT, "listing-images-vocab", "main.png"),
        # segment 2 is a slow zoom into one word entry instead of a
        # stroke-order animation (vocab pages have no stroke diagrams)
        seg2_mode="zoom",
        zoom_page=83,               # Unit 11 — Nature, Weather & Seasons
        zoom_word="天気",
        zoom_chip="天気  tenki  —  “weather”",
        pages=[  # (1-based page number, caption chip)
            (26, "Themed Word Lists"),   # Unit 4 — Time & Calendar
            (93, "Unit Quizzes"),        # Unit 12 Quiz
            (114, "Review Tests"),       # Review Test — Units 11–15
            (150, "Full Answer Key"),
        ],
        end_lines=["PRINTABLE PDF", "INSTANT DOWNLOAD"],
        end_shop="JapanAtlas",
        end_sub="Japanese Learning Workbooks on Etsy",
        out=os.path.join(BASE, "vocab-workbook-listing-video.mp4"),
    ),
}

SVG_NS = "{http://www.w3.org/2000/svg}"
VIEWBOX = 109.0


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_TITLE = lambda s: font("NotoSansJP-Bold.ttf", s)
F_ROUND = lambda s: font("MPLUSRounded1c-Bold.ttf", s)
F_JP = lambda s: font("NotoSansJP-Bold.ttf", s)


# ---------------------------------------------------------------- KanjiVG
def load_kanjivg(ch):
    """(strokes, numbers) for a character, same loader logic as the
    workbook's make_stroke_order_sample.py. numbers = [(label, x, y)]."""
    stem = format(ord(ch), "05x")
    path = os.path.join(KVG_DIR, stem + ".svg")
    root = ET.parse(path).getroot()
    stroke_group = number_group = None
    for g in root.iter(SVG_NS + "g"):
        gid = g.get("id", "")
        if gid.startswith("kvg:StrokePaths"):
            stroke_group = g
        elif gid.startswith("kvg:StrokeNumbers"):
            number_group = g
    raw = []
    for p in stroke_group.iter(SVG_NS + "path"):
        m = re.search(r"-s(\d+)$", p.get("id", ""))
        raw.append((int(m.group(1)) if m else len(raw) + 1, parse_path(p.get("d"))))
    raw.sort(key=lambda t: t[0])
    numbers = []
    if number_group is not None:
        for t in number_group.iter(SVG_NS + "text"):
            m = re.search(r"matrix\(1 0 0 1 ([\d.]+) ([\d.]+)\)", t.get("transform", ""))
            if m:
                numbers.append((t.text.strip(), float(m.group(1)), float(m.group(2))))
    return [p for _o, p in raw], numbers


def sample_path(path, n=240):
    return [(path.point(t / (n - 1)).real, path.point(t / (n - 1)).imag)
            for t in range(n)]


# ---------------------------------------------------------------- helpers
def zoom_crop(img, scale, cx=0.5, cy=0.5):
    """Crop a centred (cx, cy) window at the given zoom and resize to W x H."""
    w, h = img.size
    cw, ch = w / scale, h / scale
    x0 = min(max(cx * w - cw / 2, 0), w - cw)
    y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)


def ease(t):
    return t * t * (3 - 2 * t)


def rounded_chip(draw, xy, text, fnt, fill, fg=WHITE, pad_x=18, pad_y=9):
    x, y = xy
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    r = (th + pad_y * 2) // 2
    draw.rounded_rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2],
                           radius=r, fill=fill)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=fnt, fill=fg)


# ------------------------------------------------------- segment 2 frames
def stroke_frames(cfg):
    strokes, numbers = load_kanjivg(cfg["anim_char"])
    sampled = [sample_path(p) for p in strokes]
    lengths = [p.length() for p in strokes]
    total_len = sum(lengths)

    box = 520                       # character box side (px)
    bx = (W - box) // 2
    by = 190
    scale = box / VIEWBOX
    lw = max(6, int(3.0 * scale))   # KanjiVG stroke-width 3.0, scaled

    def to_px(pt):
        return (bx + pt[0] * scale, by + pt[1] * scale)

    # timeline: 90 frames total
    total_frames = 90
    lead, tail = 6, 10
    draw_frames = total_frames - lead - tail
    per_stroke = []
    used = 0
    for L in lengths:
        n = max(12, round(draw_frames * L / total_len))
        per_stroke.append(n)
        used += n
    # absorb rounding drift in the longest stroke
    per_stroke[lengths.index(max(lengths))] += draw_frames - used

    # schedule: list of (stroke_idx, frac) per frame
    schedule = []
    for _ in range(lead):
        schedule.append((-1, 0.0))
    for si, n in enumerate(per_stroke):
        for k in range(1, n + 1):
            schedule.append((si, k / n))
    for _ in range(tail):
        schedule.append((len(strokes), 1.0))
    schedule = schedule[:total_frames]
    while len(schedule) < total_frames:
        schedule.append((len(strokes), 1.0))

    f_head = F_TITLE(44)
    f_label = F_JP(40)
    f_num = F_TITLE(30)

    frames = []
    for si, frac in schedule:
        img = Image.new("RGB", (W, H), LIGHT_BG)
        d = ImageDraw.Draw(img)
        # heading + label
        d.text((W / 2, 62), cfg["anim_heading"], font=f_head, fill=NAVY, anchor="ma")
        d.text((W / 2, 122), cfg["anim_label"], font=f_label, fill=TEAL, anchor="ma")
        # box + dashed guide cross
        d.rectangle([bx, by, bx + box, by + box], outline=GRID, width=3)
        for t in range(0, box, 14):
            d.line([bx + box / 2, by + t, bx + box / 2, by + min(t + 7, box)], fill=GUIDE, width=2)
            d.line([bx + t, by + box / 2, bx + min(t + 7, box), by + box / 2], fill=GUIDE, width=2)
        # guide: full character, light
        for pts in sampled:
            d.line([to_px(p) for p in pts], fill=GUIDE, width=lw, joint="curve")
        # completed strokes in navy, current in orange
        for j, pts in enumerate(sampled):
            if si < 0 or j > si:
                break
            if j < si:
                sub, col = pts, NAVY
            else:
                m = max(2, int(len(pts) * frac))
                sub, col = pts[:m], DARK_ORANGE
            d.line([to_px(p) for p in sub], fill=col, width=lw, joint="curve")
            for p in (sub[0], sub[-1]):
                x, y = to_px(p)
                d.ellipse([x - lw / 2, y - lw / 2, x + lw / 2, y + lw / 2], fill=col)
        # stroke numbers for strokes already started
        started = len(strokes) if si >= len(strokes) else max(0, si + (1 if si >= 0 else 0))
        for label, nx, ny in numbers[:started]:
            x, y = bx + nx * scale, by + ny * scale
            d.text((x, y), label, font=f_num, fill=NUM_RED, anchor="mm")
        frames.append(img)
    return frames


# ------------------------------------------- segment 2 (vocab): zoom-in
def zoom_frames(cfg):
    """90 frames: hold wide on a vocab list page, ease-zoom into one word
    entry (headword + furigana + romaji + meaning + example), hold close
    with a caption chip. Window interpolates in log-width space."""
    import math

    doc = pymupdf.open(cfg["pdf_path"])
    page = doc[cfg["zoom_page"] - 1]
    rects = page.search_for(cfg["zoom_word"])
    assert rects, f"zoom word {cfg['zoom_word']} not found on page {cfg['zoom_page']}"
    # headword occurrence: topmost, then leftmost
    r = min(rects, key=lambda q: (round(q.y0), q.x0))
    pw, ph = page.rect.width, page.rect.height

    # target window (points): 4:3, centred on the entry block
    tw = 372.0
    th = tw * H / W
    tcx = min(max(r.x0 + 118, tw / 2), pw - tw / 2)
    tcy = min(max(r.y0 + 48, th / 2), ph - th / 2)

    # start window: full page width, 4:3, centred on the target centre
    sw = pw
    sh = sw * H / W
    scx = pw / 2
    scy = min(max(tcy, sh / 2), ph - sh / 2)

    dpi = 300
    pix = page.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    k = dpi / 72.0

    def crop(cx, cy, w):
        h = w * H / W
        box = [int((cx - w / 2) * k), int((cy - h / 2) * k),
               int((cx + w / 2) * k), int((cy + h / 2) * k)]
        return img.crop(box).resize((W, H), Image.LANCZOS)

    total = 90
    f_chip = F_TITLE(30)
    frames = []
    for i in range(total):
        if i < 14:                       # hold wide, barely perceptible push
            e = 0.0
            w = sw * (1 - 0.02 * i / 13)
            cx, cy = scx, scy
        elif i < 66:                     # main zoom
            e = ease((i - 14) / 51)
            w = math.exp(math.log(sw) + (math.log(tw) - math.log(sw)) * e)
            cx = scx + (tcx - scx) * e
            cy = scy + (tcy - scy) * e
        else:                            # hold close, gentle push-in
            w = tw * (1 - 0.03 * (i - 66) / 23)
            cx, cy = tcx, tcy
        fr = crop(cx, cy, w)
        if i >= 58:
            d = ImageDraw.Draw(fr)
            rounded_chip(d, (36, H - 84), cfg["zoom_chip"], f_chip, TEAL)
        frames.append(fr)
    return frames


# ------------------------------------------------------------------ main
def build(cfg):
    os.makedirs(FRAMES_DIR, exist_ok=True)
    for f in os.listdir(FRAMES_DIR):
        os.remove(os.path.join(FRAMES_DIR, f))
    frames = []

    # --- segment 1: title card, 60 frames, gentle zoom-in
    title = Image.open(cfg["title_image"]).convert("RGB")
    for i in range(60):
        s = 1.00 + 0.05 * ease(i / 59)
        frames.append(zoom_crop(title, s))

    # --- segment 2: stroke animation (kana/kanji) or word zoom (vocab)
    if cfg.get("seg2_mode") == "zoom":
        frames.extend(zoom_frames(cfg))
    else:
        frames.extend(stroke_frames(cfg))

    # --- segment 3: workbook pages, 4 x ~22-23 frames
    doc = pymupdf.open(cfg["pdf_path"])
    page_imgs = []
    for pno, _cap in cfg["pages"]:
        page = doc[pno - 1]
        pix = page.get_pixmap(dpi=170)
        page_imgs.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    seg_frames = 90
    per = seg_frames // len(page_imgs)
    f_chip = F_TITLE(30)
    for pi, img in enumerate(page_imgs):
        # page (portrait) centred on navy, height fitted to canvas
        ph = H
        pw = int(img.width * ph / img.height)
        canvas_base = Image.new("RGB", (W, H), NAVY)
        canvas_base.paste(img.resize((pw, ph), Image.LANCZOS), ((W - pw) // 2, 0))
        n = per if pi < len(page_imgs) - 1 else seg_frames - per * (len(page_imgs) - 1)
        for i in range(n):
            s = 1.00 + 0.06 * ease(i / max(n - 1, 1))
            fr = zoom_crop(canvas_base, s, cy=0.42)
            d = ImageDraw.Draw(fr)
            rounded_chip(d, (36, H - 84), cfg["pages"][pi][1], f_chip, TEAL)
            frames.append(fr)

    # --- segment 4: end card, 60 frames, fade-in from navy
    end = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(end)
    d.rectangle([0, 0, W, 16], fill=TEAL)
    d.rectangle([0, H - 16, W, H], fill=ORANGE)
    y = 205
    for j, line in enumerate(cfg["end_lines"]):
        f = F_ROUND(84 if j == 0 else 64)
        d.text((W / 2, y), line, font=f, fill=WHITE if j == 0 else ORANGE, anchor="ma")
        y += 118 if j == 0 else 96
    d.rectangle([W / 2 - 130, y + 6, W / 2 + 130, y + 12], fill=TEAL)
    d.text((W / 2, y + 42), cfg["end_shop"], font=F_ROUND(58), fill=WHITE, anchor="ma")
    d.text((W / 2, y + 122), cfg["end_sub"], font=F_TITLE(28), fill=MUTED_L, anchor="ma")
    navy = Image.new("RGB", (W, H), NAVY)
    for i in range(60):
        a = ease(min(i / 14, 1.0))
        frames.append(Image.blend(navy, end, a))

    assert len(frames) == 300, f"expected 300 frames, got {len(frames)}"
    for i, fr in enumerate(frames):
        fr.save(os.path.join(FRAMES_DIR, f"f{i:04d}.png"))

    out = cfg["out"]
    cmd = ["ffmpeg", "-y", "-framerate", str(FPS),
           "-i", os.path.join(FRAMES_DIR, "f%04d.png"),
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
           "-movflags", "+faststart", "-an", out]
    subprocess.run(cmd, check=True, capture_output=True)
    print("wrote", out)


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "kana"
    build(CONFIGS[key])
