import asyncio
import random
import math


class MinimaxAgent:
    WEIGHTS = (
        (100, -20, 10, 5, 5, 10, -20, 100),
        (-20, -50, -2, -2, -2, -2, -50, -20),
        (10, -2, 1, 1, 1, 1, -2, 10),
        (5, -2, 1, 0, 0, 1, -2, 5),
        (5, -2, 1, 0, 0, 1, -2, 5),
        (10, -2, 1, 1, 1, 1, -2, 10),
        (-20, -50, -2, -2, -2, -2, -50, -20),
        (100, -20, 10, 5, 5, 10, -20, 100),
    )

    def __init__(self, player="B", depth=3):
        if player not in ("B", "W"):
            raise ValueError("player must be 'B' or 'W'")
        if depth < 1:
            raise ValueError("depth must be at least 1")
        self.player = player
        self.depth = depth
        self.nodes_visited = 0

    def get_move(self, game):
        self.nodes_visited = 0
        if game.current_player != self.player:
            return None
        legal_moves = game.get_valid_moves(self.player)
        if not legal_moves:
            return None

        best_move = legal_moves[0]
        best_score = -math.inf
        alpha, beta = -math.inf, math.inf
        for move in legal_moves:
            state = game.clone()
            state.make_move(*move, self.player)
            score = self._search(state, self.depth - 1, alpha, beta)
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, best_score)
        return best_move

    async def get_move_async(self, game):
        self.nodes_visited = 0
        if game.current_player != self.player:
            return None
        legal_moves = game.get_valid_moves(self.player)
        if not legal_moves:
            return None

        best_move = legal_moves[0]
        best_score = -math.inf
        alpha, beta = -math.inf, math.inf
        for move in legal_moves:
            state = game.clone()
            state.make_move(*move, self.player)
            score = await self._search_async(state, self.depth - 1, alpha, beta)
            if score > best_score:
                best_score, best_move = score, move
            alpha = max(alpha, best_score)
        return best_move

    def _evaluate(self, game):
        if game.is_terminal():
            scores = game.get_score()
            difference = scores[self.player] - scores["W" if self.player == "B" else "B"]
            return difference * 10000

        opponent = "W" if self.player == "B" else "B"
        positional = sum(
            self.WEIGHTS[row][col]
            * (1 if cell == self.player else -1 if cell == opponent else 0)
            for row, cells in enumerate(game.grid)
            for col, cell in enumerate(cells)
        )
        mobility = len(game.get_valid_moves(opponent)) - len(game.get_valid_moves(self.player)) 
        scores = game.get_score()
        disc_difference = scores[self.player] - scores[opponent]
        return positional + disc_difference - 5*mobility

    def _search(self, game, depth, alpha, beta):
        self.nodes_visited += 1
        if depth == 0 or game.is_terminal():
            return self._evaluate(game)

        maximizing = game.current_player == self.player
        moves = game.get_valid_moves(game.current_player)
        if not moves:
            passed = game.clone()
            passed.current_player = "W" if game.current_player == "B" else "B"
            return self._search(passed, depth - 1, alpha, beta)

        if maximizing:
            value = -math.inf
            for move in moves:
                state = game.clone()
                state.make_move(*move, game.current_player)
                value = max(value, self._search(state, depth - 1, alpha, beta))
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value

        value = math.inf
        for move in moves:
            state = game.clone()
            state.make_move(*move, game.current_player)
            value = min(value, self._search(state, depth - 1, alpha, beta))
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value

    async def _search_async(self, game, depth, alpha, beta):
        self.nodes_visited += 1
        await asyncio.sleep(0)
        if depth == 0 or game.is_terminal():
            return self._evaluate(game)

        maximizing = game.current_player == self.player
        moves = game.get_valid_moves(game.current_player)
        if not moves:
            passed = game.clone()
            passed.current_player = "W" if game.current_player == "B" else "B"
            return await self._search_async(passed, depth - 1, alpha, beta)

        if maximizing:
            value = -math.inf
            for move in moves:
                state = game.clone()
                state.make_move(*move, game.current_player)
                value = max(
                    value,
                    await self._search_async(state, depth - 1, alpha, beta),
                )
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value

        value = math.inf
        for move in moves:
            state = game.clone()
            state.make_move(*move, game.current_player)
            value = min(
                value,
                await self._search_async(state, depth - 1, alpha, beta),
            )
            beta = min(beta, value)
            if alpha >= beta:
                break
        return value


class RandomBot:
    def __init__(self, name="RandomBot", player=None):
        self.name = name
        self.player = player
        self.nodes_visited = 1

    def get_move(self, game):
        if game.current_player != self.player:
            return None
        moves = game.get_valid_moves(self.player)
        return random.choice(moves) if moves else None
