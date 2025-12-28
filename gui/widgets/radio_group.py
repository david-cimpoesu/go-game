# gui/widgets/radio_group.py
import pygame
from gui.rendering import theme

class RadioGroup:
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
        self.options = list(options)
        self.pos = pos  # (x,y) start in SCREEN coords
        self.selected = int(selected)

        self.font_key = font_key
        self.font_size = font_size
        self.font = theme.get_font(font_key, font_size)

        self.spacing = spacing
        self.radius = radius

        # computed each render
        self._hit_circles: list[tuple[int, int, int]] = []  # (cx, cy, r)

    def handle_event(self, event, mouse_pos):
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
        x0, y0 = self.pos
        self._hit_circles.clear()

        for i, opt in enumerate(self.options):
            cx = x0 + i * self.spacing
            cy = y0

            # outer circle
            pygame.draw.circle(surface, theme.UI_BORDER, (cx, cy), self.radius, 2)

            # selected dot
            if i == self.selected:
                pygame.draw.circle(surface, theme.TEXT_ACCENT, (cx, cy), self.radius - 4)

            # label
            label = self.font.render(str(opt), True, theme.TEXT_PRIMARY)
            surface.blit(label, (cx + self.radius + 10, cy - label.get_height() // 2))

            self._hit_circles.append((cx, cy, self.radius + 10))
