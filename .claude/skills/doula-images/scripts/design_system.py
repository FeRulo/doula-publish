"""Design system constants and Pillow helpers for @ft.duranatalia Instagram carousels."""

import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# ── Canvas ────────────────────────────────────────────────────────────────────
WIDTH = 1080
HEIGHT = 1350

# ── Color palette ─────────────────────────────────────────────────────────────
BG_BEIGE = (245, 237, 216)       # #F5EDD8
BG_WHITE = (250, 250, 247)       # #FAFAF7
TEXT_PRIMARY = (92, 58, 30)      # #5C3A1E  dark terracotta
TEXT_SECONDARY = (139, 99, 64)   # #8B6340  medium brown
ACCENT_GOLD = (200, 164, 90)     # #C8A45A
ACCENT_RUST = (180, 90, 50)      # #B45A32
CARD_BEIGE = (229, 216, 192)     # #E5D8C0
CARD_SAND = (210, 195, 168)      # #D2C3A8
WHITE = (255, 255, 255)

# ── Typography ────────────────────────────────────────────────────────────────
FONT_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/opentype/cantarell/Cantarell-ExtraBold.otf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]
FONT_REGULAR_CANDIDATES = [
    "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/opentype/cantarell/Cantarell-Regular.otf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
]

SIZE_HEADLINE_COVER = 88
SIZE_HEADLINE_BODY = 64
SIZE_BODY = 40
SIZE_SMALL = 32
SIZE_HANDLE = 30


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def get_fonts() -> dict:
    return {
        "headline_cover": _load_font(FONT_BOLD_CANDIDATES, SIZE_HEADLINE_COVER),
        "headline_body":  _load_font(FONT_BOLD_CANDIDATES, SIZE_HEADLINE_BODY),
        "body":           _load_font(FONT_REGULAR_CANDIDATES, SIZE_BODY),
        "small":          _load_font(FONT_REGULAR_CANDIDATES, SIZE_SMALL),
        "handle":         _load_font(FONT_REGULAR_CANDIDATES, SIZE_HANDLE),
    }


# ── Background ────────────────────────────────────────────────────────────────
def draw_background(img: Image.Image, style: str = "beige") -> None:
    color = BG_BEIGE if style == "beige" else BG_WHITE
    img.paste(color, [0, 0, WIDTH, HEIGHT])


# ── Decorative elements ───────────────────────────────────────────────────────
def draw_swirl(draw: ImageDraw.ImageDraw, cx: int, cy: int,
               color: tuple, size: int = 200, seed: int = 0) -> None:
    """Draw an abstract parametric swirl / spiral line."""
    rng = random.Random(seed)
    points = []
    turns = rng.uniform(1.5, 2.5)
    for i in range(120):
        t = i / 119
        angle = t * turns * 2 * math.pi
        r = size * t * 0.9
        jitter_x = rng.uniform(-size * 0.04, size * 0.04)
        jitter_y = rng.uniform(-size * 0.04, size * 0.04)
        x = cx + r * math.cos(angle) + jitter_x
        y = cy + r * math.sin(angle) + jitter_y
        points.append((x, y))
    if len(points) >= 2:
        draw.line(points, fill=color, width=3)


def draw_arc_decoration(draw: ImageDraw.ImageDraw, cx: int, cy: int,
                         color: tuple, radius: int = 150, seed: int = 1) -> None:
    """Draw a thin decorative arc."""
    rng = random.Random(seed)
    start_angle = rng.uniform(0, 90)
    end_angle = start_angle + rng.uniform(120, 220)
    bbox = [cx - radius, cy - radius, cx + radius, cy + radius]
    draw.arc(bbox, start=start_angle, end=end_angle, fill=color, width=2)


def draw_blob(img: Image.Image, cx: int, cy: int,
              color: tuple, radius: int = 120, seed: int = 2, alpha: int = 60) -> None:
    """Draw a soft organic blob shape (polygon with random jitter)."""
    rng = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    n_points = 12
    points = []
    for i in range(n_points):
        angle = (i / n_points) * 2 * math.pi
        r = radius + rng.uniform(-radius * 0.25, radius * 0.25)
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    rgba_color = (*color, alpha)
    draw.polygon(points, fill=rgba_color)
    base = img.convert("RGBA")
    combined = Image.alpha_composite(base, overlay)
    img.paste(combined.convert(img.mode), (0, 0))


def draw_thin_lines_background(draw: ImageDraw.ImageDraw,
                                color: tuple, seed: int = 3) -> None:
    """Draw subtle thin line-art decorations scattered around (like series 2.0)."""
    rng = random.Random(seed)
    for _ in range(8):
        cx = rng.randint(50, WIDTH - 50)
        cy = rng.randint(50, HEIGHT - 50)
        r = rng.randint(30, 90)
        start = rng.uniform(0, 360)
        span = rng.uniform(60, 200)
        draw.arc([cx - r, cy - r, cx + r, cy + r],
                 start=start, end=start + span, fill=color, width=1)


def draw_rounded_card(draw: ImageDraw.ImageDraw, bbox: list,
                       fill: tuple, radius: int = 30) -> None:
    """Draw a rounded-rectangle card."""
    x0, y0, x1, y1 = bbox
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill)


# ── Branding ──────────────────────────────────────────────────────────────────
def draw_handle(draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont) -> None:
    """Draw @ft.duranatalia in the bottom-right corner."""
    text = "@ft.duranatalia"
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = WIDTH - tw - 40
    y = HEIGHT - th - 40
    draw.text((x, y), text, font=font, fill=TEXT_SECONDARY)


# ── Text helpers ──────────────────────────────────────────────────────────────
def wrap_text(text: str, font: ImageFont.FreeTypeFont,
              max_width: int) -> list[str]:
    """Word-wrap text to fit within max_width pixels."""
    words = text.split()
    lines = []
    current = ""
    dummy_img = Image.new("RGB", (1, 1))
    dummy_draw = ImageDraw.Draw(dummy_img)
    for word in words:
        test = (current + " " + word).strip()
        bb = dummy_draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_multiline_centered(draw: ImageDraw.ImageDraw, lines: list[str],
                              font: ImageFont.FreeTypeFont, color: tuple,
                              cx: int, top_y: int, line_spacing: int = 12) -> int:
    """Draw centered multiline text, returns the y position after the last line."""
    y = top_y
    for line in lines:
        bb = draw.textbbox((0, 0), line, font=font)
        tw = bb[2] - bb[0]
        draw.text((cx - tw // 2, y), line, font=font, fill=color)
        y += (bb[3] - bb[1]) + line_spacing
    return y


def draw_bullet_list(draw: ImageDraw.ImageDraw, items: list[str],
                      font: ImageFont.FreeTypeFont, color: tuple,
                      x: int, top_y: int, max_width: int,
                      line_spacing: int = 10, item_spacing: int = 20) -> int:
    """Draw a bullet list, returns y after last item."""
    y = top_y
    for item in items:
        bullet = "• " + item
        lines = wrap_text(bullet, font, max_width)
        for i, line in enumerate(lines):
            indent = x if i == 0 else x + 20
            draw.text((indent, y), line, font=font, fill=color)
            bb = draw.textbbox((0, 0), line, font=font)
            y += (bb[3] - bb[1]) + line_spacing
        y += item_spacing
    return y
