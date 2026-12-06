# ============================================================
# Program: Game Session Manager
# Description:
#   Implements the Session class, which manages the overall
#   state and progression of a game session. Handles player
#   initialization, game mode selection, minigame selection,
#   round progression, difficulty scaling, and player lives.
#   Also manages multiplayer communication, result tracking,
#   player synchronization, and session connections.
#
# Programmer: Lena Palmieri
# Date Created: 11/6/2026
# Last Revised: 12/4/2026
#
# Revisions:
#   11/6/2026  - Created the Session class to manage players,
#                minigames, and round progression.
#   11/8/2026  - Added online session hosting functionality.
#   11/19/2026 - Updated minigame selection to use a dictionary
#                of minigame classes.
#   11/20/2026 - Added multiplayer result processing and
#                synchronized player lives.
#   12/4/2026  - Added difficulty scaling, player identification,
#                and session disconnection/reset functionality.
#
# Preconditions:
#   - Required Player, Server, Minigame, and GameResult modules
#     must be available.
#   - A valid game mode must be selected before starting a session.
#   - Multiplayer sessions must establish a valid connection
#     before network communication occurs.
#   - Minigame classes must follow the expected class interface.
#
# Postconditions:
#   - Players are initialized according to the selected game mode.
#   - A randomized sequence of minigames is available.
#   - Round progression and difficulty are updated appropriately.
#   - Player lives and game results are synchronized when applicable.
#   - The session can determine whether the game has ended.
#   - Connections and session state can be reset when disconnected.
#
# Errors:
#   - Missing or invalid player, minigame, or result objects may
#     cause session initialization or processing errors.
#   - Network connection failures may prevent multiplayer
#     communication or synchronization.
#   - Invalid player indexes may cause errors when accessing
#     player information.
#   - Empty or invalid result data may prevent correct result
#     processing.
#
# Major Blocks:
#   - Initialization: Establishes session variables, player
#     storage, minigame classes, and result tracking.
#   - Difficulty Management: Calculates difficulty based on
#     the current round number.
#   - Player Management: Adds players and initializes player
#     objects based on the selected game mode.
#   - Round Management: Starts sessions, advances rounds,
#     and checks whether the session has ended.
#   - Minigame Management: Randomly selects minigames from
#     the available minigame classes.
#   - Network Management: Hosts, disconnects, and communicates
#     with multiplayer sessions.
#   - Result Management: Records results, compares players,
#     updates lives, and determines whether the session continues.
# ============================================================

from player import Player
from network import Server
from rps import RPS
from maze import Maze
from reaction import Reaction
from minesweeper import Minesweeper
from pizzacutting import PizzaCutting
from simon import Simon
from ddr import DDR
import random
from GameResult import GameResult

# Lena Palmieri - 11/6/2026

# This class manages the game sessions
class Session:
    def __init__(self):
        self.connection = None
        self.sessionSize = 6
        self.players = []
        self.minigames = [] #list with random order of event games
        self.server = ""
        self.roundNumber = 0
        self.single = False
        self.gameMode = ""

        self.pendingResults = {}
        self.lastResults = {}
        self.isHost = False
        self.rematchReady = set()


        # Trey - 11/6/2026
        # Names of every minigame that can be selected for a section

        # Joshua - 11/19/2026
        #moved to be hash that is the list of classes. 
        self.minigame_classes = {
            "RPS": RPS,
            "Maze": Maze,
            "Reaction": Reaction,
            "Minesweeper": Minesweeper,
            "Pizza Cutting": PizzaCutting,
            "Simon": Simon,
            "DDR": DDR,
        }
    # John - 12/04/2026
    # Difficulty rises with each completed section
    @property # This allows difficulty to be accessed as an attribute; do not access difficulty as a method
    def difficulty(self):
        return max(1, self.roundNumber)

    # Add players to the session
    def addPlayer(self, player):
        self.players.append(player)

    # Start a new session
    def start(self, sessionSize = 6):
        self.sessionSize = sessionSize
        self.players = []
        self.roundNumber = 1
        self.minigames = []
        self.clearResults()
        self.lastResults = {}
        self.rematchReady = set()

        player1 = Player("Player 1", 0, 3)
        self.addPlayer(player1)

        if not self.single:
            player2 = Player("Player 2", 1, 3)
            self.addPlayer(player2)

    def isSingle(self):
        return self.single

    # Advance to the next round
    def nextRound(self):
        if self.roundNumber < self.sessionSize:
            self.roundNumber += 1
            return True
        
        return False

    # Check whether the session has finished
    def isOver(self):
        return self.roundNumber >= self.sessionSize

    # Set the selected game mode
    def setGameMode(self, gameMode):
        self.gameMode = gameMode
        self.single = (gameMode == "single_player")

    # John Platkowski - 11/8/2026
    # Creates an online session by opening a server for the other player to join
    def host(self):
        self.server = Server()

    #Tyler - 12/4/2026
    #Closes socket and resets states 
    def disconnect(self):
        if self.server:
            self.server.close()
        elif self.connection:
            self.connection.close()
        self.server = ""
        self.connection = None
        self.clearResults()
        self.lastResults = {}
        self.rematchReady = set()

    #Tyler 12/4/2026
    #This is used to find out if the player is the host
    def getPlayerID(self):
        return 0 if self.isHost or self.single else 1
    
    #Tyler Oswald - 11/13/2026
    #Sends a message to other player session
    def send(self, message):
        if self.connection:
            self.connection.send(message)

    # Trey - 11/6/2026 & joshua - 11/19/2026
    # Randomly select the minigame for the current section and return its name
    def pickMinigame(self):
        if not self.minigames:
            self.minigames = random.sample(
                list(self.minigame_classes.keys()),
                len(self.minigame_classes)
            )
        return self.minigames.pop()


    #Joshua & Nickan 11/19/2026
    #handles the results of a game
    def processResults(self, result_a, result_b):
        if result_a < result_b:
            self.players[0].loseLife()
        elif result_b < result_a:
            self.players[1].loseLife()

        #Jack Larson 11/20/2026 Networked lives
        self.send({
            "type": "set_lives",
            "player": 0,
            "value": self.players[0].lives
        })
        self.send({
            "type": "set_lives",
            "player": 1,
            "value": self.players[1].lives
        })

        if any(player.lives <= 0 for player in self.players):
            return False

        return self.nextRound()

    def recordResult(self, player, result):
        if isinstance(result, dict):
            result = GameResult(**result)
        self.pendingResults[player] = result
        self.lastResults[player] = result
        
    #Jack Larson 11/20/2026 Networked lives
    def setLives(self, player, lives):
        self.players[player].lives = lives

    def hasAllResults(self):
        return all(player in self.pendingResults for player in range(len(self.players)))

    def clearResults(self):
        self.pendingResults = {}
