"""
Start menu scene.
"""

import pygame
from gui.scenes.base_scene import BaseScene
from gui.widgets.button import Button
from gui.rendering import theme

from gui.scenes.game_scene import GameScene
from gui.scenes.resume_game_scene import ResumeGameScene


class StartMenuScene(BaseScene):
    """
    Main menu scene of the application.
    """

    def __init__(self, app):
        """Initializes the start menu scene."""
        super().__init__(app)

        self.btn_start = None
        self.btn_resume = None
        self.btn_quit = None
        self._bg_image = pygame.image.load(
            theme.asset_path("backgrounds", "start_background.png")
        ).convert()

    def on_enter(self):
        """Builds the UI when the scene becomes active."""
        self._build_ui()

    def _build_ui(self):
        """Builds the menu UI."""
        sw, sh = self.app.screen.get_size()

        cx = sw // 2 - 150

        self.btn_start = Button(
            rect=(cx, sh // 2 - 80, 300, 50),
            text="Start New Game",
            font_key="display",
            font_size=28,
            on_click=self._start_new_game
        )

        self.btn_resume = Button(
            rect=(cx, sh // 2 - 10, 300, 50),
            text="Resume Game",
            font_key="display",
            font_size=28,
            on_click=self._resume_game
        )

        self.btn_quit = Button(
            rect=(cx, sh // 2 + 60, 300, 50),
            text="Exit",
            font_key="display",
            font_size=28,
            on_click=self._quit
        )

    def handle_event(self, event):
        """Handles input events."""
        if hasattr(event, "pos"):
            pos = event.pos
            self.btn_start.handle_event(event, pos)
            self.btn_resume.handle_event(event, pos)
            self.btn_quit.handle_event(event, pos)

    def render(self, surface):
        """Renders the scene."""
        super().render(surface)

    def render_ui(self, screen):
        """Renders the UI."""
        theme.draw_background_cover(screen, self._bg_image)
        font = theme.get_font("pretty", 140)
        title = font.render("GO", True, theme.TEXT_PRIMARY)
        screen.blit(title, title.get_rect(center=(screen.get_width() // 2, 320)))

        self.btn_start.render(screen)
        self.btn_resume.render(screen)
        self.btn_quit.render(screen)

    def on_resize(self, size):
        """Rebuilds the UI on resize."""
        self._build_ui()

    def _start_new_game(self):
        """Opens the new game configuration scene."""
        from gui.scenes.config_scene import ConfigScene
        self.app.scene_manager.set_scene(ConfigScene(self.app))

    def _resume_game(self):
        """Opens the resume game scene."""
        self.app.scene_manager.set_scene(ResumeGameScene(self.app))

    def _quit(self):
        """Exits the application."""
        pygame.quit()
        raise SystemExit
