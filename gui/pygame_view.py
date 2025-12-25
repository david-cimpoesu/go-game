import pygame
import pygame.gfxdraw
import os


WOOD_COLOR = (222, 184, 135)
GRID_COLOR = (40, 40, 40)

HOVER_LEGAL_COLOR = (90, 70, 50, 120)    # maroniu umbră
HOVER_ILLEGAL_COLOR = (110, 110, 110, 120)  # gri rece
LAST_MOVE_COLOR = (230, 200, 60)


class PygameView:
    def __init__(self, screen, board_size, cell_size):
        self.screen = screen
        self.board_size = board_size
        self.cell_size = cell_size
        self.margin = cell_size

        self.board_px = self.margin * 2 + self.cell_size * (board_size - 1)

        # load assets
        assets_path = os.path.join(os.path.dirname(__file__), "..", "assets")
        self.black_img = pygame.image.load(os.path.join(assets_path, "black.png")).convert_alpha()
        self.white_img = pygame.image.load(os.path.join(assets_path, "white.png")).convert_alpha()

        stone_size = int(self.cell_size * 0.88)
        self.black_img = pygame.transform.smoothscale(self.black_img, (stone_size, stone_size))
        self.white_img = pygame.transform.smoothscale(self.white_img, (stone_size, stone_size))

        self.stone_radius = stone_size // 2

    # ---------------- GRID ----------------

    def draw_board(self):
        self.screen.fill(WOOD_COLOR)

        for i in range(self.board_size):
            pos = self.margin + i * self.cell_size

            pygame.draw.line(
                self.screen,
                GRID_COLOR,
                (self.margin, pos),
                (self.margin + self.cell_size * (self.board_size - 1), pos),
                2
            )

            pygame.draw.line(
                self.screen,
                GRID_COLOR,
                (pos, self.margin),
                (pos, self.margin + self.cell_size * (self.board_size - 1)),
                2
            )

    # ---------------- STONES ----------------

    def draw_stones(self, board):
        for r in range(board.size):
            for c in range(board.size):
                value = board.grid[r][c]
                if value == ".":
                    continue

                x = self.margin + c * self.cell_size
                y = self.margin + r * self.cell_size

                img = self.black_img if value == "B" else self.white_img
                rect = img.get_rect(center=(int(x), int(y)))
                self.screen.blit(img, rect)

    # ---------------- HOVER ----------------

    def draw_hover(self, hover_pos, legal):
        if hover_pos is None:
            return

        r, c = hover_pos
        x = self.margin + c * self.cell_size
        y = self.margin + r * self.cell_size

        color = HOVER_LEGAL_COLOR if legal else HOVER_ILLEGAL_COLOR

        # aura mai mică, shadow-like
        radius = int(self.stone_radius * 0.85)

        surface = pygame.Surface(
            (radius * 2 + 8, radius * 2 + 8),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            surface,
            color,
            (surface.get_width() // 2, surface.get_height() // 2),
            radius
        )

        self.screen.blit(surface, surface.get_rect(center=(x, y)))

    # ---------------- MASTER DRAW ----------------

    def render(self, board, last_move=None, hover_pos=None, hover_legal=False):
        self.draw_board()
        self.draw_stones(board)
        self.draw_hover(hover_pos, hover_legal)
