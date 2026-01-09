"""
Scene for resuming a previously saved game.
"""

import pygame
from gui.scenes.base_scene import BaseScene
from gui.widgets.button import Button
from gui.widgets.confirm_modal import ConfirmModal
from gui.rendering import theme

from gui.scenes.game_scene import GameScene


class ResumeGameScene(BaseScene):
    """
    Scene that displays saved games and allows resuming one.
    """

    def __init__(self, app):
        """Initializes the resume game scene."""
        super().__init__(app)

        self.cards = []
        self.back_btn = None
        self.confirm_modal = None

        self.saves = []  # listă de SaveSlot

        self._bg_image = pygame.image.load(
            theme.asset_path("backgrounds", "resume_background.png")
        ).convert()

    def on_enter(self):
        """Loads save slots and builds the UI."""
        self.saves = self.app.save_manager.list_slots()
        self._build_ui()

    def _build_ui(self):
        """Builds the UI layout for save slots."""
        sw, sh = self.app.screen.get_size()

        self.cards.clear()

        self.back_btn = Button(
            rect=(20, 20, 140, 44),
            text="Back",
            font_key="display",
            font_size=22,
            on_click=self._back
        )

        cols = 4
        card_w = 260
        card_h = 120
        margin = 20

        start_x = (sw - (cols * card_w + (cols - 1) * margin)) // 2
        start_y = 140

        for i, save in enumerate(self.saves[:16]):
            row = i // cols
            col = i % cols

            x = start_x + col * (card_w + margin)
            y = start_y + row * (card_h + margin)

            btn = Button(
                rect=(x, y, card_w, card_h),
                text=self._format_preview(save.preview),
                font_key="display",
                font_size=18,
                on_click=lambda s=save: self._ask_resume(s)
            )

            self.cards.append(btn)

    def handle_event(self, event):
        """Handles input events."""
        if self.confirm_modal:
            self.confirm_modal.handle_event(event)
            return

        if hasattr(event, "pos"):
            pos = event.pos
            self.back_btn.handle_event(event, pos)
            for c in self.cards:
                c.handle_event(event, pos)

    def render(self, surface):
        """Renders the scene."""
        super().render(surface)

    def render_ui(self, screen):
        """Renders the UI."""
        theme.draw_background_cover(screen, self._bg_image)
        font = theme.get_font("pretty", 42)
        title = font.render("Resume Game", True, theme.TEXT_PRIMARY)
        screen.blit(title, title.get_rect(center=(screen.get_width() // 2, 60)))

        self.back_btn.render(screen)

        for c in self.cards:
            c.render(screen)

        if self.confirm_modal:
            self.confirm_modal.render(screen)

    def on_resize(self, size):
        """Rebuilds the UI on resize."""
        self._build_ui()

    def _format_preview(self, p: dict):
        if not p:
            return "Unknown Save"

        p1 = p.get("player1_name", "Player 1")
        p2 = p.get("player2_name", "Player 2")

        line1 = f"{p1} vs {p2}"
        line2 = f"Board: {p.get('board_size', '?')}x{p.get('board_size', '?')}   Moves: {p.get('moves', 0)}"
        line3 = f"B: {p.get('black_score', 0)}   W: {p.get('white_score', 0)}"

        return "\n".join([line1, line2, line3])

    def _ask_resume(self, save_slot):
        """Asks for confirmation before resuming a save."""
        def do_resume():
            payload = self.app.save_manager.load(save_slot.slot_id)
            if not payload:
                self.confirm_modal = None
                return

            state = payload["state"]

            game_scene = GameScene(self.app, {
                "board_size": state["board"]["size"],
                "vs_ai": state.get("vs_ai", False),
            })
            self.app.scene_manager.set_scene(game_scene)
            game_scene.load_state_dict(state)

            self.confirm_modal = None

        def do_cancel():
            self.confirm_modal = None

        self.confirm_modal = ConfirmModal(
            self.app.screen.get_size(),
            title="Resume Game",
            message="Resume this saved game?",
            yes_text="Resume",
            no_text="Cancel",
            on_yes=do_resume,
            on_no=do_cancel
        )

    def _back(self):
        """Returns to the start menu."""
        from gui.scenes.start_menu_scene import StartMenuScene
        self.app.scene_manager.set_scene(StartMenuScene(self.app))
