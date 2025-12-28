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
    "display": "Haruka-Display.otf",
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

# ==================================================
# Colors
# ==================================================
TEXT_PRIMARY = (30, 20, 10)
TEXT_MUTED   = (90, 70, 50)
TEXT_ACCENT  = (230, 200, 60)

UI_PANEL      = (190, 150, 100)
UI_PANEL_DARK = (160, 120, 80)

UI_BUTTON       = (90, 60, 30)
UI_BUTTON_HOVER = (120, 80, 40)
UI_BUTTON_TEXT  = (240, 230, 220)
UI_BORDER       = (40, 25, 10)

GRID_COLOR = (50, 40, 30)   # mai închis, contrast mai bun

HOVER_LEGAL_COLOR   = (90, 70, 50, 120)       # brown translucent
HOVER_ILLEGAL_COLOR = (110, 110, 110, 120)    # grey translucent
