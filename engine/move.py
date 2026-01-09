"""
Move and player definitions.
"""

from dataclasses import dataclass
from enum import Enum


class Player(Enum):
    """
    Represents a Go player.
    """
    BLACK = "B"
    WHITE = "W"

    def opponent(self) -> "Player":
        """Returns the opposing player."""
        return Player.BLACK if self == Player.WHITE else Player.WHITE


@dataclass(frozen=True)
class Move:
    """
    Represents a move in the game.
    """
    row: int | None
    col: int | None
    player: Player
    is_pass: bool = False

    def to_dict(self):
        """Serializes the move to a dictionary."""
        return {
            "row": self.row,
            "col": self.col,
            "player": self.player.name,
            "is_pass": self.is_pass,
        }

    @staticmethod
    def from_dict(d):
        """Creates a Move from a dictionary."""
        return Move(
            row=d.get("row"),
            col=d.get("col"),
            player=Player[d["player"]],
            is_pass=bool(d.get("is_pass", False)),
        )
