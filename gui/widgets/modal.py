"""
Base modal container widget.
"""

import pygame


class Modal:
    """
    Generic modal container with overlay and child widgets.
    """

    def __init__(self, rect):
        """Creates a modal with the given rectangle."""
        self.rect = pygame.Rect(rect)
        self.active = True
        self.children = []

    def add(self, widget):
        """Adds a child widget to the modal."""
        self.children.append(widget)

    def handle_event(self, event, mouse_pos):
        """Forwards events to child widgets."""
        if not self.active:
            return

        for child in self.children:
            if hasattr(child, "handle_event"):
                child.handle_event(event, mouse_pos)

    def render(self, surface):
        """Renders the modal overlay, box and children."""
        if not self.active:
            return

        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (240, 230, 215), self.rect, border_radius=10)
        pygame.draw.rect(surface, (80, 60, 40), self.rect, 3, border_radius=10)

        for child in self.children:
            if hasattr(child, "render"):
                child.render(surface)
