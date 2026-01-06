import copy
from typing import List, Optional

from .move import Player
from .rules import get_group, count_liberties, get_neighbors


class Board:
    def __init__(self, size: int):
        self.size = size
        self.grid: List[List[str]] = [["." for _ in range(size)] for _ in range(size)]
        self.previous_grid: Optional[List[List[str]]] = None

    def play_move(self, row: int, col: int, player: Player) -> bool:
        if not self._in_bounds(row, col):
            return False
        if self.grid[row][col] != ".":
            return False

        snapshot = copy.deepcopy(self.grid)
        self.grid[row][col] = player.value

        captured = self._apply_captures(row, col, player)

        # suicide check
        group = get_group(self.grid, row, col)
        if count_liberties(self.grid, group) == 0 and not captured:
            self.grid = snapshot
            return False

        # ko check
        if self.previous_grid == self.grid:
            self.grid = snapshot
            return False

        self.previous_grid = snapshot
        return True

    def _apply_captures(self, row: int, col: int, player: Player) -> bool:
        captured_any = False
        opponent = player.opponent().value

        for nr, nc in get_neighbors(row, col, self.size):
            if self.grid[nr][nc] == opponent:
                group = get_group(self.grid, nr, nc)
                if count_liberties(self.grid, group) == 0:
                    for r, c in group:
                        self.grid[r][c] = "."
                    captured_any = True

        return captured_any

    def _in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def __str__(self) -> str:
        header = "  " + " ".join(str(i) for i in range(self.size))
        rows = []
        for i, row in enumerate(self.grid):
            rows.append(f"{i} " + " ".join(row))
        return "\n".join([header] + rows)

    def get_legal_moves(self, player: Player) -> list[tuple[int, int]]:
        import copy

        legal_moves = []
        snapshot_grid = copy.deepcopy(self.grid)
        snapshot_prev = copy.deepcopy(self.previous_grid)

        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != ".":
                    continue

                if self.play_move(r, c, player):
                    legal_moves.append((r, c))

                # restore state
                self.grid = copy.deepcopy(snapshot_grid)
                self.previous_grid = copy.deepcopy(snapshot_prev)

        return legal_moves

    def has_any_legal_move(self, player: Player) -> bool:
        return len(self.get_legal_moves(player)) > 0
