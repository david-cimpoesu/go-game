"""
Confirmation modal dialog.
"""

import pygame
from gui.widgets.modal import Modal
from gui.widgets.button import Button
from gui.rendering import theme


class ConfirmModal:
    """
    Modal dialog that asks the user to confirm an action.
    """

    def __init__(self, screen_size, title, message, yes_text, no_text, on_yes, on_no):
        """Creates a confirmation modal."""
        w, h = screen_size
        modal_w, modal_h = 520, 240
        x = (w - modal_w) // 2
        y = (h - modal_h) // 2

        self.modal = Modal((x, y, modal_w, modal_h))
        self.on_yes = on_yes
        self.on_no = on_no

        self.title = title
        self.message = message

        self.btn_yes = Button(
            rect=(x + 40, y + 160, 200, 44),
            text=yes_text,
            font_key="display",
            font_size=22,
            on_click=self._yes
        )
        self.btn_no = Button(
            rect=(x + modal_w - 240, y + 160, 200, 44),
            text=no_text,
            font_key="display",
            font_size=22,
            on_click=self._no
        )

        self.modal.add(self.btn_yes)
        self.modal.add(self.btn_no)

    def _yes(self):
        """Calls the yes callback."""
        if self.on_yes:
            self.on_yes()

    def _no(self):
        """Calls the no callback."""
        if self.on_no:
            self.on_no()

    def handle_event(self, event):
        """Handles input events."""
        if hasattr(event, "pos"):
            self.modal.handle_event(event, event.pos)

    def render(self, screen):
        """Renders the modal."""
        self.modal.render(screen)

        font_title = theme.get_font("display", 30)
        font_text = theme.get_font("display", 20)

        w, h = screen.get_size()
        x = self.modal.rect.left + 30

        title_surf = font_title.render(self.title, True, (20, 20, 20))
        screen.blit(title_surf, title_surf.get_rect(midtop=(w // 2, self.modal.rect.top + 18)))

        msg_surf = font_text.render(self.message, True, (40, 35, 30))
        screen.blit(msg_surf, (x, self.modal.rect.top + 85))
