# gui/rendering/theme.py
import os
import pygame

# ==================================================
# Paths
# ==================================================
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "assets")
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")

def asset_path(*parts: str) -> str:
    return os.path.join(ASSETS_DIR, *parts)

# ==================================================
# Font registry + cache
# ==================================================
_FONT_FILES = {
    "display": "Average Sans Regular 400.ttf",
    "pretty": "Haruka-Display.otf",
    # future:
    # "ui": "SomeUIFont.ttf",
    # "mono": "JetBrainsMono.ttf",
}
_font_cache: dict[tuple[str, int], pygame.font.Font] = {}

def get_font(key: str, size: int) -> pygame.font.Font:
    cache_key = (key, size)
    if cache_key in _font_cache:
        return _font_cache[cache_key]

    if key not in _FONT_FILES:
        raise ValueError(f"Font key '{key}' not registered. Available: {list(_FONT_FILES.keys())}")

    font_path = os.path.join(FONTS_DIR, _FONT_FILES[key])
    if not os.path.exists(font_path):
        raise FileNotFoundError(f"Font file not found: {font_path}")

    font = pygame.font.Font(font_path, size)
    _font_cache[cache_key] = font
    return font

def draw_background_cover(screen, image):
    sw, sh = screen.get_size()
    iw, ih = image.get_size()

    scale = max(sw / iw, sh / ih)
    new_size = (int(iw * scale), int(ih * scale))

    scaled = pygame.transform.smoothscale(image, new_size)

    x = (sw - new_size[0]) // 2
    y = (sh - new_size[1]) // 2

    screen.blit(scaled, (x, y))

# ==================================================
# Colors
# ==================================================
TEXT_PRIMARY = (40, 35, 30)
TEXT_MUTED   = (100, 90, 80)
TEXT_ACCENT  = (210, 190, 120)
TEXT_LIGHT = (190, 175, 150)

UI_PANEL      = (185, 170, 150)
UI_PANEL_DARK = (150, 135, 120)

UI_BUTTON       = (110, 95, 80)
UI_BUTTON_HOVER = (130, 115, 95)
UI_BUTTON_TEXT  = (245, 240, 235)
UI_BORDER       = (70, 60, 50)

GRID_COLOR = (80, 75, 70)

HOVER_LEGAL_COLOR   = (120, 110, 100, 120)
HOVER_ILLEGAL_COLOR = (130, 130, 130, 120)
