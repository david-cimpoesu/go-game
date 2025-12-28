# gui/layout/metrics.py

import pygame


class BoardMetrics:
    """
    Un contract stabil pentru layout:

    - rect: zona în WORLD pixels în care desenăm board-ul (include textura + grid + stones)
    - grid_size: 9/13/19
    - margin: padding intern până la prima linie de grid
    - cell: distanța (px) între două intersecții consecutive
    """

    def __init__(self, board_rect: pygame.Rect, grid_size: int):
        self.board_rect = pygame.Rect(board_rect)
        self.rect = self.board_rect  # alias pentru compatibilitate
        self.grid_size = int(grid_size)

        # Margin intern: proporțional cu board-ul, dar clamp-uit.
        # Important: trebuie să fie suficient pentru stones să nu fie tăiate.
        base = int(min(self.rect.width, self.rect.height) * 0.06)
        self.margin = max(24, min(base, 80))

        # cell size (grid_size-1 intervale între intersecții)
        usable_w = self.rect.width - 2 * self.margin
        usable_h = self.rect.height - 2 * self.margin
        usable = min(usable_w, usable_h)

        if self.grid_size < 2:
            raise ValueError("grid_size must be >= 2")

        self.cell = usable / (self.grid_size - 1)

        # dacă rect nu e perfect pătrat, centrează zona de grid în interior
        grid_px = self.cell * (self.grid_size - 1)
        self.grid_origin_x = self.rect.left + (self.rect.width - grid_px) / 2.0
        self.grid_origin_y = self.rect.top + (self.rect.height - grid_px) / 2.0

    def coord_to_pixel(self, row: int, col: int) -> tuple[int, int]:
        """(row,col) -> (x,y) în WORLD pixels (centrul intersecției)."""
        x = self.grid_origin_x + col * self.cell
        y = self.grid_origin_y + row * self.cell
        return int(round(x)), int(round(y))

    def pixel_to_coord(self, pos: tuple[int, int]) -> tuple[int, int] | None:
        """WORLD pixel -> (row,col) dacă e aproape de o intersecție."""
        x, y = pos

        # coordonate relative față de origin-ul gridului
        rx = (x - self.grid_origin_x) / self.cell
        ry = (y - self.grid_origin_y) / self.cell

        col = int(round(rx))
        row = int(round(ry))

        if not (0 <= row < self.grid_size and 0 <= col < self.grid_size):
            return None

        # toleranță: nu acceptăm click-uri foarte departe de intersecție
        px, py = self.coord_to_pixel(row, col)
        tol = self.cell * 0.45
        if abs(x - px) <= tol and abs(y - py) <= tol:
            return row, col

        return None
