"""
Random-move AI player.
"""

import random
from engine.board import Board
from engine.move import Player


class RandomAI:
    """
    Simple AI that picks a random legal move.
    """

    def __init__(self, player: Player):
        """Initializes the AI for a given player."""
        self.player = player

    def choose_move(self, board: Board):
        """Chooses a random legal move or returns None if none exist."""
        legal_moves = board.get_legal_moves(self.player)
        if not legal_moves:
            return None
        return random.choice(legal_moves)
