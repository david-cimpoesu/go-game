"""
Clickable button widget.
"""

import pygame
from gui.rendering import theme


class Button:
    """
    UI button with hover and click behavior.
    """

    def __init__(
        self,
        rect,
        text,
        font_key="display",
        font_size=32,
        bg_color=None,
        text_color=None,
        border_color=None,
        hover_color=None,
        border_radius=8,
        on_click=None,
    ):
        """Creates a new button."""
        self.rect = pygame.Rect(rect)
        self.text = text

        self.font_key = font_key
        self.font_size = font_size
        self.font = theme.get_font(font_key, font_size)

        self.bg_color = bg_color or theme.UI_BUTTON
        self.hover_color = hover_color or theme.UI_BUTTON_HOVER
        self.text_color = text_color or theme.UI_BUTTON_TEXT
        self.border_color = border_color or theme.TEXT_PRIMARY

        self.border_radius = border_radius
        self.on_click = on_click
        self.hovered = False

    def handle_event(self, event, mouse_pos):
        """Handles mouse events."""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(mouse_pos)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.hovered and self.on_click:
                self.on_click()

    def render(self, surface):
        """Renders the button."""
        color = self.hover_color if self.hovered else self.bg_color

        pygame.draw.rect(surface, color, self.rect, border_radius=self.border_radius)
        pygame.draw.rect(
            surface,
            self.border_color,
            self.rect,
            3,
            border_radius=self.border_radius,
        )

        if "\n" in self.text:
            lines = self.text.split("\n")
            line_surfs = [self.font.render(line, True, self.text_color) for line in lines]

            total_h = sum(s.get_height() for s in line_surfs)
            y = self.rect.centery - total_h // 2

            for surf in line_surfs:
                rect = surf.get_rect(centerx=self.rect.centerx, y=y)
                surface.blit(surf, rect)
                y += surf.get_height()
        else:
            text_surf = self.font.render(self.text, True, self.text_color)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

