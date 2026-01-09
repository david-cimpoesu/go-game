"""
Game over modal dialog.
"""

import pygame
from gui.widgets.modal import Modal
from gui.widgets.button import Button
from gui.rendering import theme


class GameOverModal:
    """
    Modal shown when the game ends.
    """

    def __init__(self, screen_size, final_score, on_back_to_menu, on_show_stats, on_save):
        """Creates the game over modal."""
        w, h = screen_size

        modal_w = 500
        modal_h = 400
        content_offset_y = -50

        self.modal = Modal((
            (w - modal_w) // 2,
            (h - modal_h) // 2,
            modal_w,
            modal_h
        ))

        self.final_score = final_score
        self.on_back_to_menu = on_back_to_menu
        self.on_show_stats = on_show_stats
        self.on_save = on_save

        btn_stats = Button(
            rect=(w // 2 - 200, h // 2 + 30 + content_offset_y, 400, 44),
            text="See Game Statistics",
            font_key="display",
            font_size=22,
            on_click=self.on_show_stats
        )

        btn_save = Button(
            rect=(w // 2 - 200, h // 2 + 90 + content_offset_y, 400, 44),
            text="Save Game",
            font_key="display",
            font_size=22,
            on_click=self.on_save
        )

        btn_menu = Button(
            rect=(w // 2 - 200, h // 2 + 150 + content_offset_y, 400, 44),
            text="Back to Menu",
            font_key="display",
            font_size=22,
            on_click=self.on_back_to_menu
        )

        self.modal.add(btn_stats)
        self.modal.add(btn_save)
        self.modal.add(btn_menu)

    def handle_event(self, event):
        """Handles input events."""
        if hasattr(event, "pos"):
            self.modal.handle_event(event, event.pos)

    def render(self, screen):
        """Renders the modal."""
        self.modal.render(screen)

        font_title = theme.get_font("display", 36)
        font_text = theme.get_font("display", 24)

        bs = self.final_score["total"]["black"]
        ws = self.final_score["total"]["white"]

        if bs > ws:
            text = f"Winner: Black by {bs - ws} points"
        elif ws > bs:
            text = f"Winner: White by {ws - bs} points"
        else:
            text = "Draw"

        w, h = screen.get_size()

        title = font_title.render("Game Over", True, (20, 20, 20))
        winner = font_text.render(text, True, (20, 20, 20))

        screen.blit(title, title.get_rect(center=(w // 2, h // 2 - 130)))
        screen.blit(winner, winner.get_rect(center=(w // 2, h // 2 - 80)))
