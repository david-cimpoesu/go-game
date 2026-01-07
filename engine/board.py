import copy
from typing import List, Optional

from .move import Player
from .rules import get_group, count_liberties, get_neighbors


class Board:
    def __init__(self, size: int):
        self.size = size
        self.grid: List[List[str]] = [["." for _ in range(size)] for _ in range(size)]
        self.previous_grid: Optional[List[List[str]]] = None
        # --- Scoring / statistics ---
        self.captured_black = 0
        self.captured_white = 0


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
                    captured_count = len(group)

                    for r, c in group:
                        self.grid[r][c] = "."

                    # incrementam scorul corect
                    if player == Player.BLACK:
                        # Black a capturat piese albe
                        self.captured_white += captured_count
                    else:
                        # White a capturat piese negre
                        self.captured_black += captured_count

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

    def get_legal_moves(self, player: Player):
        legal_moves = []

        # snapshot complet
        snapshot_grid = [row[:] for row in self.grid]
        snapshot_prev = self.previous_grid
        snapshot_cb = self.captured_black
        snapshot_cw = self.captured_white

        for r in range(self.size):
            for c in range(self.size):
                # restaurăm starea înainte de fiecare simulare
                self.grid = [row[:] for row in snapshot_grid]
                self.previous_grid = snapshot_prev
                self.captured_black = snapshot_cb
                self.captured_white = snapshot_cw

                if self.play_move(r, c, player):
                    legal_moves.append((r, c))

        # restaurare finală sigură
        self.grid = [row[:] for row in snapshot_grid]
        self.previous_grid = snapshot_prev
        self.captured_black = snapshot_cb
        self.captured_white = snapshot_cw

        return legal_moves

    def has_any_legal_move(self, player: Player) -> bool:
        return len(self.get_legal_moves(player)) > 0

    def count_stones(self):
        black = 0
        white = 0

        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == Player.BLACK.value:
                    black += 1
                elif self.grid[r][c] == Player.WHITE.value:
                    white += 1

        return black, white

    def compute_territory(self):
        visited = set()
        black_territory = 0
        white_territory = 0

        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != ".":
                    continue
                if (r, c) in visited:
                    continue

                # flood fill pe zona goală
                stack = [(r, c)]
                region = set()
                borders = set()

                while stack:
                    cr, cc = stack.pop()
                    if (cr, cc) in region:
                        continue
                    region.add((cr, cc))

                    for nr, nc in get_neighbors(cr, cc, self.size):
                        val = self.grid[nr][nc]
                        if val == ".":
                            if (nr, nc) not in region:
                                stack.append((nr, nc))
                        else:
                            borders.add(val)

                visited |= region

                # decide cui aparține zona
                if len(borders) == 1:
                    owner = list(borders)[0]
                    if owner == Player.BLACK.value:
                        black_territory += len(region)
                    elif owner == Player.WHITE.value:
                        white_territory += len(region)

        return black_territory, white_territory

    def compute_score(self):
        visited = set()
        size = self.size

        territory_black = 0
        territory_white = 0

        def neighbors(r, c):
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size:
                    yield nr, nc

        for r in range(size):
            for c in range(size):
                if self.grid[r][c] != ".":
                    continue
                if (r, c) in visited:
                    continue

                # flood fill pe zona goală
                stack = [(r, c)]
                visited.add((r, c))
                region = [(r, c)]
                bordering_colors = set()

                while stack:
                    cr, cc = stack.pop()
                    for nr, nc in neighbors(cr, cc):
                        if self.grid[nr][nc] == ".":
                            if (nr, nc) not in visited:
                                visited.add((nr, nc))
                                stack.append((nr, nc))
                                region.append((nr, nc))
                        else:
                            bordering_colors.add(self.grid[nr][nc])

                # dacă zona e înconjurată de o singură culoare
                if len(bordering_colors) == 1:
                    color = list(bordering_colors)[0]
                    if color == Player.BLACK.value:
                        territory_black += len(region)
                    elif color == Player.WHITE.value:
                        territory_white += len(region)

        black_score = territory_black + self.captured_white
        white_score = territory_white + self.captured_black

        return {
            "territory": {
                "black": territory_black,
                "white": territory_white
            },
            "stones": {
                "black": 0,
                "white": 0
            },
            "captures": {
                "black": self.captured_white,
                "white": self.captured_black
            },
            "total": {
                "black": black_score,
                "white": white_score
            }
        }

    def to_dict(self):
        return {
            "size": self.size,
            "grid": [row[:] for row in self.grid],  # ".", "B", "W"
            "previous_grid": [row[:] for row in self.previous_grid] if self.previous_grid else None,
            "captured_black": self.captured_black,
            "captured_white": self.captured_white,
        }

    @staticmethod
    def from_dict(d):
        b = Board(d["size"])
        b.grid = [row[:] for row in d["grid"]]

        prev = d.get("previous_grid")
        b.previous_grid = [row[:] for row in prev] if prev else None

        b.captured_black = d.get("captured_black", 0)
        b.captured_white = d.get("captured_white", 0)
        return b
