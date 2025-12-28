# gui/scenes/config_scene.py
from gui.scenes.base_scene import BaseScene
from gui.scenes.game_scene import GameScene
from gui.widgets.text_input import TextInput
from gui.widgets.radio_group import RadioGroup
from gui.widgets.button import Button
from gui.rendering import theme

class ConfigScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)
        self.bg_color = theme.UI_PANEL_DARK

        self.player1_input = None
        self.player2_input = None
        self.board_selector = None
        self.start_button = None

    def on_enter(self):
        self._build_ui()

    def on_resize(self, size):
        self._build_ui()

    def _build_ui(self):
        w, h = self.app.screen.get_size()

        # layout: keep it centered, but not too low
        title_y = max(120, int(h * 0.18))
        inputs_y = title_y + 140

        input_w = min(520, int(w * 0.60))
        input_h = 52
        input_x = (w - input_w) // 2

        self.player1_input = TextInput(
            rect=(input_x, inputs_y, input_w, input_h),
            font_key="display",
            font_size=26,
            placeholder="Player 1 name"
        )

        self.player2_input = TextInput(
            rect=(input_x, inputs_y + 78, input_w, input_h),
            font_key="display",
            font_size=26,
            placeholder="Player 2 name"
        )

        # radio group under inputs (horizontal)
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

        # store for title rendering
        self._title_y = title_y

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

        title_font = theme.get_font("display", 72)
        title = title_font.render("New Game", True, theme.TEXT_PRIMARY)
        screen.blit(title, title.get_rect(center=(w // 2, self._title_y)))

        self.player1_input.render(screen)
        self.player2_input.render(screen)
        self.board_selector.render(screen)
        self.start_button.render(screen)

    def _start_game(self):
        p1 = self.player1_input.text.strip() or "Player 1"
        p2 = self.player2_input.text.strip() or "Player 2"
        board_size = self.board_selector.options[self.board_selector.selected]

        game_config = {
            "player1_name": p1,
            "player2_name": p2,
            "board_size": board_size,
        }
        self.app.scene_manager.set_scene(GameScene(self.app, game_config))
