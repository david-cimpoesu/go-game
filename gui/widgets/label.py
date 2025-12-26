# gui/widgets/label.py

class Label:
    def __init__(self, text, font, color, pos, center=False):
        self.text = text
        self.font = font
        self.color = color
        self.pos = pos
        self.center = center

    def render(self, surface):
        surf = self.font.render(self.text, True, self.color)
        rect = surf.get_rect()

        if self.center:
            rect.center = self.pos
        else:
            rect.topleft = self.pos

        surface.blit(surf, rect)
