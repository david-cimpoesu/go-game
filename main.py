from engine.board import Board
from engine.move import Player


def print_section(title: str):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60 + "\n")


def test_basic_placement():
    print_section("TEST 1: Basic stone placement")

    board = Board(5)
    board.play_move(2, 2, Player.BLACK)
    board.play_move(2, 3, Player.WHITE)

    print(board)


def test_invalid_move_occupied():
    print_section("TEST 2: Invalid move on occupied position")

    board = Board(5)
    board.play_move(1, 1, Player.BLACK)

    success = board.play_move(1, 1, Player.WHITE)
    print("Expected INVALID ->", "OK" if success else "INVALID")
    print(board)


def test_simple_capture():
    print_section("TEST 3: Simple capture")

    board = Board(5)

    board.play_move(2, 2, Player.WHITE)
    board.play_move(2, 1, Player.BLACK)
    board.play_move(1, 2, Player.BLACK)
    board.play_move(2, 3, Player.BLACK)
    board.play_move(3, 2, Player.BLACK)

    print(board)
    print("White stone at (2,2) should be captured.")


def test_multi_stone_capture():
    print_section("TEST 4: Multi-stone capture")

    board = Board(5)

    board.play_move(2, 2, Player.WHITE)
    board.play_move(2, 3, Player.WHITE)

    board.play_move(1, 2, Player.BLACK)
    board.play_move(1, 3, Player.BLACK)
    board.play_move(2, 1, Player.BLACK)
    board.play_move(2, 4, Player.BLACK)
    board.play_move(3, 2, Player.BLACK)
    board.play_move(3, 3, Player.BLACK)

    print(board)
    print("White group should be captured.")


def test_suicide_move():
    print_section("TEST 5: Suicide move")

    board = Board(5)

    board.play_move(1, 2, Player.BLACK)
    board.play_move(2, 1, Player.BLACK)
    board.play_move(2, 3, Player.BLACK)
    board.play_move(3, 2, Player.BLACK)

    success = board.play_move(2, 2, Player.WHITE)
    print("Expected INVALID (suicide) ->", "OK" if success else "INVALID")
    print(board)


def test_ko_rule_real():
    print_section("TEST 6: Ko rule (REAL recapture test)")

    board = Board(5)

    # Set up classic ko shape
    board.play_move(1, 2, Player.BLACK)
    board.play_move(2, 1, Player.BLACK)
    board.play_move(2, 3, Player.BLACK)
    board.play_move(3, 2, Player.BLACK)

    board.play_move(2, 2, Player.WHITE)

    # Black captures white stone at (2,2)
    board.play_move(1, 1, Player.WHITE)   # filler move
    board.play_move(2, 2, Player.BLACK)

    print("After BLACK capture (ko position):")
    print(board)

    # White tries immediate recapture → should be KO
    success = board.play_move(2, 2, Player.WHITE)
    print("Expected INVALID (ko) ->", "OK" if success else "INVALID")
    print(board)


def main():
    test_basic_placement()
    test_invalid_move_occupied()
    test_simple_capture()
    test_multi_stone_capture()
    test_suicide_move()
    test_ko_rule_real()


if __name__ == "__main__":
    main()
