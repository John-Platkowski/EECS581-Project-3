# ============================================================
# Program: Reaction Minigame
# Description:
#   Implements the Reaction minigame for singleplayer and
#   multiplayer sessions. Players must wait for a green square
#   to appear and click it as quickly as possible. The game
#   consists of 10 rounds and tracks the player's current and
#   best reaction times. It also accounts for premature clicks,
#   missed clicks, and failure to click within the time limit.
#   Difficulty increases the challenge by changing the square's
#   size and spawn location. In multiplayer, players exchange
#   their best reaction times to determine the round winner.
#
# Programmer: Lena Palmieri
# Date Created: 11/13/2026
# Last Revised: 12/4/2026
#
# Revisions:
#   11/13/2026 - Created the Reaction minigame with timed
#                square generation and reaction time tracking.
#   11/27/2026 - Added difficulty scaling for square size and
#                spawn location, updated round completion and 
#                result handling, added multiplayer reaction 
#                time comparison, fixed current reaction time 
#                display and
#                removed the intermediate result waiting screen.
#   12/4/2026  - Updated multiplayer tie handling and scoring.
#
# Preconditions:
#   - A valid game instance, difficulty value, and random seed
#     must be provided during initialization.
#   - Pygame must be initialized before the minigame runs.
#   - The game surface must have sufficient dimensions to
#     display the reaction square.
#   - Multiplayer sessions must have an established network
#     connection to exchange reaction time results.
#
# Postconditions:
#   - The player completes 10 reaction attempts.
#   - Successful reaction times are recorded in milliseconds.
#   - The player's best reaction time is maintained.
#   - Unsuccessful attempts are recorded as early clicks,
#     missed clicks, or timeouts.
#   - In multiplayer, the players' best reaction times are
#     compared and the game result is updated accordingly.
#   - The minigame is marked as finished after all rounds
#     have been completed.
#
# Errors:
#   - Invalid initialization parameters may cause the minigame
#     to fail during setup.
#   - Insufficient game surface dimensions may cause errors
#     when generating random square positions.
#   - Missing opponent reaction time data may delay or prevent
#     multiplayer winner determination.
#   - Network communication failures may prevent reaction
#     time results from being exchanged.
#   - Invalid or missing game result objects may prevent
#     scores from being properly recorded.
#
# Major Blocks:
#   - Initialization: Configures fonts, round counters,
#     difficulty, timers, and reaction tracking variables.
#   - Round Management: Starts individual rounds, resets
#     timers, and determines when the game is complete.
#   - Square Generation: Creates the reaction square and
#     adjusts its size and position based on difficulty.
#   - Multiplayer Management: Exchanges reaction times,
#     compares player performance, and determines the winner.
#   - Reaction Time Tracking: Records successful reaction
#     times and maintains the player's best time.
#   - Event Handling: Processes mouse clicks and identifies
#     premature clicks, successful clicks, and missed clicks.
#   - Update: Manages waiting periods, square appearance,
#     and reaction timeouts.
#   - Rendering: Displays round information, current and best
#     reaction times, the reaction square, and final results.
# ============================================================


import pygame
import random
import time
from minigame import Minigame


