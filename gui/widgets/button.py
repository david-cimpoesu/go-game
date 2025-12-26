# gui/widgets/button.py

import pygame


class Button:
    def __init__(
        self,
        rect,
        text,
        font,
        bg_color=(90, 60, 30),
        text_color=(240, 230, 220),
        border_color=(40, 25, 10),
        hover_color=(120, 80, 40),
        border_radius=8,
        on_click=None,
    ):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.border_radius = border_radius
        self.on_click = on_click

        self.hovered = False

    def handle_event(self, event, mouse_pos):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(mouse_pos)

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.hovered:
                if self.on_click:
                    self.on_click()

    def render(self, surface):
        color = self.hover_color if self.hovered else self.bg_color

        pygame.draw.rect(
            surface, color, self.rect, border_radius=self.border_radius
        )
        pygame.draw.rect(
            surface,
            self.border_color,
            self.rect,
            3,
            border_radius=self.border_radius,
        )

        text_surf = self.font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)
