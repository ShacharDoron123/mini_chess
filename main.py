import time

import game
from player import RandomPlayer,HumanPlayer,SmartAgent
from tournament import Tournament
from game import Game


def main():
    """Run a tournament between two random players and print the results and the running time."""
    #start = time.perf_counter()
    #tournament = Tournament(HumanPlayer, RandomPlayer, 1, True)
    #tournament.start_a_tournament()
    #print(f"Execution time: {time.perf_counter() - start:.2f} seconds")
    game = Game(HumanPlayer, RandomPlayer, 0.9, 1, -1, 0, True)
    game.play_game()


if __name__ == "__main__":
    main()