class Reaction(Minigame):
    title = "Reaction"
    instructions = "Click the green square as quickly as possible!"

    def __init__(self, game, difficulty, seed):
        super().__init__(game, difficulty, seed)

        self.font = pygame.font.Font(None, 36)
        self.largeFont = pygame.font.Font(None, 48)

        self.totalRounds = 10
        self.currentRound = 1

        self.bestTime = None
        self.currentTime = None
        self.successes = 0
        self.failures = 0

        self.state = "waiting"
        self.waitTimer = 5.0
        self.resultTimer = 0.0
        self.timeoutTimer = 5.0

        self.squareSize = 100
        self.difficulty = difficulty
        self.reactionStartTime = None
        self.lastResult = ""

    def start(self):
        self.currentRound = 1
        self.reactionTimes = []
        self.bestTime = None
        self.currentTime = None

        #Jack Larson 12/4/2026
        #fix ties, default to tie and then untie when a winner is chosen
        self.result.tied = True
        
        self.startRound()

    def startRound(self):
        self.state = "waiting"
        self.waitTimer = 5.0
        self.timeoutTimer = 5.0
        self.reactionStartTime = None
        self.lastResult = ""

    # Lena Palmieri - 11/27/2026
    # Added difficulty scaling to change how the square spawns
    def spawnSquare(self):
        width, height = self.game.surface.get_size()

        if self.difficulty >= 3:
            self.squareSize = random.randint(50, 200)
        else:
            self.squareSize = 200

        center_x = width // 2
        center_y = height // 2

        # Hard difficulty spawns the square in diff spots with diff sizes
        if self.difficulty >= 3:
            rand_x = random.randint(max(0, center_x - 300), min(width - self.squareSize, center_x + 300))
            rand_y = random.randint(max(0, center_y - 200), min(height - self.squareSize, center_y + 200))

        # Medium diffculty spawns the square in diff spots with the same size
        elif self.difficulty >= 2:
            rand_x = random.randint(max(0, center_x - 200), min(width - self.squareSize, center_x + 200))
            rand_y = random.randint(max(0, center_y - 100), min(height - self.squareSize, center_y + 100))

        # Easy diffculty spawns the square in the same place with the same size
        else:
            rand_x = center_x - self.squareSize // 2
            rand_y = center_y - self.squareSize // 2

        self.square = pygame.Rect(rand_x, rand_y, self.squareSize, self.squareSize)

    # Lena Palmieri - 11/27/2026
    # This method now handles the game end and result showing state
    def finishRound(self, result):
        self.lastResult = result

        if self.currentRound < self.totalRounds:
            self.currentRound += 1
            self.startRound()
        else:
            self.state = "game_over"
            if not self.game.session.isSingle():
                self.game.session.send({"type": "reaction_time", "time": self.bestTime})
                self.determineWin()
            self.finish(True)

    # Lena Palmieri - 11/27/2026
    # Sends the opponents best reaction time to compare and determine winner
    def handleNetMessage(self, message):
        if message.get("type") == "reaction_time":
            self.opponentTime = message.get("time")
            self.determineWin()

    # Lena Palmieri - 11/27/2026
    # Compares the 2 players reaction times and chooses winner based on fastest time and updates score accordingly
    def determineWin(self):
        if self.bestTime is None or self.opponentTime is None:
            return
        
        #Jack Larson 12/4/2026
        #fix ties randomly picking a winner based on time
        if self.bestTime < self.opponentTime:
            self.result.tied = False
            self.result.score = 1
        elif self.bestTime == self.opponentTime:
            self.result.score = 0
        else:
            self.result.tied = False
            self.result.score = -1

        #Each client should finish themselves, this just allowed someone to get a decent score and then spam through
        #remaining tries to force the other player to have less attempts
        #self.finish()

    # Lena Palmieri - 11/27/2026
    # Fixes bug where previous time is not properly displayed
    def recordTime(self):
        reactionTime = (time.perf_counter() - self.reactionStartTime) * 1000
        self.currentTime = reactionTime

        self.successes += 1

        if self.bestTime is None or reactionTime < self.bestTime:
            self.bestTime = reactionTime

        self.finishRound(f"Reaction Time: {reactionTime:.2f} ms")

    def handleEvent(self, event):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return

        if self.state == "waiting":
            self.currentTime = "Too Early!"
            self.failures += 1
            self.finishRound("Too Early!")

        elif self.state == "ready":
            if self.square.collidepoint(event.pos):
                self.recordTime()
            else:
                self.currentTime = "Missed!"
                self.failures += 1
                self.finishRound("Missed the Square!")

    # Lena Palmieri - 11/27/2026
    # Removes the result state and instead has finishRound() handle ending the game and displaying results
    def update(self, dt):
        if self.state == "waiting":
            self.waitTimer -= dt

            if self.waitTimer <= 0:
                self.spawnSquare()
                self.state = "ready"
                self.reactionStartTime = time.perf_counter()
                self.timeoutTimer = 8.0

        elif self.state == "ready":
            self.timeoutTimer -= dt

            if self.timeoutTimer <= 0:
                self.currentTime = "Too Slow!"
                self.failures += 1
                self.finishRound("Too Slow! Time's Up!")

    # Lena Palmieri - 11/27/2026
    # Removed the 5 second waiting screen in between each round that displays what occured in the previous round and instead displays the previously recorded time and if the square was clicked too early/late no previous time is displayed
    def draw(self, surface):
        surface.fill((30, 30, 50))

        # Round counter
        roundText = self.font.render(
            f"Round {self.currentRound}/{self.totalRounds}",
            True,
            (255, 255, 255)
        )
        surface.blit(roundText, (20, 20))

        # Current time
        if self.currentTime is None:
            currentDisplay = ""
        elif isinstance(self.currentTime, str):
            currentDisplay = self.currentTime
        else:
            currentDisplay = f"{self.currentTime:.2f} ms"

        currentText = self.font.render(
            f"Current Time: {currentDisplay}",
            True,
            (255, 255, 255)
        )
        surface.blit(currentText, (20, 65))

        # Best time
        bestDisplay = (
            f"{self.bestTime:.2f} ms"
            if self.bestTime is not None
            else "--:--"
        )

        bestText = self.font.render(
            f"Best Time: {bestDisplay}",
            True,
            (255, 220, 0)
        )
        surface.blit(bestText, (20, 105))
        self.gameInfo.draw(surface, self.game.session)
        # Main game area
        if self.state == "waiting":
            message = self.largeFont.render(
                "Wait for the square...",
                True,
                (255, 255, 255)
            )
            surface.blit(message, message.get_rect(center=(surface.get_width() // 2, surface.get_height() // 2)))

        elif self.state == "ready":
            pygame.draw.rect(surface, (0, 255, 0), self.square)

            timerText = self.font.render(
                f"Time left: {self.timeoutTimer:.1f}s",
                True,
                (255, 255, 255)
            )
            surface.blit(timerText, (20, 150))

        elif self.state == "game_over":

            results = [
                "Game Complete!",
                f"Best Time: {self.bestTime}"           ]

            for i, line in enumerate(results):
                text = self.font.render(line, True, (255, 255, 255))
                surface.blit(
                    text,
                    text.get_rect(center=(400, 210 + i * 45))
                )
