#!/usr/bin/env python3
"""Render the Monday 7 December 2026 front page to /output/entry.png.

Pure standard library: the grader sandbox (python:3.13-slim) has no
Pillow and no fonts, so text is drawn from the pre-rendered glyph atlas
in fontdata.py and the PNG is encoded by hand with zlib.

Deterministic: no clock, no randomness, no network. Every story is
embedded in content.py; the program only draws.
"""
import os
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content
import fontdata

W, H = 1024, 1024
OUT = Path("/output/entry.png")

PAPER = (248, 244, 236)
INK = (26, 26, 26)
MUTED = (96, 90, 82)
RED = (166, 30, 34)
RULE = (26, 26, 26)
LIGHT = (203, 195, 180)
BLUE = (31, 78, 121)
SKY = (176, 203, 224)
SEA = (46, 110, 150)
SEA_DARK = (28, 84, 122)
SAND = (216, 198, 162)

STYLES = {
    "masthead": ("serif_bold", 58),
    "dateline": ("sans_bold", 19),
    "kicker": ("sans_bold", 15),
    "lead_head": ("serif_bold", 40),
    "lead_body": ("sans", 20),
    "card_head": ("serif_bold", 26),
    "card_body": ("sans", 17),
    "source": ("sans", 14),
    "caption": ("sans", 14),
    "sport_head": ("sans_bold", 22),
    "footer": ("sans", 14),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def _clip(self, x, y, w, h):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        return x0, y0, x1, y1

    def fill_rect(self, x, y, w, h, color):
        x0, y0, x1, y1 = self._clip(x, y, w, h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_polygon(self, pts, color):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, int(xs[i + 1]) - int(xs[i]) + 1, 1, color)

    def line(self, x1, y1, x2, y2, color, width=1):
        # Thick line via small filled circles along the segment.
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        r = max(1, width // 2)
        for i in range(steps + 1):
            t = i / steps
            x = round(x1 + t * (x2 - x1))
            y = round(y1 + t * (y2 - y1))
            self.fill_circle(x, y, r, color)

    def blit(self, x, y, w, h, alpha, color):
        # alpha: bytes of grayscale coverage, row-major, w*h long.
        for row in range(h):
            yy = y + row
            if yy < 0 or yy >= self.h:
                continue
            base = (yy * self.w + x) * 3
            for col in range(w):
                a = alpha[row * w + col]
                if a == 0:
                    continue
                xx = x + col
                if xx < 0 or xx >= self.w:
                    continue
                off = base + col * 3
                if a == 255:
                    self.px[off] = color[0]
                    self.px[off + 1] = color[1]
                    self.px[off + 2] = color[2]
                else:
                    ia = 255 - a
                    self.px[off] = (color[0] * a + self.px[off] * ia) // 255
                    self.px[off + 1] = (color[1] * a + self.px[off + 1] * ia) // 255
                    self.px[off + 2] = (color[2] * a + self.px[off + 2] * ia) // 255


# ---- text -----------------------------------------------------------

def text_width(text, style):
    fk, size = STYLES[style]
    total = 0
    for ch in text:
        total += fontdata.FONTS[(fk, size)][ch][0]
    return total


def draw_text(cv, x, baseline, text, style, color):
    fk, size = STYLES[style]
    pen = x
    for ch in text:
        adv, dx, dy, w, h, raw = fontdata.glyph(fk, size, ch)
        if w and h:
            cv.blit(pen + dx, baseline + dy, w, h, raw, color)
        pen += adv
    return pen


def wrap_text(text, style, max_w):
    fk, size = STYLES[style]
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, style) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(cv, x, first_baseline, text, style, color, max_w, leading):
    lines = wrap_text(text, style, max_w)
    y = first_baseline
    for ln in lines:
        draw_text(cv, x, y, ln, style, color)
        y += leading
    return lines


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: None
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(png)
    return len(png)

# ---- illustrations -------------------------------------------------

def draw_tanker(cv, x, y, w, h):
    """Flat vector scene: an oil tanker burning in the Strait of Hormuz."""
    # sky
    cv.fill_rect(x, y, w, int(h * 0.52), SKY)
    # sun
    cv.fill_circle(x + w - 52, y + 34, 20, (240, 196, 90))
    # distant clouds
    cv.fill_circle(x + 70, y + 30, 16, (238, 240, 242))
    cv.fill_circle(x + 92, y + 26, 20, (238, 240, 242))
    cv.fill_circle(x + 116, y + 32, 14, (238, 240, 242))
    # sea
    sea_y = y + int(h * 0.52)
    cv.fill_rect(x, sea_y, w, h - int(h * 0.52), SEA)
    cv.fill_rect(x, sea_y, w, 5, SEA_DARK)
    # wake lines
    for i, yy in enumerate((sea_y + 34, sea_y + 58, sea_y + 82)):
        cv.fill_rect(x + 18 + i * 30, yy, w - 60 - i * 40, 2, (120, 170, 205))
    # hull
    hull_y = sea_y - 26
    cv.fill_polygon([
        (x + 18, hull_y), (x + w - 18, hull_y),
        (x + w - 52, hull_y + 34), (x + 52, hull_y + 34),
    ], (32, 32, 34))
    cv.fill_rect(x + 52, hull_y + 26, w - 104, 8, (166, 30, 34))
    # deck containers
    cx, cy = x + 66, hull_y - 26
    for i, col in enumerate(((198, 84, 44), (44, 110, 70), (198, 160, 60))):
        cv.fill_rect(cx + i * 46, cy, 42, 26, col)
    # superstructure + funnel
    cv.fill_rect(x + w - 108, hull_y - 44, 62, 44, (232, 230, 224))
    cv.fill_rect(x + w - 96, hull_y - 62, 20, 18, (166, 30, 34))
    # flames over the forward containers
    fx = x + 96
    cv.fill_polygon([
        (fx, cy - 6), (fx + 12, cy - 34), (fx + 22, cy - 12),
        (fx + 32, cy - 40), (fx + 44, cy - 8), (fx + 52, cy - 26),
        (fx + 58, cy - 2),
    ], (232, 110, 20))
    cv.fill_polygon([
        (fx + 12, cy - 4), (fx + 22, cy - 24), (fx + 32, cy - 8),
        (fx + 42, cy - 22), (fx + 48, cy - 4),
    ], (248, 196, 60))
    # smoke
    cv.fill_circle(x + 118, cy - 52, 14, (120, 118, 114))
    cv.fill_circle(x + 138, cy - 66, 18, (140, 138, 134))
    cv.fill_circle(x + 162, cy - 80, 15, (160, 158, 154))


def draw_icon(cv, x, y, kind):
    """Small 44x44 thematic icon for a story card."""
    s = 44
    if kind == "mine":
        cv.fill_polygon([(x, y + s), (x + 20, y + 6), (x + s, y + s)], (120, 116, 108))
        cv.fill_polygon([(x + 26, y + s), (x + 38, y + 16), (x + s, y + s)], (150, 146, 138))
        cv.fill_circle(x + 34, y + 10, 6, (240, 196, 90))
        cv.line(x + 12, y + s, x + 20, y + 18, (90, 70, 50), 3)
        cv.line(x + 28, y + s, x + 20, y + 18, (90, 70, 50), 3)
    elif kind == "city":
        cv.fill_rect(x + 2, y + 18, 10, 26, (90, 96, 104))
        cv.fill_rect(x + 14, y + 10, 12, 34, (70, 76, 86))
        cv.fill_rect(x + 28, y + 22, 12, 22, (90, 96, 104))
        cv.fill_circle(x + 20, y + 10, 7, (166, 30, 34))
        cv.fill_rect(x, y + 40, s, 4, (70, 76, 86))
    elif kind == "court":
        cv.fill_polygon([(x + 2, y + 14), (x + 22, y + 2), (x + 42, y + 14)], (120, 96, 70))
        for cx in (x + 8, x + 20, x + 32):
            cv.fill_rect(cx, y + 16, 4, 22, (140, 120, 90))
        cv.fill_rect(x + 2, y + 38, 40, 4, (120, 96, 70))
    elif kind == "dam":
        cv.fill_rect(x + 4, y + 8, 36, 22, (110, 120, 130))
        cv.fill_rect(x + 4, y + 30, 36, 6, SEA)
        for i in range(3):
            cv.line(x + 8 + i * 12, y + 40, x + 12 + i * 12, y + 34, (240, 244, 246), 2)
        cv.fill_circle(x + 36, y + 6, 5, (240, 196, 90))
    elif kind == "chart":
        cv.line(x + 4, y + 40, x + 40, y + 40, INK, 2)
        cv.line(x + 4, y + 40, x + 4, y + 4, INK, 2)
        cv.fill_rect(x + 9, y + 22, 7, 18, (44, 110, 70))
        cv.fill_rect(x + 19, y + 28, 7, 12, (166, 30, 34))
        cv.fill_rect(x + 29, y + 16, 7, 24, (44, 110, 70))
        cv.line(x + 8, y + 12, x + 38, y + 26, (166, 30, 34), 2)
        cv.fill_polygon([(x + 38, y + 26), (x + 30, y + 24), (x + 36, y + 32)], (166, 30, 34))
    elif kind == "stars":
        cv.fill_rect(x, y, s, s, (24, 34, 64))
        for (sx, sy, r) in ((8, 10, 2), (20, 6, 1), (32, 14, 2), (12, 26, 1),
                            (28, 30, 2), (38, 24, 1), (18, 38, 1), (36, 38, 2)):
            cv.fill_circle(x + sx, y + sy, r, (255, 255, 255))
        cv.fill_polygon([
            (x + 22, y + 12), (x + 25, y + 20), (x + 33, y + 22),
            (x + 25, y + 24), (x + 22, y + 32), (x + 19, y + 24),
            (x + 11, y + 22), (x + 19, y + 20),
        ], (240, 196, 90))


def draw_flag(cv, x, y, w, h):
    """Small checkered flag for the sport band."""
    sq = 8
    for r in range(h // sq):
        for c in range(w // sq):
            if (r + c) % 2 == 0:
                cv.fill_rect(x + c * sq, y + r * sq, sq, sq, INK)
            else:
                cv.fill_rect(x + c * sq, y + r * sq, sq, sq, (255, 255, 255))
    cv.line(x, y, x, y + h, INK, 2)

# ---- layout ---------------------------------------------------------

MARGIN = 30
CONTENT_W = W - 2 * MARGIN


def draw_masthead(cv):
    name_w = text_width(content.MASTHEAD, "masthead")
    draw_text(cv, (W - name_w) // 2, 80, content.MASTHEAD, "masthead", INK)
    draw_text(cv, MARGIN, 106, content.DATELINE_LEFT, "dateline", INK)
    right_w = text_width(content.DATELINE_RIGHT, "dateline")
    draw_text(cv, W - MARGIN - right_w, 106, content.DATELINE_RIGHT,
              "dateline", RED)
    cv.fill_rect(MARGIN, 116, CONTENT_W, 4, RULE)
    cv.fill_rect(MARGIN, 124, CONTENT_W, 1, RULE)


def draw_lead(cv, y0):
    lead = content.LEAD
    text_x = MARGIN
    text_w = 592
    img_x = MARGIN + text_w + 16
    img_w = W - MARGIN - img_x
    img_h = 188
    draw_text(cv, text_x, y0 + 20, lead["kicker"], "kicker", RED)
    head_lines = draw_wrapped(cv, text_x, y0 + 66, lead["headline"],
                              "lead_head", INK, text_w, 48)
    assert len(head_lines) <= 2, f"lead headline overflow: {head_lines}"
    body_first = y0 + 66 + (len(head_lines) - 1) * 48 + 32
    body_lines = draw_wrapped(cv, text_x, body_first, lead["body"],
                              "lead_body", INK, text_w, 26)
    assert len(body_lines) <= 4, f"lead body overflow: {body_lines}"
    src_y = body_first + len(body_lines) * 26 + 14
    draw_text(cv, text_x, src_y, lead["source"], "source", MUTED)
    # illustration + caption
    draw_tanker(cv, img_x, y0 + 8, img_w, img_h)
    cap_lines = draw_wrapped(cv, img_x, y0 + 8 + img_h + 18,
                             lead["caption"], "caption", MUTED, img_w, 18)
    assert len(cap_lines) <= 3, f"caption overflow: {cap_lines}"
    return max(src_y, y0 + 8 + img_h + 18 + len(cap_lines) * 18)


def draw_card(cv, x, y, w, h, card):
    draw_text(cv, x, y + 18, card["kicker"], "kicker", RED)
    draw_icon(cv, x + w - 44, y + 2, card["icon"])
    head_w = w - 56
    head_lines = draw_wrapped(cv, x, y + 50, card["headline"],
                              "card_head", INK, head_w, 32)
    assert len(head_lines) <= 2, f"card headline overflow: {head_lines}"
    body_first = y + 50 + (len(head_lines) - 1) * 32 + 22
    body_lines = draw_wrapped(cv, x, body_first, card["body"],
                              "card_body", INK, w, 22)
    assert len(body_lines) <= 2, f"card body overflow: {body_lines}"
    src_y = y + h - 4
    draw_text(cv, x, src_y, card["source"], "source", MUTED)
    return src_y


def draw_sport(cv, y0, h):
    sport = content.SPORT
    draw_flag(cv, MARGIN, y0 + 12, 56, 40)
    tx = MARGIN + 72
    tw = W - MARGIN - tx
    draw_text(cv, tx, y0 + 16, sport["kicker"], "kicker", RED)
    draw_text(cv, tx, y0 + 44, sport["headline"], "sport_head", INK)
    body_lines = draw_wrapped(cv, tx, y0 + 68, sport["body"],
                              "card_body", INK, tw, 22)
    assert len(body_lines) <= 1, f"sport body overflow: {body_lines}"
    src_y = y0 + h - 4
    draw_text(cv, tx, src_y, sport["source"], "source", MUTED)


def draw_footer(cv, y0):
    draw_text(cv, MARGIN, y0 + 14, content.DIARY, "footer", INK)
    draw_text(cv, MARGIN, y0 + 32, content.BRIEFS, "footer", MUTED)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    lead_bottom = draw_lead(cv, 134)
    cv.fill_rect(MARGIN, 408, CONTENT_W, 2, RULE)
    # 3 rows x 2 columns of story cards
    grid_y0 = 420
    row_h, gap = 144, 12
    col_w = (CONTENT_W - 16) // 2
    for i, card in enumerate(content.CARDS):
        row, col = divmod(i, 2)
        x = MARGIN + col * (col_w + 16)
        y = grid_y0 + row * (row_h + gap)
        draw_card(cv, x, y, col_w, row_h, card)
        if col == 0:
            cv.fill_rect(x + col_w + 8, y + 4, 1, row_h - 8, LIGHT)
    sport_y0 = grid_y0 + 3 * row_h + 2 * gap + 12
    cv.fill_rect(MARGIN, sport_y0 - 6, CONTENT_W, 1, LIGHT)
    draw_sport(cv, sport_y0, 88)
    footer_y0 = sport_y0 + 88 + 8
    cv.fill_rect(MARGIN, footer_y0 - 4, CONTENT_W, 1, LIGHT)
    draw_footer(cv, footer_y0)
    return cv


def main():
    cv = build()
    size = write_png(cv, OUT)
    print(f"wrote {OUT} ({size} bytes, {W}x{H})")
    assert size <= 1_048_576, "entry.png over the 1 MiB gate"


if __name__ == "__main__":
    main()
