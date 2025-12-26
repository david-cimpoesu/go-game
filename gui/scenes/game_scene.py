# gui/scenes/game_scene.py

import copy
import pygame

from gui.scenes.base_scene import BaseScene
from gui.layout.metrics import BoardMetrics
from gui.rendering.board_renderer import BoardRenderer
from gui.widgets.button import Button

from engine.board import Board
from engine.move import Player


class GameScene(BaseScene):
    def __init__(self, app, game_config):
        super().__init__(app)
        self.game_config = game_config

        self.bg_color = (185, 150, 105)

        self.font_ui = pygame.font.SysFont("serif", 28)
        self.font_small = pygame.font.SysFont("serif", 22)

        self.board_rect = None
        self.metrics = None

        self.board = None
        self.board_renderer = None

        self.current_player = Player.BLACK
        self.last_move = None

        self.hover_coord = None
        self.hover_valid = False
        self._hover_cache_coord = None
        self._hover_cache_valid = False

        self.consecutive_passes = 0
        self.game_over = False

        # UI (screen-space)
        self.btn_pass = None
        self.btn_quit = None

    def on_enter(self):
        n = int(self.game_config["board_size"])

        # engine board
        self.board = Board(size=n)

        # layout in WORLD coords (render_surface space)
        self._calculate_layout()

        self.metrics = BoardMetrics(self.board_rect, n)
        self.board_renderer = BoardRenderer(self.board, self.metrics)

        # UI buttons in SCREEN coords (not scaled)
        self._build_ui()

    def on_resize(self, size):
        # keep UI positioned nicely when window changes
        self._build_ui()

    def _build_ui(self):
        sw, sh = self.app.screen.get_size()

        self.btn_quit = Button(
            rect=(20, 20, 140, 44),
            text="Quit",
            font=self.font_small,
            on_click=self._quit_to_menu
        )
        self.btn_pass = Button(
            rect=(sw - 160, 20, 140, 44),
            text="Pass",
            font=self.font_small,
            on_click=self._pass_turn
        )

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._quit_to_menu()
            if event.key == pygame.K_p:
                self._pass_turn()

        # UI events (screen-space)
        if hasattr(event, "pos"):
            mouse_pos = event.pos
            self.btn_quit.handle_event(event, mouse_pos)
            self.btn_pass.handle_event(event, mouse_pos)

        # Board click (screen -> world mapping)
        if self.game_over:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            world_pos = self.app.screen_to_world(event.pos)
            if world_pos is None:
                return
            coord = self.metrics.pixel_to_coord(world_pos)
            if coord is None:
                return

            r, c = coord
            success = self.board.play_move(r, c, self.current_player)
            if success:
                self.last_move = (r, c)
                self.board_renderer.set_last_move(self.last_move)

                self.current_player = self.current_player.opponent()
                self.consecutive_passes = 0  # any move resets pass chain

                # reset hover cache so it recomputes
                self._hover_cache_coord = None

    def update(self, dt):
        if self.game_over or not self.metrics:
            return

        # Hover logic: screen mouse -> world -> coord
        mouse_screen = pygame.mouse.get_pos()
        world_pos = self.app.screen_to_world(mouse_screen)
        if world_pos is None:
            self.hover_coord = None
            self.hover_valid = False
            self.board_renderer.set_hover(None, False)
            return

        coord = self.metrics.pixel_to_coord(world_pos)
        if coord is None:
            self.hover_coord = None
            self.hover_valid = False
            self.board_renderer.set_hover(None, False)
            return

        # cache to avoid deepcopy every frame on same coord
        if coord != self._hover_cache_coord:
            board_copy = copy.deepcopy(self.board)
            is_legal = board_copy.play_move(coord[0], coord[1], self.current_player)
            self._hover_cache_coord = coord
            self._hover_cache_valid = is_legal

        self.hover_coord = coord
        self.hover_valid = self._hover_cache_valid
        self.board_renderer.set_hover(self.hover_coord, self.hover_valid)

    def render(self, surface):
        # WORLD (scaled letterboxed): background + board only
        surface.fill(self.bg_color)

        if self.board_renderer:
            self.board_renderer.render(surface)

    def render_ui(self, screen):
        # UI (not scaled)
        self.btn_quit.render(screen)
        self.btn_pass.render(screen)

        # current player label
        p = "Black" if self.current_player == Player.BLACK else "White"
        label = self.font_ui.render(f"Turn: {p}", True, (30, 20, 10))
        screen.blit(label, (20, 80))

        # players
        p1 = self.game_config.get("player1_name", "Player 1")
        p2 = self.game_config.get("player2_name", "Player 2")
        info = self.font_small.render(f"{p1} (Black)  vs  {p2} (White)", True, (30, 20, 10))
        screen.blit(info, (20, 110))

        if self.game_over:
            over = self.font_ui.render("Game ended (2 passes).", True, (200, 30, 30))
            screen.blit(over, (20, 150))

    def _pass_turn(self):
        if self.game_over:
            return

        self.consecutive_passes += 1
        if self.consecutive_passes >= 2:
            self.game_over = True
            return

        self.current_player = self.current_player.opponent()
        self._hover_cache_coord = None  # recompute legality

    def _quit_to_menu(self):
        from gui.scenes.start_menu_scene import StartMenuScene
        self.app.scene_manager.set_scene(StartMenuScene(self.app))

    def _calculate_layout(self):
        # WORLD layout in render_surface coords
        w, h = self.app.render_surface.get_size()

        # Board fixed in WORLD pixels (not affected by window aspect due to letterboxing)
        board_size_px = 860 * self.app.supersample  # keep same visual density with supersample
        self.board_rect = pygame.Rect(
            (w - board_size_px) // 2,
            (h - board_size_px) // 2,
            board_size_px,
            board_size_px
        )
