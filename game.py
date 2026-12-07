from board import Board
from player import HumanPlayer, RandomPlayer, SmartAgent
from constants import *


class Game:
    """One game between two players, from the start until someone wins, or it is a tie.

    Game creates the board and the two players, manages the turns, and decides when the game is over.
    """

    def __init__(self, player1_type, player2_type, gamma, win_score, loose_score, tie_score, scoreboards, show_board):
        """Create a board and two players.

        player1_type, player2_type: HumanPlayer, RandomPlayer or SmartAgent (the class itself).
        gamma: the factor that makes the score smaller for every move back from the end of the game.
        win_score, loose_score, tie_score: the final score when white wins, when black wins and in a tie.
        scoreboards: the dictionary of board scores, used only by a SmartAgent.
        show_board: True to print the board and the result during the game, and False to play silently
        (the Tournament uses False, because it plays many games).
        Player 1 plays white and starts, and player 2 plays black.
        """
        self.board = Board()
        self.gamma = gamma
        self.win_score = win_score
        self.loose_score = loose_score
        self.tie_score = tie_score
        self.show_board = show_board
        self.game_history = []
        self.scoreboards = scoreboards

        self.player1 = self.create_player(player1_type,WHITE)
        self.player2 = self.create_player(player2_type,BLACK)

        self.current_player = self.player1

    def play_game(self):
        """Play the whole game, move after move.

        In every turn the legal moves of the current player are calculated once. If there are none, the game
        ends in a tie. Otherwise, the current player chooses a move from them, the board performs it, and the
        turn passes to the other player. The game also ends when a king is captured, and it ends in a tie
        after MAX_MOVES moves, so that two players cannot repeat the same moves forever.
        If show_board is True, the board and the result are printed.
        Returns WHITE or BLACK (the winner), or TIE.
        """
        self.game_history = []
        while self.board.is_king_alive(WHITE) and self.board.is_king_alive(BLACK) and len(self.game_history) < MAX_MOVES:
            if self.show_board:
                self.board.print_board()
            legal_moves = self.board.get_legal_moves(self.current_player.color)
            if len(legal_moves) == 0:
                if self.show_board:
                    print("It's a tie!")
                self.update_scores()
                return TIE, self.game_history
            move = self.current_player.get_player_move(legal_moves)
            from_pos, to_pos = move
            self.board.perform_move(from_pos, to_pos)
            self.game_history.append([self.board.get_str(), 0])
            if self.current_player == self.player1:
                self.current_player = self.player2
            else:
                self.current_player = self.player1

        if self.board.is_king_alive(WHITE) and self.board.is_king_alive(BLACK):
            if self.show_board:
                self.board.print_board()
                print("It's a tie! Max moves reached")
            self.update_scores()
            return TIE, self.game_history


        if not self.board.is_king_alive(WHITE):
            if self.show_board:
                self.board.print_board()
                print(f"Player {BLACK} won!")
            self.update_scores()
            return BLACK, self.game_history
        else:
            if self.show_board:
                self.board.print_board()
                print(f"Player {WHITE} won!")
            self.update_scores()
            return WHITE, self.game_history

    def update_scores(self):
        """Give a score to every board in the game history, according to the result of the game.

        The last board gets the final score: win_score if white won, loose_score if black won, or tie_score
        if both kings are still alive. Going backwards, every earlier board gets the score of the board after
        it multiplied by gamma, so boards that are closer to the end get a stronger score.
        A high score is good for white. If show_board is True, the history is printed.

        Used by play_game.
        """
        if self.board.is_king_alive(WHITE) and self.board.is_king_alive(BLACK):
            score = self.tie_score
        elif self.board.is_king_alive(WHITE):
            score = self.win_score
        else:
            score = self.loose_score

        self.game_history[-1][1] = score

        for i in range(len(self.game_history) - 2, -1, -1):
            self.game_history[i][1] = self.game_history[i + 1][1] * self.gamma
        if self.show_board:
            print(self.game_history)

    def create_player(self, player_type, color):
        """Create a player of the given type.

        player_type: HumanPlayer, RandomPlayer or SmartAgent (the class itself).
        color: WHITE or BLACK.
        The SmartAgent also gets the dictionary of board scores. Any other type becomes a RandomPlayer.
        Returns the new player.
        """
        if player_type == HumanPlayer:
            return HumanPlayer(color, self.board)
        elif player_type == SmartAgent:
            return SmartAgent(color, self.board, self.scoreboards)
        else:
            return RandomPlayer(color, self.board)