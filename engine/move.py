# engine/move.py
from dataclasses import dataclass
from enum import Enum


class Player(Enum):
    BLACK = "B"
    WHITE = "W"

    def opponent(self) -> "Player":
        return Player.BLACK if self == Player.WHITE else Player.WHITE


@dataclass(frozen=True)
class Move:
    row: int | None
    col: int | None
    player: Player
    is_pass: bool = False

    def to_dict(self):
        return {
            "row": self.row,
            "col": self.col,
            "player": self.player.name,
            "is_pass": self.is_pass,
        }

    @staticmethod
    def from_dict(d):
        return Move(
            row=d.get("row"),
            col=d.get("col"),
            player=Player[d["player"]],
            is_pass=bool(d.get("is_pass", False)),
        )
