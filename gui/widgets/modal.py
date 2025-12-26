# gui/widgets/modal.py

import pygame


class Modal:
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.active = True
        self.children = []

    def add(self, widget):
        self.children.append(widget)

    def handle_event(self, event, mouse_pos):
        if not self.active:
            return

        for child in self.children:
            if hasattr(child, "handle_event"):
                child.handle_event(event, mouse_pos)

    def render(self, surface):
        if not self.active:
            return

        # Overlay
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        surface.blit(overlay, (0, 0))

        # Modal box
        pygame.draw.rect(surface, (240, 230, 215), self.rect, border_radius=10)
        pygame.draw.rect(surface, (80, 60, 40), self.rect, 3, border_radius=10)

        for child in self.children:
            if hasattr(child, "render"):
                child.render(surface)
