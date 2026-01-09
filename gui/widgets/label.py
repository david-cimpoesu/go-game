"""
Simple text label widget.
"""

from gui.rendering import theme


class Label:
    """
    Renders a text label using a themed font.
    """

    def __init__(self, text, size, color):
        """Creates a label with the given text, size and color."""
        self.text = text
        self.size = size
        self.color = color
        self.font_name = "display"
        self._render()

    def _render(self):
        """Renders the label surface."""
        font = theme.get_font(self.font_name, self.size)
        self.surface = font.render(self.text, True, self.color)
        self.rect = self.surface.get_rect()

    def set_text(self, text):
        """Updates the label text if it has changed."""
        if text != self.text:
            self.text = text
            self._render()

    def draw(self, surface, center):
        """Draws the label centered at the given position."""
        self.rect.center = center
        surface.blit(self.surface, self.rect)
