# gui/scenes/base_scene.py

class BaseScene:
    def __init__(self, app):
        self.app = app

    def handle_event(self, event):
        """
        Gestionează input-ul (mouse, tastatură).
        """
        pass

    def update(self, dt):
        """
        Update logic (animații, timers, state).
        """
        pass

    def render(self, surface):
        """
        Desenează scena pe surface-ul intern.
        """
        pass

    def on_enter(self):
        """
        Apelat când scena devine activă.
        """
        pass

    def on_exit(self):
        """
        Apelat când scena este părăsită.
        """
        pass
