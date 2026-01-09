"""
Low-level rule helpers for Go.
"""

from typing import List, Set, Tuple
from .move import Player

Coord = Tuple[int, int]


def get_neighbors(row: int, col: int, size: int) -> List[Coord]:
    """Returns all valid neighboring coordinates."""
    neighbors = []
    for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        r, c = row + dr, col + dc
        if 0 <= r < size and 0 <= c < size:
            neighbors.append((r, c))
    return neighbors


def get_group(board: List[List[str]], row: int, col: int) -> Set[Coord]:
    """Returns the connected group of the stone at the given position."""
    color = board[row][col]
    group = set()
    stack = [(row, col)]

    while stack:
        r, c = stack.pop()
        if (r, c) in group:
            continue
        group.add((r, c))
        for nr, nc in get_neighbors(r, c, len(board)):
            if board[nr][nc] == color:
                stack.append((nr, nc))

    return group


def count_liberties(board: List[List[str]], group: Set[Coord]) -> int:
    """Counts the number of liberties of a group."""
    liberties = set()
    size = len(board)

    for r, c in group:
        for nr, nc in get_neighbors(r, c, size):
            if board[nr][nc] == ".":
                liberties.add((nr, nc))

    return len(liberties)
