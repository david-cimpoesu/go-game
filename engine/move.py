from dataclasses import dataclass
from enum import Enum


class Player(Enum):
    BLACK = "B"
    WHITE = "W"

    def opponent(self) -> "Player":
        return Player.BLACK if self == Player.WHITE else Player.WHITE


@dataclass(frozen=True)
class Move:
    row: int
    col: int
    player: Player
