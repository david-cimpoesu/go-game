# gui/scenes/start_menu_scene.py

import pygame
from gui.scenes.base_scene import BaseScene
from gui.widgets.button import Button
from gui.rendering import theme

from gui.scenes.game_scene import GameScene
from gui.scenes.resume_game_scene import ResumeGameScene


class StartMenuScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)

        self.btn_start = None
        self.btn_resume = None
        self.btn_quit = None

    def on_enter(self):
        self._build_ui()

    def _build_ui(self):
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
            text="Quit",
            font_key="display",
            font_size=28,
            on_click=self._quit
        )

    def handle_event(self, event):
        if hasattr(event, "pos"):
            pos = event.pos
            self.btn_start.handle_event(event, pos)
            self.btn_resume.handle_event(event, pos)
            self.btn_quit.handle_event(event, pos)

    def render(self, surface):
        surface.fill((30, 25, 20))

    def render_ui(self, screen):
        font = theme.get_font("display", 48)
        title = font.render("GO GAME", True, (240, 230, 210))
        screen.blit(title, title.get_rect(center=(screen.get_width() // 2, 120)))

        self.btn_start.render(screen)
        self.btn_resume.render(screen)
        self.btn_quit.render(screen)

    def on_resize(self, size):
        self._build_ui()

    # --------------------

    def _start_new_game(self):
        from gui.scenes.config_scene import ConfigScene
        self.app.scene_manager.set_scene(ConfigScene(self.app))

    def _resume_game(self):
        self.app.scene_manager.set_scene(ResumeGameScene(self.app))

    def _quit(self):
        pygame.quit()
        raise SystemExit
