"""
Main application entry point and game loop.
"""

import pygame

from gui.scene_manager import SceneManager
from gui.scenes.start_menu_scene import StartMenuScene
from pathlib import Path
from persistence.save_manager import SaveManager


class App:
    """
    Main application class handling window, loop, scenes and rendering.
    """

    def __init__(self, width=1920, height=1010, fps=60, supersample=2):
        """Initializes the application and all core systems."""
        pygame.init()
        pygame.font.init()
        pygame.display.set_caption("Go")

        self.fps = fps
        self.supersample = supersample
        self.running = True

        # Window (screen)
        self.screen = pygame.display.set_mode((width, height), pygame.RESIZABLE)

        # Internal world surface (fixed aspect; will be letterboxed onto screen)
        self.render_surface = pygame.Surface(
            (width * supersample, height * supersample)
        ).convert_alpha()

        # Computed every frame
        self._world_scale = 1.0
        self._world_viewport = pygame.Rect(
            0, 0, self.screen.get_width(), self.screen.get_height()
        )

        self.clock = pygame.time.Clock()

        # Scene system
        self.scene_manager = SceneManager(self)
        self.scene_manager.set_scene(StartMenuScene(self))

        # FORCE single initial layout pass
        self._handle_resize(self.screen.get_size())

        # Persistence (save/load)
        self.save_manager = SaveManager(Path("saves"))
        self.save_manager.ensure_dirs()

    # ---------- mapping helpers ----------

    def screen_to_world(self, pos):
        """Maps screen-space coordinates to world-space coordinates."""
        x, y = pos
        vp = self._world_viewport
        if not vp.collidepoint(x, y):
            return None
        wx = (x - vp.x) / self._world_scale
        wy = (y - vp.y) / self._world_scale
        return int(wx), int(wy)

    def world_to_screen(self, pos):
        """Maps world-space coordinates to screen-space coordinates."""
        x, y = pos
        vp = self._world_viewport
        sx = x * self._world_scale + vp.x
        sy = y * self._world_scale + vp.y
        return int(sx), int(sy)

    # ---------- main loop ----------

    def run(self):
        """Runs the main application loop."""
        try:
            while self.running:
                dt = self.clock.tick(self.fps) / 1000.0

                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        self.running = False

                    elif event.type == pygame.VIDEORESIZE:
                        self._handle_resize(event.size)

                    else:
                        self.scene_manager.handle_event(event)

                self.scene_manager.update(dt)

                # world render
                self.scene_manager.render(self.render_surface)

                # letterbox
                self._blit_world_letterboxed()

                # UI overlay
                self.scene_manager.render_ui(self.screen)

                pygame.display.flip()

        except KeyboardInterrupt:
            pass
        finally:
            pygame.quit()

    def _blit_world_letterboxed(self):
        """Blits the world surface to the screen with letterboxing."""
        sw, sh = self.screen.get_size()
        rw, rh = self.render_surface.get_size()

        scale = min(sw / rw, sh / rh)
        self._world_scale = scale

        dst_w = int(rw * scale)
        dst_h = int(rh * scale)
        dst_x = (sw - dst_w) // 2
        dst_y = (sh - dst_h) // 2

        self._world_viewport = pygame.Rect(dst_x, dst_y, dst_w, dst_h)

        scaled = pygame.transform.smoothscale(
            self.render_surface, (dst_w, dst_h)
        )
        self.screen.blit(scaled, (dst_x, dst_y))

    def _handle_resize(self, size):
        """Handles window resize events."""
        self.screen = pygame.display.set_mode(size, pygame.RESIZABLE)
        self.scene_manager.on_resize(size)
