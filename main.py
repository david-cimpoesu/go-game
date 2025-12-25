import pygame
from gui.pygame_controller import PygameGoController


def main():
    pygame.init()
    PygameGoController(board_size=9, cell_size=52).run()


if __name__ == "__main__":
    main()
