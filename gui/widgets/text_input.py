"""
Text input field widget.
"""

import pygame
from gui.rendering import theme


class TextInput:
    """
    Simple text input widget.
    """

    def __init__(
        self,
        rect,
        font_key="display",
        font_size=24,
        placeholder="",
        text_color=(30, 20, 10),
        placeholder_color=(130, 130, 130),
        bg_color=(235, 225, 210),
        border_color=(80, 60, 40),
    ):
        """Creates a text input field."""
        self.rect = pygame.Rect(rect)

        self.font_key = font_key
        self.font_size = font_size
        self.font = theme.get_font(font_key, font_size)

        self.placeholder = placeholder
        self.text = ""
        self.active = False

        self.text_color = text_color
        self.placeholder_color = placeholder_color
        self.bg_color = bg_color
        self.border_color = border_color

    def handle_event(self, event, mouse_pos):
        """Handles mouse and keyboard input."""
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(mouse_pos)

        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key == pygame.K_RETURN:
                pass
            else:
                self.text += event.unicode

    def render(self, surface):
        """Renders the input field."""
        pygame.draw.rect(surface, self.bg_color, self.rect, border_radius=6)
        pygame.draw.rect(surface, self.border_color, self.rect, 2, border_radius=6)

        if self.text:
            surf = self.font.render(self.text, True, self.text_color)
        else:
            surf = self.font.render(self.placeholder, True, self.placeholder_color)

        surface.blit(surf, (self.rect.x + 10, self.rect.y + 8))

    def set_font(self, font_key, font_size):
        """Updates the font used by the input field."""
        self.font_key = font_key
        self.font_size = font_size
        self.font = theme.get_font(font_key, font_size)
