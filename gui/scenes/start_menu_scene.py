# gui/scenes/start_menu_scene.py

import pygame
from gui.scenes.base_scene import BaseScene
from gui.scenes.config_scene import ConfigScene
from gui.rendering import theme


class StartMenuScene(BaseScene):
    def __init__(self, app):
        super().__init__(app)

        self.bg_color = (180, 140, 90)
        self.title_color = (30, 20, 10)

        self.button_rect = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.button_rect and self.button_rect.collidepoint(event.pos):
                self.app.scene_manager.set_scene(
                    ConfigScene(self.app)
                )

    def render(self, surface):
        surface.fill(self.bg_color)

    def render_ui(self, screen):
        w, h = screen.get_size()

        title_font = theme.get_font("display", 96)
        title = title_font.render("GO", True, self.title_color)
        title_rect = title.get_rect(center=(w // 2, h // 3))
        screen.blit(title, title_rect)

        button_width = 260
        button_height = 70
        self.button_rect = pygame.Rect(
            (w - button_width) // 2,
            h // 2,
            button_width,
            button_height
        )

        pygame.draw.rect(screen, theme.UI_BUTTON, self.button_rect, border_radius=8)
        pygame.draw.rect(screen, theme.TEXT_PRIMARY, self.button_rect, 3, border_radius=8)

        button_font = theme.get_font("display", 36)
        label = button_font.render("Start Game", True, theme.UI_BUTTON_TEXT)
        screen.blit(label, label.get_rect(center=self.button_rect.center))
