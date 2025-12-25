import copy
import pygame

from engine.board import Board
from engine.move import Player
from gui.pygame_view import PygameView


class PygameGoController:
    """
    Phase 2 controller (pygame):

    - gestionează engine-ul (Board)
    - gestionează input (mouse)
    - calculează mutări legale (fără a modifica engine-ul)
    - păstrează last_move
    - transmite stare către view
    """

    def __init__(self, board_size: int = 9, cell_size: int = 52):
        # ---------------- pygame ----------------
        pygame.init()

        self.cell_size = cell_size
        self.margin = cell_size
        self.board_size = board_size

        width = self.margin * 2 + self.cell_size * (board_size - 1)
        height = self.margin * 2 + self.cell_size * (board_size - 1)

        self.screen = pygame.display.set_mode(
            (width, height),
            pygame.SCALED | pygame.RESIZABLE
        )
        pygame.display.set_caption("Go - Phase 2 (pygame)")

        self.clock = pygame.time.Clock()
        self.running = True

        # ---------------- engine ----------------
        self.board = Board(board_size)
        self.current_player = Player.BLACK

        self.last_move: tuple[int, int] | None = None

        # ---------------- view ----------------
        self.view = PygameView(
            screen=self.screen,
            board_size=board_size,
            cell_size=cell_size
        )

        # ---------------- hover ----------------
        self.hover_pos: tuple[int, int] | None = None
        self.hover_legal: bool = False

    # ==========================================================
    # MAIN LOOP
    # ==========================================================

    def run(self):
        while self.running:
            self._handle_events()
            self._render()
            self.clock.tick(60)

        pygame.quit()

    # ==========================================================
    # EVENTS
    # ==========================================================

    def _handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            elif event.type == pygame.MOUSEMOTION:
                self._handle_mouse_motion(event.pos)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self._handle_mouse_click(event.pos)

    def _handle_mouse_motion(self, pos):
        coord = self._pixel_to_coord(pos)
        if coord is None:
            self.hover_pos = None
            self.hover_legal = False
            return

        r, c = coord

        if self.board.grid[r][c] != ".":
            self.hover_pos = None
            self.hover_legal = False
            return

        self.hover_pos = (r, c)

        board_copy = copy.deepcopy(self.board)
        self.hover_legal = board_copy.play_move(r, c, self.current_player)

    def _handle_mouse_click(self, pos):
        coord = self._pixel_to_coord(pos)
        if coord is None:
            return

        r, c = coord
        success = self.board.play_move(r, c, self.current_player)

        if success:
            self.last_move = (r, c)
            self.current_player = self.current_player.opponent()
            self.hover_pos = None
            self.hover_legal = False

    # ==========================================================
    # RENDER
    # ==========================================================

    def _render(self):
        self.view.render(
            board=self.board,
            last_move=self.last_move,
            hover_pos=self.hover_pos,
            hover_legal=self.hover_legal
        )
        pygame.display.flip()

    # ==========================================================
    # UTILS
    # ==========================================================

    def _pixel_to_coord(self, pos):
        x, y = pos
        m = self.margin
        cs = self.cell_size

        col = round((x - m) / cs)
        row = round((y - m) / cs)

        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            ix = m + col * cs
            iy = m + row * cs

            # toleranță ca să nu prindem click-uri aiurea
            if abs(x - ix) <= cs * 0.45 and abs(y - iy) <= cs * 0.45:
                return row, col

        return None
