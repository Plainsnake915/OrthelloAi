import asyncio
import time

import pygame

from agent import MinimaxAgent, RandomBot
from model import OthelloModel


WINDOW_WIDTH = 1080
WINDOW_HEIGHT = 720
BOARD_SIZE = 640
BOARD_LEFT = 24
BOARD_TOP = 40
CELL_SIZE = BOARD_SIZE // OthelloModel.SIZE
PANEL_LEFT = 700

BACKGROUND = (237, 239, 230)
PANEL = (249, 249, 244)
BOARD_GREEN = (34, 112, 82)
GRID_GREEN = (19, 83, 61)
ACCENT = (215, 91, 63)
TEXT = (35, 44, 39)
MUTED = (105, 115, 107)
WHITE = (247, 246, 235)
BLACK = (28, 33, 30)


class PygameOthello:
    def __init__(self, black_player=None, white_player=None):
        pygame.init()
        pygame.display.set_caption("Othello")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.font = pygame.font.SysFont("Avenir Next", 22)
        self.small_font = pygame.font.SysFont("Avenir Next", 16)
        self.title_font = pygame.font.SysFont("Avenir Next", 30, bold=True)
        self.players = {"B": black_player, "W": white_player}
        self._ai_task = None
        self._generation = 0
        self.reset()

    def reset(self):
        self._invalidate_ai_search()
        self.game = OthelloModel()
        self.last_move = None
        self.status = "Black to move"

    def _invalidate_ai_search(self):
        self._generation += 1
        if self._ai_task is not None:
            self._ai_task.cancel()
            self._ai_task = None

    def _player_label(self, mark):
        player = self.players[mark]
        if player is None:
            return "Human"
        if isinstance(player, RandomBot):
            return "Random Bot"
        if isinstance(player, MinimaxAgent):
            return f"AI · depth {player.depth}"
        return player.__class__.__name__


    def _label(self, text, position, color=TEXT, font=None):
        image = (font or self.font).render(text, True, color)
        self.screen.blit(image, position)

    def draw(self):
        self.screen.fill(BACKGROUND)
        board_rect = pygame.Rect(BOARD_LEFT, BOARD_TOP, BOARD_SIZE, BOARD_SIZE)
        pygame.draw.rect(self.screen, BOARD_GREEN, board_rect, border_radius=4)

        for index in range(OthelloModel.SIZE + 1):
            offset = index * CELL_SIZE
            pygame.draw.line(
                self.screen, GRID_GREEN,
                (BOARD_LEFT + offset, BOARD_TOP),
                (BOARD_LEFT + offset, BOARD_TOP + BOARD_SIZE), 2,
            )
            pygame.draw.line(
                self.screen, GRID_GREEN,
                (BOARD_LEFT, BOARD_TOP + offset),
                (BOARD_LEFT + BOARD_SIZE, BOARD_TOP + offset), 2,
            )

        legal_moves = set(self.game.get_valid_moves())
        for row in range(OthelloModel.SIZE):
            for col in range(OthelloModel.SIZE):
                center = (
                    BOARD_LEFT + col * CELL_SIZE + CELL_SIZE // 2,
                    BOARD_TOP + row * CELL_SIZE + CELL_SIZE // 2,
                )
                mark = self.game.grid[row][col]
                if mark != OthelloModel.EMPTY:
                    fill = BLACK if mark == "B" else WHITE
                    pygame.draw.circle(self.screen, (16, 63, 47), (center[0] + 2, center[1] + 3), 27)
                    pygame.draw.circle(self.screen, fill, center, 26)
                elif (row, col) in legal_moves:
                    pygame.draw.circle(self.screen, (185, 218, 196), center, 7)
                if (row, col) == self.last_move:
                    pygame.draw.circle(self.screen, ACCENT, center, 31, 2)

        self._draw_panel()

    def _draw_panel(self):
        pygame.draw.rect(
            self.screen, PANEL,
            pygame.Rect(PANEL_LEFT, 0, WINDOW_WIDTH - PANEL_LEFT, WINDOW_HEIGHT),
        )
        self._label("OTHELLO", (PANEL_LEFT + 28, 38), font=self.title_font)
        self._label("A game of discs and patience", (PANEL_LEFT + 28, 80), MUTED, self.small_font)

        scores = self.game.get_score()
        self._label("SCORE", (PANEL_LEFT + 28, 143), MUTED, self.small_font)
        self._disc_badge("B", (PANEL_LEFT + 39, 193))
        self._label(str(scores["B"]), (PANEL_LEFT + 80, 177), font=self.title_font)
        self._disc_badge("W", (PANEL_LEFT + 142, 193))
        self._label(str(scores["W"]), (PANEL_LEFT + 183, 177), font=self.title_font)

        pygame.draw.line(self.screen, (220, 223, 214), (PANEL_LEFT + 28, 230), (WINDOW_WIDTH - 28, 230), 1)
        self._label("TURN", (PANEL_LEFT + 28, 258), MUTED, self.small_font)
        turn = self.game.current_player
        if self.game.is_terminal():
            winner = self.game.check_winner()
            turn_text = "Draw" if winner == "X" else f"{'Black' if winner == 'B' else 'White'} wins"
            accent = ACCENT
        else:
            turn_text = f"{'Black' if turn == 'B' else 'White'} to move"
            accent = TEXT
        self._label(turn_text, (PANEL_LEFT + 28, 285), accent, self.title_font)

        player_text = self._player_label(turn)
        self._label(f"Player: {player_text}", (PANEL_LEFT + 28, 333), MUTED, self.small_font)
        self._label(self.status, (PANEL_LEFT + 28, 358), MUTED, self.small_font)

        pygame.draw.line(self.screen, (220, 223, 214), (PANEL_LEFT + 28, 390), (WINDOW_WIDTH - 28, 390), 1)
        self._label("CONTROLS", (PANEL_LEFT + 28, 416), MUTED, self.small_font)
        self._label("Click a legal square", (PANEL_LEFT + 28, 448), font=self.small_font)
        self._label("R   Restart game", (PANEL_LEFT + 28, 480), font=self.small_font)
        self._label("Esc   Quit", (PANEL_LEFT + 28, 512), font=self.small_font)

    def _disc_badge(self, mark, center):
        color = BLACK if mark == "B" else WHITE
        pygame.draw.circle(self.screen, color, center, 15)
        if mark == "W":
            pygame.draw.circle(self.screen, (214, 215, 204), center, 15, 1)

    def _handle_click(self, position):
        x, y = position
        col = (x - BOARD_LEFT) // CELL_SIZE
        row = (y - BOARD_TOP) // CELL_SIZE
        if not (0 <= row < 8 and 0 <= col < 8):
            return
        if self.players[self.game.current_player] is not None:
            return
        if (row, col) not in self.game.get_valid_moves():
            return
        self._play_move(row, col)

    def _play_move(self, row, col):
        player = self.game.current_player
        self.game.make_move(row, col, player)
        self.last_move = (row, col)
        self.status = "Move played"
        if not self.game.is_terminal():
            other = "W" if player == "B" else "B"
            if self.game.current_player == player:
                self.status = f"{'White' if other == 'W' else 'Black'} passed"

    @staticmethod
    async def _choose_move(agent, game):
        start = time.perf_counter()
        if isinstance(agent, MinimaxAgent):
            move = await agent.get_move_async(game)
        else:
            move = agent.get_move(game)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return move, agent.nodes_visited, elapsed_ms

    async def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_r:
                        self.reset()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self._handle_click(event.pos)

            if not self.game.is_terminal():
                player = self.game.current_player
                agent = self.players[player]
                if agent is not None and self._ai_task is None:
                    self.draw()
                    pygame.display.flip()
                    self._generation += 1
                    self._ai_generation = self._generation
                    search_state = self.game.clone()
                    self._ai_task = asyncio.create_task(
                        self._choose_move(agent, search_state)
                    )

            if self._ai_task is not None and self._ai_task.done():
                move, nodes_visited, elapsed_ms = self._ai_task.result()
                if self._ai_generation == self._generation and move is not None:
                    self._play_move(*move)
                    self.status = f"{nodes_visited} nodes · {elapsed_ms:.1f} ms"
                self._ai_task = None

            self.draw()
            pygame.display.flip()
            await asyncio.sleep(1 / 60)

        pygame.quit()


if __name__ == "__main__":
    # Player options:
    # Human:       None
    # Random bot:  RandomBot(player="B") or RandomBot(player="W")
    # AI bot:      MinimaxAgent(player="B", depth=3) or MinimaxAgent(player="W", depth=3)

    # Change these two arguments to switch the players:
    black_player = None
    white_player = MinimaxAgent(player="W", depth=3)

    asyncio.run(
        PygameOthello(
            black_player=black_player,
            white_player=white_player,
        ).run()
    )
