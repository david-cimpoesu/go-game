# gui/scenes/config_scene.py

import pygame

from gui.scenes.base_scene import BaseScene
from gui.scenes.game_scene import GameScene
from gui.widgets.text_input import TextInput
from gui.widgets.radio_group import RadioGroup
from gui.widgets.button import Button


class ConfigScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)

        self.bg_color = (180, 140, 90)

        self.font_title = pygame.font.SysFont("serif", 64, bold=True)
        self.font_label = pygame.font.SysFont("serif", 28)
        self.font_button = pygame.font.SysFont("serif", 32)

        self.player1_input = None
        self.player2_input = None
        self.board_selector = None
        self.start_button = None

    def on_enter(self):
        w, h = self.app.screen.get_size()

        self.player1_input = TextInput(
            rect=(w // 2 - 200, h // 2 - 120, 400, 48),
            font=self.font_label,
            placeholder="Player 1 name"
        )

        self.player2_input = TextInput(
            rect=(w // 2 - 200, h // 2 - 50, 400, 48),
            font=self.font_label,
            placeholder="Player 2 name"
        )

        self.board_selector = RadioGroup(
            options=[9, 13, 19],
            font=self.font_label,
            pos=(w // 2 - 120, h // 2 + 30),
            selected=0
        )

        self.start_button = Button(
            rect=(w // 2 - 120, h // 2 + 90, 240, 60),
            text="Start Match",
            font=self.font_button,
            on_click=self._start_game
        )

    def handle_event(self, event):
        mouse_pos = event.pos if hasattr(event, "pos") else None

        self.player1_input.handle_event(event, mouse_pos)
        self.player2_input.handle_event(event, mouse_pos)
        self.board_selector.handle_event(event, mouse_pos)
        self.start_button.handle_event(event, mouse_pos)

    def render(self, surface):
        surface.fill(self.bg_color)

    def render_ui(self, screen):
        w, _ = screen.get_size()

        title = self.font_title.render("New Game", True, (30, 20, 10))
        screen.blit(title, title.get_rect(center=(w // 2, 140)))

        self.player1_input.render(screen)
        self.player2_input.render(screen)
        self.board_selector.render(screen)
        self.start_button.render(screen)

    def _start_game(self):
        p1 = self.player1_input.text or "Player 1"
        p2 = self.player2_input.text or "Player 2"
        board_size = self.board_selector.options[self.board_selector.selected]

        game_config = {
            "player1_name": p1,
            "player2_name": p2,
            "board_size": board_size,
        }

        self.app.scene_manager.set_scene(
            GameScene(self.app, game_config)
        )
