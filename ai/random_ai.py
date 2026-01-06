import random
from engine.board import Board
from engine.move import Player


class RandomAI:
    def __init__(self, player: Player):
        self.player = player

    def choose_move(self, board: Board):
        legal_moves = board.get_legal_moves(self.player)
        if not legal_moves:
            return None
        return random.choice(legal_moves)
