# ============================================================
# Program: Minigame Base Class
# Description:
#   Implements the Minigame class, the base class that every
#   minigame inherits from. Stores the difficulty, random
#   seed, and GameResult for a minigame, along with the title
#   and instructions shown before it starts. Tracks when the
#   minigame starts and finishes, records the finish time,
#   and in multiplayer sends the result to the other player.
#
# Programmer: Trey Timko
# Date Created: 11/6/2026
# Last Revised: 11/19/2026
#
# Revisions:
#   11/6/2026  - Created the Minigame base class with
#                difficulty, seed, and finished values.
#   11/8/2026  - Added the minigame title and instructions, and
#                start and finish timing.
#   11/13/2026 - Added sending the game result to the other
#                player.
#   11/15/2026 - Fixed how the game result is sent over the
#                network.
#   11/19/2026 - Added the game info bar and recorded each
#                player's result in multiplayer.
#
# Preconditions:
#   - A valid game instance, difficulty value, and random seed
#     must be provided during initialization.
#   - Pygame must be initialized before a minigame is created.
#   - Subclasses must set a title and instructions, and must
#     set finished to True, usually by calling finish(), when
#     the game ends.
#   - Multiplayer sessions must have an established network
#     connection to send results.
#
# Postconditions:
#   - The minigame's start time is recorded when the countdown
#     ends.
#   - When the minigame finishes, its completion and finish
#     time are stored in the game result.
#   - In multiplayer, the result is recorded in the session and
#     sent to the other player.
#
# Errors:
#   - A subclass that never finishes keeps the round from
#     advancing.
#   - If start() is not called, the finish time is measured
#     from when pygame was initialized.
#   - Network communication failures may prevent results from
#     being sent to the other player.
#
# Major Blocks:
#   - Minigame Information: Holds the title and instructions
#     shown on the instruction screen.
#   - Initialization: Stores the difficulty, seed, result,
#     finished state, and info bar.
#   - Result Access: Returns the minigame's game result.
#   - Start: Records the start time when input is accepted.
#   - Finish: Ends the minigame, records the result, and sends
#     it to the other player in multiplayer.
# ============================================================

import pygame
import json
from screens import Screen
from gameinfo import GameInfo
from GameResult import GameResult

#Trey - 11/6/2026
#Base class for all minigames. set self.finished = True when the game ends.
#Nickan Safi 11/13/26
class Minigame(Screen):
    #John Platkowski - 11/8/2026
    #Shown on the instruction screen before the minigame starts
    title = "Minigame"
    instructions = ""

    def __init__(self, game, difficulty, seed):
        super().__init__(game)
        self.difficulty = difficulty
        self.seed = seed
        self.result = GameResult()
        self.finished = False
        self.gameInfo = GameInfo()
        self.startTime = 0

    #a getter function for the result of the game
    def getResult(self):
        return self.result

    #John Platkowski - 11/8/2026
    #Called when the countdown ends and the minigame starts accepting input
    def start(self):
        self.startTime = pygame.time.get_ticks()

    #John Platkowski - 11/8/2026
    #Ends the minigame and player finish time, timed minigames should call this
    #Nickan Safi 11/13/26: send game result over network
    def finish(self, completed=True):
        self.finished = True
        self.result.completed = completed
        if completed:
            self.result.time = (pygame.time.get_ticks() - self.startTime) / 1000

        if not self.game.session.isSingle():
            player = 0 if self.game.session.isHost else 1
            self.game.session.recordResult(player, vars(self.result))
            self.game.session.send({"type": "result", "player": player, "value": vars(self.result)})

