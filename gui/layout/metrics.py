# gui/layout/metrics.py

import pygame


class BoardMetrics:
    def __init__(self, board_rect: pygame.Rect, grid_size: int):
        """
        board_rect: rect-ul FIX (în pixeli) în care desenăm board-ul
        grid_size: 9 / 13 / 19
        """
        self.board_rect = board_rect
        self.grid_size = grid_size

        self.margin = 0
        self.cell_size = 0
        self.stone_radius = 0

        self._calculate()

    def _calculate(self):
        """
        Calculează spacing-ul și dimensiunea pietrelor
        """
        usable = min(self.board_rect.width, self.board_rect.height)
        self.margin = usable * 0.05
        self.cell_size = (usable - 2 * self.margin) / (self.grid_size - 1)
        self.stone_radius = self.cell_size * 0.45

    # =========================
    # Coord mapping
    # =========================
    def coord_to_pixel(self, row: int, col: int):
        """
        Coord engine (row, col) → pixel center
        """
        x = self.board_rect.left + self.margin + col * self.cell_size
        y = self.board_rect.top + self.margin + row * self.cell_size
        return int(x), int(y)

    def pixel_to_coord(self, pos):
        """
        Pixel → coord board (row, col) sau None dacă e în afara board-ului
        """
        x, y = pos

        x_rel = x - (self.board_rect.left + self.margin)
        y_rel = y - (self.board_rect.top + self.margin)

        if x_rel < -self.cell_size / 2 or y_rel < -self.cell_size / 2:
            return None

        col = round(x_rel / self.cell_size)
        row = round(y_rel / self.cell_size)

        if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
            return row, col

        return None
