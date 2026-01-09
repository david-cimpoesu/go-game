"""
Main gameplay scene.

Handles input, rendering, move flow (PvP/PvE), undo/redo, saving/loading,
and end-of-game modals.
"""

# gui/scenes/game_scene.py

import copy
import pygame
import random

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
from gui.rendering import theme


class GameScene(BaseScene):
    """
    Scene responsible for running a Go match and all related UI/flow.
    """

    def __init__(self, app, game_config):
        """Initializes the scene with a given game configuration."""
        super().__init__(app)
        self.game_config = game_config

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

        self.undo_stack = []
        self.redo_stack = []
        self.btn_undo = None
        self.btn_redo = None

        # UI (screen-space)
        self.btn_pass = None
        self.btn_quit = None
        self.confirm_modal = None

        self.vs_ai = False
        self.ai_player = None
        self.ai_timer = 0.0
        self._suppress_ai_move = False

        self.statistics_modal = None

        self._bg_image = pygame.image.load(
            theme.asset_path("backgrounds", "game_background.png")
        ).convert()

    # --------------------------------------------------
    # Scene lifecycle
    # --------------------------------------------------

    def on_enter(self):
        """Builds initial match state and UI when the scene becomes active."""
        n = int(self.game_config["board_size"])

        # engine board
        self.board = Board(size=n)

        # RESET state complet
        self.current_player = Player.BLACK
        self.last_move = None
        self._hover_cache_coord = None
        self._hover_cache_valid = False
        self.ai_timer = 0.0

        self.undo_stack.clear()
        self.redo_stack.clear()
        self.confirm_modal = None
        self.statistics_modal = None
        self.game_over_modal = None

        self.consecutive_passes = 0
        self.game_over = False
        self.final_score = None
        self.move_history = []

        # AI setup
        self.vs_ai = self.game_config.get("vs_ai", False)
        if self.vs_ai:
            self.ai_player = RandomAI(Player.WHITE)
        else:
            self.ai_player = None

        # layout in WORLD coords (render_surface space)
        self._calculate_layout()

        self.metrics = BoardMetrics(self.board_rect, n)
        self.board_renderer = BoardRenderer(self.board, self.metrics)

        # UI buttons in SCREEN coords (not scaled)
        self._build_ui()

    def on_resize(self, size):
        """Rebuilds UI on window resize."""
        self._build_ui()

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def _build_ui(self):
        """Builds screen-space UI buttons."""
        sw, sh = self.app.screen.get_size()

        margin = 20
        btn_w = 120
        btn_h = 44
        gap = 10

        # Grid 2x2 în dreapta-sus:
        # [ Pass ] [ Quit ]
        # [ Undo ] [ Redo ]

        total_w = btn_w * 2 + gap
        start_x = sw - total_w - margin
        start_y = margin

        # Row 1
        self.btn_pass = Button(
            rect=(start_x, start_y, btn_w, btn_h),
            text="Pass",
            font_key="display",
            font_size=22,
            on_click=self._pass_turn
        )

        self.btn_quit = Button(
            rect=(start_x + btn_w + gap, start_y, btn_w, btn_h),
            text="Quit",
            font_key="display",
            font_size=22,
            on_click=self._request_quit
        )

        # Row 2
        y2 = start_y + btn_h + gap

        self.btn_undo = Button(
            rect=(start_x, y2, btn_w, btn_h),
            text="Undo",
            font_key="display",
            font_size=22,
            on_click=self._undo
        )

        self.btn_redo = Button(
            rect=(start_x + btn_w + gap, y2, btn_w, btn_h),
            text="Redo",
            font_key="display",
            font_size=22,
            on_click=self._redo
        )

    # --------------------------------------------------
    # Events
    # --------------------------------------------------

    def handle_event(self, event):
        """Handles keyboard/mouse input and routes events to active UI."""
        if self.confirm_modal:
            self.confirm_modal.handle_event(event)
            return

        if self.statistics_modal:
            self.statistics_modal.handle_event(event, pygame.mouse.get_pos())
            return

        if self.game_over_modal:
            self.game_over_modal.handle_event(event)
            return

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._request_quit()
            elif event.key == pygame.K_p:
                self._pass_turn()

            mods = pygame.key.get_mods()
            if event.key == pygame.K_z and (mods & pygame.KMOD_CTRL):
                self._undo()
                return
            if event.key == pygame.K_y and (mods & pygame.KMOD_CTRL):
                self._redo()
                return

        # UI events (screen-space)
        if hasattr(event, "pos"):
            mouse_pos = event.pos
            self.btn_quit.handle_event(event, mouse_pos)
            self.btn_pass.handle_event(event, mouse_pos)
            self.btn_undo.handle_event(event, mouse_pos)
            self.btn_redo.handle_event(event, mouse_pos)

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
            self._push_undo_point()

            success = self.board.play_move(r, c, self.current_player)
            if not success:
                self.undo_stack.pop()
                return

            # success:
            self.last_move = (r, c)
            self.board_renderer.set_last_move(self.last_move)

            self.ai_timer = 0.0
            self.move_history.append(Move(r, c, self.current_player))

            self.board_renderer.set_hover(None, False)
            self._hover_cache_coord = None

            self.current_player = self.current_player.opponent()
            self.consecutive_passes = 0

    # --------------------------------------------------
    # Update
    # --------------------------------------------------

    def update(self, dt):
        """Updates hover state and performs AI moves when applicable."""
        if self.game_over or not self.metrics:
            return

        # -----------------------------
        # AI TURN
        # -----------------------------
        if self.vs_ai and self.current_player == Player.WHITE and not self.game_over:
            if self._suppress_ai_move:
                self._suppress_ai_move = False
                return

            self.ai_timer += dt
            if self.ai_timer >= 1.0:
                self.ai_timer = 0.0

                if self.consecutive_passes == 1:

                    if random.random() < 0.7:
                        self._suppress_ai_move = True
                        self._pass_turn(from_ai=True)
                        self._hover_cache_coord = None
                        return
                    # altfel AI continuă și încearcă să joace ceva

                # AI joacă normal
                move = self.ai_player.choose_move(self.board)

                if move is None:
                    self._pass_turn(from_ai=True)
                else:
                    r, c = move

                    self._push_undo_point()
                    success = self.board.play_move(r, c, Player.WHITE)
                    if not success:
                        self.undo_stack.pop()
                        return

                    self.last_move = (r, c)
                    self.board_renderer.set_last_move(self.last_move)

                    self.current_player = Player.BLACK
                    self.consecutive_passes = 0
                    self.move_history.append(Move(r, c, Player.WHITE))

                self._hover_cache_coord = None

            return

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
        """Renders world-space elements."""
        theme.draw_background_cover(surface,self._bg_image)
        if self.board_renderer:
            self.board_renderer.render(surface)

    def render_ui(self, screen):
        """Renders screen-space UI and active modals."""
        if self.confirm_modal:
            self.confirm_modal.render(screen)

        self.btn_undo.render(screen)
        self.btn_redo.render(screen)

        self.btn_quit.render(screen)
        self.btn_pass.render(screen)

        # fonts (UI only, no scaling)
        font_main = theme.get_font("pretty", 35)
        font_name = theme.get_font("pretty", 35)
        font_score = theme.get_font("display", 18)

        p1 = self.game_config.get("player1_name", "Player 1")
        p2 = self.game_config.get("player2_name", "Player 2")

        # --------------------
        # PLAYERS (LEFT / RIGHT)
        # --------------------

        # LEFT - Black
        screen.blit(
            font_name.render(f"{p1} (Black)", True, theme.TEXT_LIGHT),
            (40, 40)
        )

        cap_black = self.board.captured_white
        screen.blit(
            font_name.render(f"Captured - {cap_black}", True, theme.TEXT_LIGHT),
            (40, 90)
        )

        # RIGHT - White
        w, h = screen.get_size()

        name_white = font_name.render(f"{p2} (White)", True, theme.TEXT_LIGHT)
        screen.blit(
            name_white,
            (w - name_white.get_width() - 20, h - 130)
        )

        cap_white = self.board.captured_black
        score_white = font_name.render(f"Captured - {cap_white} ", True, theme.TEXT_LIGHT)
        screen.blit(
            score_white,
            (w - score_white.get_width() - 20, h - 90)
        )

        # --------------------
        # TURN TEXT — ABOVE BOARD
        # --------------------

        p = "Black" if self.current_player == Player.BLACK else "White"

        board_top_screen = self.app.world_to_screen(
            (self.board_rect.centerx, self.board_rect.top)
        )

        turn_label = font_main.render(f"Turn - {p}", True, theme.TEXT_LIGHT)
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
        """Creates and opens the game over modal."""
        self.game_over_modal = GameOverModal(
            self.app.screen.get_size(),
            self.final_score,
            on_back_to_menu=self._quit_to_menu,
            on_show_stats=self._show_statistics,
            on_save=lambda: self._save_session(is_finished=True)

        )

    def _show_statistics(self):
        """Opens the statistics modal."""
        from gui.widgets.statistics_modal import StatisticsModal

        self.statistics_modal = StatisticsModal(
            self.app.screen.get_size(),
            self.move_history,
            self.final_score,
            self.board,
            on_close=lambda: setattr(self, "statistics_modal", None)
        )

    def _request_quit(self):
        """Requests quitting and shows the confirm modal."""
        from gui.widgets.confirm_modal import ConfirmModal

        def do_save_and_quit():
            self._save_session(is_finished=self.game_over)
            self.confirm_modal = None
            self._quit_to_menu()

        def do_quit_no_save():
            self.confirm_modal = None
            self._quit_to_menu()

        self.confirm_modal = ConfirmModal(
            self.app.screen.get_size(),
            title="Quit Game",
            message="Save progress before quitting?",
            yes_text="Save",
            no_text="Don't Save",
            on_yes=do_save_and_quit,
            on_no=do_quit_no_save
        )

    def _save_session(self, is_finished: bool):
        """Saves the current session state via the app save manager."""
        # preview minimal (poți îmbogăți ulterior)
        preview = {
            "board_size": self.board.size,
            "moves": len(self.move_history),
            "black_score": (self.final_score or {}).get("total", {}).get("black", 0),
            "white_score": (self.final_score or {}).get("total", {}).get("white", 0),
            "player1_name": self.game_config.get("player1_name", "Player 1"),
            "player2_name": self.game_config.get("player2_name", "Player 2"),
        }

        self.app.save_manager.save_new(
            state=self.get_state_dict(),
            preview=preview,
            is_finished=is_finished
        )

    # --------------------------------------------------
    # Game logic helpers
    # --------------------------------------------------

    def _pass_turn(self, from_ai=False):
        """Passes the current turn and handles game-end on consecutive passes."""

        if self.game_over:
            return

        # 🔥 Blochează DOAR click-ul jucătorului, NU și pass-ul AI-ului
        if self.vs_ai and self.current_player == Player.WHITE and not from_ai:
            return

        self._push_undo_point()

        # 1. Înregistrează PASS-ul
        self.move_history.append(("PASS", self.current_player))

        self.consecutive_passes += 1

        # 2. Verifică dacă e al doilea pass consecutiv
        if self.consecutive_passes >= 2:
            self.game_over = True
            self.final_score = self.board.compute_score()
            self._open_game_over_modal()
            return

        # 3. Continuă jocul normal
        self.current_player = self.current_player.opponent()
        self._hover_cache_coord = None

        self.ai_timer = 0.0
        self.last_move = None
        self.board_renderer.set_last_move(None)


    def _quit_to_menu(self):
        """Returns to the start menu scene."""
        from gui.scenes.start_menu_scene import StartMenuScene
        self.app.scene_manager.set_scene(StartMenuScene(self.app))

    def get_state_dict(self):
        """Serializes the current scene state to a dictionary."""
        return {
            "board": self.board.to_dict(),
            "move_history": [self._serialize_history_item(m) for m in self.move_history],
            "current_player": self.current_player.name,
            "consecutive_passes": self.consecutive_passes,
            "game_over": self.game_over,
            "final_score": self.final_score,
            "vs_ai": self.vs_ai,
            "last_move": self.last_move,  # ✅ ADD
        }

    def load_state_dict(self, d):
        """Loads scene state from a dictionary."""
        self.board = Board.from_dict(d["board"])
        self.move_history = [self._deserialize_history_item(x) for x in d.get("move_history", [])]
        self.current_player = Player[d["current_player"]]
        self.consecutive_passes = d.get("consecutive_passes", 0)
        self.game_over = d.get("game_over", False)
        self.final_score = d.get("final_score", None)
        self.vs_ai = d.get("vs_ai", False)
        self.last_move = d.get("last_move", None)

        if self.vs_ai:
            self.ai_player = RandomAI(Player.WHITE)
        else:
            self.ai_player = None

        # IMPORTANT: reconstruim renderer-ul pe noul board
        if self.metrics:
            self.board_renderer = BoardRenderer(self.board, self.metrics)

        # dacă jocul încărcat e terminat, redeschidem modalul
        if self.game_over and self.final_score and not self.game_over_modal:
            self._open_game_over_modal()

    def _serialize_history_item(self, item):
        """Serializes a move history item."""
        # PASS: ("PASS", Player.BLACK)
        if isinstance(item, tuple) and item[0] == "PASS":
            _, player = item
            return {"type": "pass", "player": player.name}

        # Move
        return {"type": "move", "data": item.to_dict()}

    def _deserialize_history_item(self, d):
        """Deserializes a move history item."""
        t = d.get("type")
        if t == "pass":
            return ("PASS", Player[d["player"]])

        # move
        return Move.from_dict(d["data"])

    def _snapshot(self):
        """Takes a snapshot of the current state for undo/redo."""
        return self.get_state_dict()

    def _restore(self, state):
        """Restores a previously saved state snapshot."""
        self.statistics_modal = None
        self.game_over_modal = None
        self.ai_timer = 0.0
        self.load_state_dict(state)
        if self.board_renderer:
            self.board_renderer.set_last_move(self.last_move)

    def _undo(self):
        """Performs an undo if possible."""
        if not self.undo_stack:
            return

        self.redo_stack.append(self._snapshot())
        state = self.undo_stack.pop()
        self._restore(state)

        if self.vs_ai:
            self._suppress_ai_move = True

    def _redo(self):
        """Performs a redo if possible."""
        if not self.redo_stack:
            return

        self.undo_stack.append(self._snapshot())
        state = self.redo_stack.pop()
        self._restore(state)

        # PvE: redo simetric (2 plies)
        if self.vs_ai and self.current_player == Player.WHITE and self.redo_stack:
            self.undo_stack.append(self._snapshot())
            state = self.redo_stack.pop()
            self._restore(state)

    def _push_undo_point(self):
        """Pushes a new undo checkpoint and clears redo history."""
        self.undo_stack.append(self._snapshot())
        self.redo_stack.clear()

    # --------------------------------------------------
    # Layout
    # --------------------------------------------------

    def _calculate_layout(self):
        """Computes the board layout in render-surface (world) coordinates."""
        w, h = self.app.render_surface.get_size()

        board_size_px = 860 * self.app.supersample
        self.board_rect = pygame.Rect(
            (w - board_size_px) // 2,
            (h - board_size_px) // 2,
            board_size_px,
            board_size_px
        )
