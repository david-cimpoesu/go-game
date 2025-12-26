# gui/widgets/radio_group.py

import pygame


class RadioGroup:
    def __init__(self, options, font, pos, spacing=80, selected=0):
        """
        options = list[str] sau list[int]
        """
        self.options = options
        self.font = font
        self.pos = pos
        self.spacing = spacing
        self.selected = selected

        self.rects = []

    def handle_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.rects):
                if rect.collidepoint(mouse_pos):
                    self.selected = i

    def render(self, surface):
        self.rects.clear()
        x, y = self.pos

        for i, opt in enumerate(self.options):
            rect = pygame.Rect(x + i * self.spacing, y, 26, 26)
            self.rects.append(rect)

            pygame.draw.circle(
                surface,
                (40, 25, 10),
                rect.center,
                13,
                2,
            )

            if i == self.selected:
                pygame.draw.circle(surface, (40, 25, 10), rect.center, 7)

            label = self.font.render(str(opt), True, (30, 20, 10))
            surface.blit(label, (rect.right + 6, rect.y - 4))
