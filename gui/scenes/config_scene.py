# gui/scenes/config_scene.py

import pygame

from gui.scenes.base_scene import BaseScene
from gui.scenes.game_scene import GameScene
from gui.scenes.start_menu_scene import StartMenuScene
from gui.widgets.text_input import TextInput
from gui.widgets.radio_group import RadioGroup
from gui.widgets.button import Button
from gui.rendering import theme

class ConfigScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)

        self.mode = None  # None | "pvp" | "pve"

        # widgets
        self.btn_pvp = None
        self.btn_pve = None

        self.player1_input = None
        self.player2_input = None
        self.board_selector = None
        self.start_button = None
        self.back_btn = None

        self._bg_image = pygame.image.load(
            theme.asset_path("backgrounds", "config_background.png")
        ).convert()

    # -----------------------------
    # Lifecycle
    # -----------------------------

    def on_enter(self):

        self._build_ui()

    def on_resize(self, size):
        self._build_ui()

    # -----------------------------
    # UI builder
    # -----------------------------

    def _build_ui(self):
        w, h = self.app.screen.get_size()

        # reset all
        self.btn_pvp = None
        self.btn_pve = None
        self.player1_input = None
        self.player2_input = None
        self.board_selector = None
        self.start_button = None
        self.back_btn = None

        title_y = max(120, int(h * 0.18))

        # -----------------------------
        # MODE SELECTION
        # -----------------------------
        # Back button
        self.back_btn = Button(
            rect=(20, 20, 140, 44),
            text="Back",
            font_key="display",
            font_size=22,
            on_click=self._go_back
        )

        if self.mode is None:
            btn_w = 320
            btn_h = 70
            gap = 60

            y = title_y + 120

            self.btn_pvp = Button(
                rect=(w // 2 - btn_w - gap // 2, y, btn_w, btn_h),
                text="Player vs Player",
                font_key="display",
                font_size=28,
                on_click=lambda: self._select_mode("pvp")
            )

            self.btn_pve = Button(
                rect=(w // 2 + gap // 2, y, btn_w, btn_h),
                text="Player vs AI",
                font_key="display",
                font_size=28,
                on_click=lambda: self._select_mode("pve")
            )

            self._title_y = title_y
            return

        # -----------------------------
        # GAME SETUP
        # -----------------------------

        inputs_y = title_y + 120

        input_w = min(520, int(w * 0.60))
        input_h = 52
        input_x = (w - input_w) // 2

        self.player1_input = TextInput(
            rect=(input_x, inputs_y, input_w, input_h),
            font_key="display",
            font_size=26,
            placeholder="Player 1 name"
        )

        if self.mode == "pvp":
            self.player2_input = TextInput(
                rect=(input_x, inputs_y + 78, input_w, input_h),
                font_key="display",
                font_size=26,
                placeholder="Player 2 name"
            )
        else:
            # fake locked AI input
            self.player2_input = TextInput(
                rect=(input_x, inputs_y + 78, input_w, input_h),
                font_key="display",
                font_size=26,
                placeholder="AI"
            )
            self.player2_input.text = "AI"

        # board size selector
        radio_y = inputs_y + 78 + 90
        radio_x = w // 2 - 140

        self.board_selector = RadioGroup(
            options=[9, 13, 19],
            pos=(radio_x, radio_y),
            selected=0,
            font_key="display",
            font_size=26,
            spacing=110,
            radius=10,
        )

        self.start_button = Button(
            rect=(w // 2 - 160, radio_y + 70, 320, 64),
            text="Start Match",
            font_key="display",
            font_size=28,
            on_click=self._start_game
        )

        self._title_y = title_y

    # -----------------------------
    # Events
    # -----------------------------

    def handle_event(self, event):
        mouse_pos = event.pos if hasattr(event, "pos") else None

        if self.back_btn:
            self.back_btn.handle_event(event, mouse_pos)

        if self.mode is None:
            if self.btn_pvp:
                self.btn_pvp.handle_event(event, mouse_pos)
            if self.btn_pve:
                self.btn_pve.handle_event(event, mouse_pos)
            return

        self.player1_input.handle_event(event, mouse_pos)

        if self.mode == "pvp":
            self.player2_input.handle_event(event, mouse_pos)

        self.board_selector.handle_event(event, mouse_pos)
        self.start_button.handle_event(event, mouse_pos)
        self.back_btn.handle_event(event, mouse_pos)

    # -----------------------------
    # Render
    # -----------------------------

    def render(self, surface):
        super().render(surface)

    def render_ui(self, screen):
        theme.draw_background_cover(screen, self._bg_image)
        w, _ = screen.get_size()

        title_font = theme.get_font("pretty", 72)
        title = title_font.render("New Game", True, theme.TEXT_PRIMARY)
        screen.blit(title, title.get_rect(center=(w // 2, self._title_y + 60)))

        # DESENEAZĂ BACK MEREU
        if self.back_btn:
            self.back_btn.render(screen)

        if self.mode is None:
            self.btn_pvp.render(screen)
            self.btn_pve.render(screen)
            return

        self.player1_input.render(screen)
        self.player2_input.render(screen)
        self.board_selector.render(screen)
        self.start_button.render(screen)

    # -----------------------------
    # Logic
    # -----------------------------

    def _select_mode(self, mode):
        self.mode = mode
        self._build_ui()

    def _start_game(self):
        p1 = self.player1_input.text.strip() or "Player 1"

        if self.mode == "pvp":
            p2 = self.player2_input.text.strip() or "Player 2"
            vs_ai = False
        else:
            p2 = "AI"
            vs_ai = True

        board_size = self.board_selector.options[self.board_selector.selected]

        game_config = {
            "player1_name": p1,
            "player2_name": p2,
            "board_size": board_size,
            "vs_ai": vs_ai,
        }

        self.app.scene_manager.set_scene(GameScene(self.app, game_config))

    def _go_back(self):
        self.app.scene_manager.set_scene(StartMenuScene(self.app))
