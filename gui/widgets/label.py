from gui.rendering import theme

class Label:
    def __init__(self, text, size, color):
        self.text = text
        self.size = size
        self.color = color
        self.font_name = "display"
        self._render()

    def _render(self):
        font = theme.get_font(self.font_name, self.size)
        self.surface = font.render(self.text, True, self.color)
        self.rect = self.surface.get_rect()

    def set_text(self, text):
        if text != self.text:
            self.text = text
            self._render()

    def draw(self, surface, center):
        self.rect.center = center
        surface.blit(self.surface, self.rect)
