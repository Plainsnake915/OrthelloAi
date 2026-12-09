class OthelloModel:
    SIZE = 8
    EMPTY = " "
    BLACK = "B"
    WHITE = "W"
    DIRECTIONS = (
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1),             (0, 1),
        (1, -1),  (1, 0),    (1, 1),
    )

    def __init__(self):
        self.grid = [[self.EMPTY for _ in range(self.SIZE)] for _ in range(self.SIZE)]
        self.grid[3][3] = self.WHITE
        self.grid[4][4] = self.WHITE
        self.grid[3][4] = self.BLACK
        self.grid[4][3] = self.BLACK
        self.current_player = self.BLACK

    def clone(self):
        state = OthelloModel.__new__(OthelloModel)
        state.grid = [row[:] for row in self.grid]
        state.current_player = self.current_player
        return state

    @staticmethod
    def _opponent(player):
        if player == OthelloModel.BLACK:
            return OthelloModel.WHITE
        if player == OthelloModel.WHITE:
            return OthelloModel.BLACK
        raise ValueError("player must be 'B' or 'W'")

    @classmethod
    def _in_bounds(cls, row, col):
        return 0 <= row < cls.SIZE and 0 <= col < cls.SIZE

    def _flips_for_move(self, row, col, player):
        if not self._in_bounds(row, col) or self.grid[row][col] != self.EMPTY:
            return []

        opponent = self._opponent(player)
        flips = []
        for row_step, col_step in self.DIRECTIONS:
            ray = []
            current_row, current_col = row + row_step, col + col_step
            while self._in_bounds(current_row, current_col):
                cell = self.grid[current_row][current_col]
                if cell == opponent:
                    ray.append((current_row, current_col))
                elif cell == player:
                    if ray:
                        flips.extend(ray)
                    break
                else:
                    break
                current_row += row_step
                current_col += col_step
        return flips

    def get_valid_moves(self, player=None):
        player = self.current_player if player is None else player
        self._opponent(player)
        return [
            (row, col)
            for row in range(self.SIZE)
            for col in range(self.SIZE)
            if self._flips_for_move(row, col, player)
        ]

    def make_move(self, row, col, player=None):
        player = self.current_player if player is None else player
        if player != self.current_player:
            raise ValueError(f"It is {self.current_player}'s turn")
        flips = self._flips_for_move(row, col, player)
        if not flips:
            raise ValueError(f"Illegal move at ({row}, {col})")

        self.grid[row][col] = player
        for flip_row, flip_col in flips:
            self.grid[flip_row][flip_col] = player

        opponent = self._opponent(player)
        if self.get_valid_moves(opponent):
            self.current_player = opponent
        elif self.get_valid_moves(player):
            self.current_player = player
        else:
            self.current_player = opponent

    def get_score(self):
        return {
            self.BLACK: sum(cell == self.BLACK for row in self.grid for cell in row),
            self.WHITE: sum(cell == self.WHITE for row in self.grid for cell in row),
        }

    def check_winner(self):
        if any(self.EMPTY in row for row in self.grid):
            if self.get_valid_moves(self.BLACK) or self.get_valid_moves(self.WHITE):
                return None
        scores = self.get_score()
        if scores[self.BLACK] > scores[self.WHITE]:
            return self.BLACK
        if scores[self.WHITE] > scores[self.BLACK]:
            return self.WHITE
        return "X"

    def is_terminal(self):
        return not self.get_valid_moves(self.BLACK) and not self.get_valid_moves(self.WHITE)
