"""
Generates simple, clean placeholder product images for demo/seed data.

Each category gets a consistent accent color. The placeholder shows the
category name as a small label and the product name as the main text,
wrapped to fit, on a soft gradient-free flat background. No external
assets or network calls required.
"""

import io
import textwrap

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 600, 450

_FONT_CANDIDATES_BOLD = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
_FONT_CANDIDATES_REGULAR = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(candidates, size):
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    return ImageFont.load_default()


def _hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


def _lighten(rgb, factor=0.82):
    return tuple(int(c + (255 - c) * factor) for c in rgb)


def _darken(rgb, factor=0.25):
    return tuple(int(c * (1 - factor)) for c in rgb)


def generate_placeholder(product_name, category_name, accent_hex):
    """
    Returns raw PNG bytes for a placeholder image representing a product.
    """
    accent = _hex_to_rgb(accent_hex)
    background = _lighten(accent, factor=0.88)
    text_color = _darken(accent, factor=0.35)

    img = Image.new("RGB", (WIDTH, HEIGHT), background)
    draw = ImageDraw.Draw(img)

    # Accent block at the top to give the card some visual structure.
    draw.rectangle([0, 0, WIDTH, 14], fill=accent)

    # Centered circular badge as a simple, neutral "product" motif.
    badge_radius = 70
    cx, cy = WIDTH // 2, 150
    draw.ellipse(
        [cx - badge_radius, cy - badge_radius, cx + badge_radius, cy + badge_radius],
        fill=accent,
    )

    initials = "".join(word[0] for word in product_name.split()[:2]).upper()
    initials_font = _load_font(_FONT_CANDIDATES_BOLD, 52)
    bbox = draw.textbbox((0, 0), initials, font=initials_font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2, cy - th / 2 - bbox[1]), initials, font=initials_font, fill="white")

    # Category label.
    category_font = _load_font(_FONT_CANDIDATES_REGULAR, 20)
    cat_text = category_name.upper()
    bbox = draw.textbbox((0, 0), cat_text, font=category_font)
    tw = bbox[2] - bbox[0]
    draw.text((WIDTH / 2 - tw / 2, 250), cat_text, font=category_font, fill=accent)

    # Product name, wrapped across up to 3 lines.
    name_font = _load_font(_FONT_CANDIDATES_BOLD, 28)
    wrapped = textwrap.wrap(product_name, width=22)[:3]
    y = 290
    for line in wrapped:
        bbox = draw.textbbox((0, 0), line, font=name_font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        draw.text((WIDTH / 2 - tw / 2, y), line, font=name_font, fill=text_color)
        y += th + 12

    buffer = io.BytesIO()
    img.save(buffer, format="PNG", optimize=True)
    return buffer.getvalue()
