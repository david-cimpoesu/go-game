"""
Radio button group widget.
"""

import pygame
from gui.rendering import theme


class RadioGroup:
    """
    Displays and manages a group of selectable radio options.
    """

    def __init__(
        self,
        options,
        pos,
        selected=0,
        font_key="display",
        font_size=24,
        spacing=90,
        radius=10,
    ):
        """Creates a radio group with the given options."""
        self.options = list(options)
        self.pos = pos
        self.selected = int(selected)

        self.font_key = font_key
        self.font_size = font_size
        self.font = theme.get_font(font_key, font_size)

        self.spacing = spacing
        self.radius = radius
        self._hit_circles = []

    def handle_event(self, event, mouse_pos):
        """Handles mouse selection of radio options."""
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        if mouse_pos is None:
            return

        mx, my = mouse_pos
        for idx, (cx, cy, r) in enumerate(self._hit_circles):
            if (mx - cx) ** 2 + (my - cy) ** 2 <= r ** 2:
                self.selected = idx
                return

    def render(self, surface):
        """Renders the radio buttons and labels."""
        x0, y0 = self.pos
        self._hit_circles.clear()

        for i, opt in enumerate(self.options):
            cx = x0 + i * self.spacing
            cy = y0

            pygame.draw.circle(surface, theme.UI_BORDER, (cx, cy), self.radius, 2)

            if i == self.selected:
                pygame.draw.circle(surface, theme.TEXT_ACCENT, (cx, cy), self.radius - 4)

            label = self.font.render(str(opt), True, theme.TEXT_PRIMARY)
            surface.blit(label, (cx + self.radius + 10, cy - label.get_height() // 2))

            self._hit_circles.append((cx, cy, self.radius + 10))
