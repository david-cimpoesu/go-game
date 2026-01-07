# gui/widgets/statistics_modal.py

import pygame
from gui.widgets.modal import Modal
from gui.widgets.button import Button
from gui.rendering import theme
from engine.move import Player


class StatisticsModal(Modal):
    def __init__(self, screen_size, move_history, final_score, board, on_close):
        w, h = screen_size

        modal_w = 520
        modal_h = 720
        x = (w - modal_w) // 2
        y = (h - modal_h) // 2

        super().__init__((x, y, modal_w, modal_h))

        self.move_history = move_history
        self.final_score = final_score
        self.board = board
        self.on_close = on_close

        # Close button
        btn_w = 200
        btn_h = 44
        self.btn_close = Button(
            rect=(
                x + (modal_w - btn_w) // 2,
                y + modal_h - btn_h - 20,
                btn_w,
                btn_h
            ),
            text="Close",
            font_key="display",
            font_size=22,
            on_click=self._close
        )

        self.add(self.btn_close)

        # Precompute stats
        self.stats = self._compute_stats()

    def _close(self):
        self.active = False
        if self.on_close:
            self.on_close()

    def _compute_stats(self):
        moves_black = 0
        moves_white = 0
        passes_black = 0
        passes_white = 0

        for m in self.move_history:
            # m poate fi Move sau ("PASS", player)
            if isinstance(m, tuple) and m[0] == "PASS":
                player = m[1]
                if player == Player.BLACK:
                    passes_black += 1
                else:
                    passes_white += 1
            else:
                # presupunem Move
                if m.player == Player.BLACK:
                    moves_black += 1
                else:
                    moves_white += 1

        territory = self.final_score.get("territory", {})
        stones = self.final_score.get("stones", {})
        total = self.final_score.get("total", {})

        return {
            "moves_black": moves_black,
            "moves_white": moves_white,
            "passes_black": passes_black,
            "passes_white": passes_white,
            "captured_black": self.board.captured_white,  # black captured white
            "captured_white": self.board.captured_black,  # white captured black
            "territory_black": territory.get("black", 0),
            "territory_white": territory.get("white", 0),
            "stones_black": stones.get("black", 0),
            "stones_white": stones.get("white", 0),
            "total_black": total.get("black", 0),
            "total_white": total.get("white", 0),
        }

    def handle_event(self, event, mouse_pos=None):
        if not self.active:
            return
        if mouse_pos is None and hasattr(event, "pos"):
            mouse_pos = event.pos

        super().handle_event(event, mouse_pos)

    def render(self, surface):
        if not self.active:
            return

        super().render(surface)

        # Draw content
        font_title = theme.get_font("display", 32)
        font = theme.get_font("display", 20)
        font_small = theme.get_font("display", 18)

        # Title
        title = font_title.render("Game Statistics", True, (40, 30, 20))
        title_rect = title.get_rect(midtop=(self.rect.centerx, self.rect.top + 20))
        surface.blit(title, title_rect)

        x = self.rect.left + 40
        y = self.rect.top + 80
        line_h = 26

        s = self.stats

        lines = [
            "Moves:",
            f"  Black: {s['moves_black']}",
            f"  White: {s['moves_white']}",
            "",
            "Passes:",
            f"  Black: {s['passes_black']}",
            f"  White: {s['passes_white']}",
            "",
            "Captures:",
            f"  Black captured: {s['captured_black']}",
            f"  White captured: {s['captured_white']}",
            "",
            "Stones on board:",
            f"  Black: {s['stones_black']}",
            f"  White: {s['stones_white']}",
            "",
            "Territory:",
            f"  Black: {s['territory_black']}",
            f"  White: {s['territory_white']}",
            "",
            "Final Score:",
            f"  Black: {s['total_black']}",
            f"  White: {s['total_white']}",
        ]

        yy = y
        for line in lines:
            if line == "":
                yy += line_h // 2
                continue

            txt = font.render(line, True, (60, 45, 30))
            surface.blit(txt, (x, yy))
            yy += line_h

        # Render children (button)
        for child in self.children:
            if hasattr(child, "render"):
                child.render(surface)
