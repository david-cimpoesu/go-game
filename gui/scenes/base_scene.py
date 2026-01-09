"""
Base class for all scenes.
"""


class BaseScene:
    """
    Base interface for application scenes.
    """

    def __init__(self, app):
        """Initializes the scene with a reference to the app."""
        self.app = app

    def on_enter(self):
        """Called when the scene becomes active."""
        pass

    def on_exit(self):
        """Called when the scene is deactivated."""
        pass

    def on_resize(self, size):
        """Called when the window is resized."""
        pass

    def handle_event(self, event):
        """Handles input events."""
        pass

    def update(self, dt):
        """Updates scene logic."""
        pass

    def render(self, surface):
        """Renders the scene."""
        pass

    def render_ui(self, screen):
        """Renders UI elements."""
        pass
