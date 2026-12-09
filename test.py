from model import OthelloModel
from agent import MinimaxAgent

game = OthelloModel()
print("Initial Black valid moves:", game.get_valid_moves('B'))
expected_moves = [(2, 3), (3, 2), (4, 5), (5, 4)]
assert game.get_valid_moves('B') == expected_moves

ai = MinimaxAgent(player='B', depth=3)
best_move = ai.get_move(game)
print("AI chosen opening move:", best_move)
assert best_move in expected_moves

game.make_move(best_move[0], best_move[1], 'B')
assert game.grid[best_move[0]][best_move[1]] == 'B'
print("Board after 1 move:")
for row in game.grid:
    print(" ".join(str(cell) for cell in row))
