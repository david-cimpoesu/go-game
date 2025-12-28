# gui/scenes/base_scene.py
class BaseScene:
    def __init__(self, app):
        self.app = app

    def on_enter(self):
        pass

    def on_exit(self):
        pass

    def on_resize(self, size):
        pass

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def render(self, surface):
        pass

    def render_ui(self, screen):
        pass
