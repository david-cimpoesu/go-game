"""
Scene management system.
"""


class SceneManager:
    """
    Manages scene switching and delegates events, updates and rendering.
    """

    def __init__(self, app):
        """Initializes the scene manager."""
        self.app = app
        self.current_scene = None

    def set_scene(self, scene):
        """Sets the active scene."""
        if self.current_scene:
            self.current_scene.on_exit()
        self.current_scene = scene
        self.current_scene.on_enter()

    def handle_event(self, event):
        """Forwards events to the current scene."""
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt):
        """Updates the current scene."""
        if self.current_scene:
            self.current_scene.update(dt)

    def render(self, surface):
        """Renders the current scene to the world surface."""
        if self.current_scene:
            self.current_scene.render(surface)

    def render_ui(self, screen):
        """Renders the current scene UI to the screen."""
        if self.current_scene and hasattr(self.current_scene, "render_ui"):
            self.current_scene.render_ui(screen)

    def on_resize(self, size):
        """Notifies the current scene of a resize event."""
        if self.current_scene and hasattr(self.current_scene, "on_resize"):
            self.current_scene.on_resize(size)
