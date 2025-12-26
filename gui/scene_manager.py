# gui/scene_manager.py

class SceneManager:
    def __init__(self, app):
        self.app = app
        self.current_scene = None

    def set_scene(self, scene):
        if self.current_scene:
            self.current_scene.on_exit()
        self.current_scene = scene
        self.current_scene.on_enter()

    def handle_event(self, event):
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt):
        if self.current_scene:
            self.current_scene.update(dt)

    # world (scaled letterboxed)
    def render(self, surface):
        if self.current_scene:
            self.current_scene.render(surface)

    # UI (not scaled)
    def render_ui(self, screen):
        if self.current_scene and hasattr(self.current_scene, "render_ui"):
            self.current_scene.render_ui(screen)

    def on_resize(self, size):
        if self.current_scene and hasattr(self.current_scene, "on_resize"):
            self.current_scene.on_resize(size)
