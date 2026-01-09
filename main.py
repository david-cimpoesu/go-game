"""
Application entry point.
"""

import os
import sys

if sys.platform.startswith("win"):
    os.environ["SDL_VIDEO_HIGHDPI_DISABLED"] = "0"
    os.environ["SDL_VIDEO_CENTERED"] = "1"
    try:
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

from gui.app import App

if __name__ == "__main__":
    App().run()
