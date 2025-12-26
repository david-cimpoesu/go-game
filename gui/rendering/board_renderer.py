# gui/rendering/board_renderer.py

import pygame
import os

from gui.rendering import theme


class BoardRenderer:
    def __init__(self, board, metrics):
        self.board = board
        self.metrics = metrics
        self.last_move = None
        self.hover_coord = None
        self.hover_valid = False

        # -------- load assets --------
        assets_path = os.path.join(
            os.path.dirname(__file__),
            "..", "..", "assets"
        )

        self.board_img = pygame.image.load(
            os.path.join(assets_path, "board.png")
        ).convert_alpha()

        self.black_img = pygame.image.load(
            os.path.join(assets_path, "black.png")
        ).convert_alpha()

        self.white_img = pygame.image.load(
            os.path.join(assets_path, "white.png")
        ).convert_alpha()

        # -------- scale assets --------
        board_size_px = self.metrics.board_rect.width
        self.board_img = pygame.transform.smoothscale(
            self.board_img,
            (board_size_px, board_size_px)
        )

        stone_size = int(self.metrics.cell_size * 0.86)
        self.black_img = pygame.transform.smoothscale(
            self.black_img,
            (stone_size, stone_size)
        )
        self.white_img = pygame.transform.smoothscale(
            self.white_img,
            (stone_size, stone_size)
        )

        self.stone_radius = stone_size // 2

    # ==================================================

    def set_last_move(self, coord):
        self.last_move = coord

    def set_hover(self, coord, is_valid):
        self.hover_coord = coord
        self.hover_valid = is_valid

    # ==================================================

    def render(self, surface):
        self._draw_board(surface)
        self._draw_grid(surface)
        self._draw_stones(surface)
        self._draw_last_move(surface)
        self._draw_hover(surface)

    # ==================================================

    def _draw_board(self, surface):
        surface.blit(self.board_img, self.metrics.board_rect)

    def _draw_grid(self, surface):
        n = self.metrics.grid_size
        for i in range(n):
            start = self.metrics.coord_to_pixel(i, 0)
            end = self.metrics.coord_to_pixel(i, n - 1)
            pygame.draw.line(surface, theme.GRID_COLOR, start, end, 2)

            start = self.metrics.coord_to_pixel(0, i)
            end = self.metrics.coord_to_pixel(n - 1, i)
            pygame.draw.line(surface, theme.GRID_COLOR, start, end, 2)

    def _draw_stones(self, surface):
        n = self.metrics.grid_size
        for r in range(n):
            for c in range(n):
                val = self.board.grid[r][c]
                if val == ".":
                    continue

                img = self.black_img if val == "B" else self.white_img
                pos = self.metrics.coord_to_pixel(r, c)
                rect = img.get_rect(center=pos)
                surface.blit(img, rect)

    def _draw_last_move(self, surface):
        if not self.last_move:
            return
        r, c = self.last_move
        pos = self.metrics.coord_to_pixel(r, c)
        pygame.draw.circle(
            surface,
            theme.LAST_MOVE_COLOR,
            pos,
            int(self.stone_radius * 0.35),
            2
        )

    def _draw_hover(self, surface):
        if not self.hover_coord:
            return

        r, c = self.hover_coord
        pos = self.metrics.coord_to_pixel(r, c)

        color = (
            theme.HOVER_LEGAL_COLOR
            if self.hover_valid
            else theme.HOVER_ILLEGAL_COLOR
        )

        radius = int(self.stone_radius * 0.9)
        hover = pygame.Surface(
            (radius * 2 + 8, radius * 2 + 8),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            hover,
            color,
            (hover.get_width() // 2, hover.get_height() // 2),
            radius
        )

        surface.blit(hover, hover.get_rect(center=pos))
