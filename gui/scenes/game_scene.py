# gui/scenes/game_scene.py

import copy
import pygame

from gui.scenes.base_scene import BaseScene
from gui.layout.metrics import BoardMetrics
from gui.rendering.board_renderer import BoardRenderer
from gui.rendering import theme
from gui.widgets.button import Button

from engine.board import Board
from engine.move import Player
from ai.random_ai import RandomAI
from engine.move import Move
from gui.widgets.game_over_modal import GameOverModal


class GameScene(BaseScene):
    def __init__(self, app, game_config):
        super().__init__(app)
        self.game_config = game_config

        self.bg_color = (185, 150, 105)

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
        self.move_history = []
        self.final_score = None
        self.game_over_modal = None

        # UI (screen-space)
        self.btn_pass = None
        self.btn_quit = None

        self.vs_ai = False
        self.ai_player = None
        self.ai_timer = 0.0

        self.statistics_modal = None

    # --------------------------------------------------
    # Scene lifecycle
    # --------------------------------------------------

    def on_enter(self):
        n = int(self.game_config["board_size"])

        # engine board
        self.board = Board(size=n)
        # AI setup
        self.vs_ai = self.game_config.get("vs_ai", False)
        if self.vs_ai:
            # AI joacă cu WHITE
            self.ai_player = RandomAI(Player.WHITE)


        # layout in WORLD coords (render_surface space)
        self._calculate_layout()

        self.metrics = BoardMetrics(self.board_rect, n)
        self.board_renderer = BoardRenderer(self.board, self.metrics)

        # UI buttons in SCREEN coords (not scaled)
        self._build_ui()

    def on_resize(self, size):
        self._build_ui()

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def _build_ui(self):
        sw, sh = self.app.screen.get_size()

        self.btn_quit = Button(
            rect=(20, 20, 140, 44),
            text="Quit",
            font_key="display",
            font_size=22,
            on_click=self._quit_to_menu
        )

        self.btn_pass = Button(
            rect=(sw - 160, 20, 140, 44),
            text="Pass",
            font_key="display",
            font_size=22,
            on_click=self._pass_turn
        )

    # --------------------------------------------------
    # Events
    # --------------------------------------------------

    def handle_event(self, event):

        if self.statistics_modal:
            self.statistics_modal.handle_event(event, pygame.mouse.get_pos())
            return

        if self.game_over_modal:
            self.game_over_modal.handle_event(event)
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._quit_to_menu()
            elif event.key == pygame.K_p:
                self._pass_turn()

        # UI events (screen-space)
        if hasattr(event, "pos"):
            mouse_pos = event.pos
            self.btn_quit.handle_event(event, mouse_pos)
            self.btn_pass.handle_event(event, mouse_pos)

        if self.game_over:
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.vs_ai and self.current_player == Player.WHITE:
                return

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
                self.ai_timer = 0.0
                self.move_history.append(Move(r, c, self.current_player))

                # KILL hover immediately
                self.board_renderer.set_hover(None, False)
                self._hover_cache_coord = None

                self.current_player = self.current_player.opponent()
                self.consecutive_passes = 0

    # --------------------------------------------------
    # Update
    # --------------------------------------------------

    def update(self, dt):
        if self.game_over or not self.metrics:
            return

        # -----------------------------
        # AI TURN
        # -----------------------------
        if self.vs_ai and self.current_player == Player.WHITE and not self.game_over:
            self.ai_timer += dt
            if self.ai_timer >= 1.0:
                self.ai_timer = 0.0

                move = self.ai_player.choose_move(self.board)
                if move is None:
                    # AI passes
                    self._pass_turn()
                else:
                    r, c = move
                    self.board.play_move(r, c, Player.WHITE)
                    self.last_move = (r, c)
                    self.current_player = Player.BLACK
                    self.consecutive_passes = 0
                    self.move_history.append(Move(r, c, Player.WHITE))

                # reset hover cache
                self._hover_cache_coord = None

            return  # IMPORTANT: nu mai rulăm hover logic când e rândul AI

        mouse_screen = pygame.mouse.get_pos()
        world_pos = self.app.screen_to_world(mouse_screen)

        if world_pos is None:
            self.board_renderer.set_hover(None, False)
            return

        coord = self.metrics.pixel_to_coord(world_pos)
        if coord is None:
            self.board_renderer.set_hover(None, False)
            return

        if coord != self._hover_cache_coord:
            board_copy = copy.deepcopy(self.board)
            is_legal = board_copy.play_move(coord[0], coord[1], self.current_player)
            self._hover_cache_coord = coord
            self._hover_cache_valid = is_legal

        self.board_renderer.set_hover(coord, self._hover_cache_valid)

    # --------------------------------------------------
    # Render
    # --------------------------------------------------

    def render(self, surface):
        surface.fill(self.bg_color)
        if self.board_renderer:
            self.board_renderer.render(surface)

    def render_ui(self, screen):
        self.btn_quit.render(screen)
        self.btn_pass.render(screen)

        # fonts (UI only, no scaling)
        font_main = theme.get_font("display", 28)
        font_name = theme.get_font("display", 22)
        font_score = theme.get_font("display", 18)

        p1 = self.game_config.get("player1_name", "Player 1")
        p2 = self.game_config.get("player2_name", "Player 2")

        # --------------------
        # PLAYERS (LEFT / RIGHT)
        # --------------------

        # LEFT - Black
        screen.blit(
            font_name.render(f"{p1} (Black)", True, theme.TEXT_PRIMARY),
            (20, 80)
        )

        cap_black = self.board.captured_white
        screen.blit(
            font_score.render(f"Captured: {cap_black} × ⚪", True, theme.TEXT_MUTED),
            (20, 110)
        )

        # RIGHT - White
        w, h = screen.get_size()

        name_white = font_name.render(f"{p2} (White)", True, theme.TEXT_PRIMARY)
        screen.blit(
            name_white,
            (w - name_white.get_width() - 20, h - 140)
        )

        cap_white = self.board.captured_black
        score_white = font_score.render(f"Captured: {cap_white} × ⚫", True, theme.TEXT_MUTED)
        screen.blit(
            score_white,
            (w - score_white.get_width() - 20, h - 110)
        )

        # --------------------
        # TURN TEXT — ABOVE BOARD
        # --------------------

        p = "Black" if self.current_player == Player.BLACK else "White"

        board_top_screen = self.app.world_to_screen(
            (self.board_rect.centerx, self.board_rect.top)
        )

        turn_label = font_main.render(f"Turn: {p}", True, theme.TEXT_PRIMARY)
        turn_rect = turn_label.get_rect(
            midbottom=(board_top_screen[0], board_top_screen[1] - 10)
        )
        screen.blit(turn_label, turn_rect)

        # --------------------
        # GAME OVER — BELOW BOARD
        # --------------------
        if self.game_over_modal:
            self.game_over_modal.render(screen)

        if self.statistics_modal:
            self.statistics_modal.render(screen)

    def _open_game_over_modal(self):
        self.game_over_modal = GameOverModal(
            self.app.screen.get_size(),
            self.final_score,
            on_back_to_menu=self._quit_to_menu,
            on_show_stats=self._show_statistics
        )

    def _show_statistics(self):
        from gui.widgets.statistics_modal import StatisticsModal

        self.statistics_modal = StatisticsModal(
            self.app.screen.get_size(),
            self.move_history,
            self.final_score,
            self.board,
            on_close=lambda: setattr(self, "statistics_modal", None)
        )

    # --------------------------------------------------
    # Game logic helpers
    # --------------------------------------------------

    def _pass_turn(self):
        if self.game_over:
            return

        # dacă e vs AI și e rândul AI-ului, ignorăm click-ul omului
        if self.vs_ai and self.current_player == Player.WHITE:
            return

        self.consecutive_passes += 1
        if self.consecutive_passes >= 2:
            self.game_over = True
            self.final_score = self.board.compute_score()
            self._open_game_over_modal()
            return

        self.move_history.append(("PASS", self.current_player))

        self.current_player = self.current_player.opponent()
        self._hover_cache_coord = None

        # reset timer AI ca să nu sară instant
        self.ai_timer = 0.0

    def _quit_to_menu(self):
        from gui.scenes.start_menu_scene import StartMenuScene
        self.app.scene_manager.set_scene(StartMenuScene(self.app))

    # --------------------------------------------------
    # Layout
    # --------------------------------------------------

    def _calculate_layout(self):
        w, h = self.app.render_surface.get_size()

        board_size_px = 860 * self.app.supersample
        self.board_rect = pygame.Rect(
            (w - board_size_px) // 2,
            (h - board_size_px) // 2,
            board_size_px,
            board_size_px
        )
