import os
import pygame
from gui.rendering import theme
from engine.move import Player


class BoardRenderer:
    def __init__(self, board, metrics):
        self.board = board
        self.metrics = metrics

        # -------------------------------
        # LOAD ASSETS (STRICT)
        # -------------------------------
        board_path = theme.asset_path("board.png")
        black_path = theme.asset_path("black.png")
        white_path = theme.asset_path("white.png")

        if not os.path.exists(board_path):
            raise FileNotFoundError(f"Missing asset: {board_path}")
        if not os.path.exists(black_path):
            raise FileNotFoundError(f"Missing asset: {black_path}")
        if not os.path.exists(white_path):
            raise FileNotFoundError(f"Missing asset: {white_path}")

        self.board_img = pygame.image.load(board_path).convert_alpha()
        self.black_img = pygame.image.load(black_path).convert_alpha()
        self.white_img = pygame.image.load(white_path).convert_alpha()

        # -------------------------------
        # SCALE BOARD IMAGE TO RECT
        # -------------------------------
        self.board_img = pygame.transform.smoothscale(
            self.board_img,
            (metrics.board_rect.width, metrics.board_rect.height)
        )

        # -------------------------------
        # SCALE STONES BASED ON CELL SIZE
        # -------------------------------
        stone_size = int(metrics.cell * 0.92)

        self.black_img = pygame.transform.smoothscale(
            self.black_img, (stone_size, stone_size)
        )
        self.white_img = pygame.transform.smoothscale(
            self.white_img, (stone_size, stone_size)
        )

        self._black_rect = self.black_img.get_rect()
        self._white_rect = self.white_img.get_rect()

        # hover state ONLY
        self.hover_coord = None
        self.hover_legal = False

        self.last_move = None

    # -------------------------------
    # API CALLED BY GameScene
    # -------------------------------
    def set_hover(self, coord, legal):
        self.hover_coord = coord
        self.hover_legal = legal

    # -------------------------------
    # MAIN RENDER
    # -------------------------------
    def render(self, surface):
        # board background
        surface.blit(self.board_img, self.metrics.board_rect.topleft)

        self._draw_grid(surface)
        self._draw_stones(surface)
        self._draw_last_move(surface)
        self._draw_hover(surface)

    # -------------------------------
    # GRID
    # -------------------------------
    def _draw_grid(self, surface):
        n = self.board.size

        # grosime adaptivă, dar stabilă
        thickness = max(2, int(self.metrics.cell * 0.06))

        for i in range(n):
            # vertical
            start = self.metrics.coord_to_pixel(0, i)
            end = self.metrics.coord_to_pixel(n - 1, i)
            pygame.draw.aaline(surface, theme.GRID_COLOR, start, end)
            pygame.draw.line(surface, theme.GRID_COLOR, start, end, thickness)

            # horizontal
            start = self.metrics.coord_to_pixel(i, 0)
            end = self.metrics.coord_to_pixel(i, n - 1)
            pygame.draw.aaline(surface, theme.GRID_COLOR, start, end)
            pygame.draw.line(surface, theme.GRID_COLOR, start, end, thickness)

    # -------------------------------
    # STONES (PNG ONLY)
    # -------------------------------
    def _draw_stones(self, surface):
        n = self.board.size

        for r in range(n):
            for c in range(n):
                val = self.board.grid[r][c]

                if val == ".":  # empty
                    continue

                center = self.metrics.coord_to_pixel(r, c)

                if val == Player.BLACK.value:  # "B"
                    self._black_rect.center = center
                    surface.blit(self.black_img, self._black_rect)

                elif val == Player.WHITE.value:  # "W"
                    self._white_rect.center = center
                    surface.blit(self.white_img, self._white_rect)

    # -------------------------------
    # HOVER (PREVIEW ONLY)
    # -------------------------------
    def _draw_hover(self, surface):
        if self.hover_coord is None:
            return

        r, c = self.hover_coord

        # NU desenăm hover peste pietre existente
        if self.board.grid[r][c] != ".":
            return

        center = self.metrics.coord_to_pixel(r, c)

        radius = int(self.metrics.cell * 0.45)
        color = (
            theme.HOVER_LEGAL_COLOR
            if self.hover_legal
            else theme.HOVER_ILLEGAL_COLOR
        )

        hover_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(hover_surf, color, (radius, radius), radius)

        surface.blit(
            hover_surf,
            (center[0] - radius, center[1] - radius)
        )

    def set_last_move(self, coord):
        self.last_move = coord

    def _draw_last_move(self, surface):
        if self.last_move is None:
            return

        r, c = self.last_move

        # dacă nu mai e piatră acolo (undo etc)
        if self.board.grid[r][c] == ".":
            return

        center = self.metrics.coord_to_pixel(r, c)
        radius = int(self.metrics.cell * 0.16)
        thickness = max(1, int(self.metrics.cell * 0.025))

        pygame.draw.circle(
            surface,
            (120, 180, 255),
            (int(center[0]), int(center[1])),
            radius,
            thickness
        )

