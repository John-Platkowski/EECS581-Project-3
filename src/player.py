# ============================================================
# Program: Player
# Description:
#   Implements the Player class, which stores a player's
#   username, ID, and remaining lives. Also handles removing
#   a life when the player loses a round.
#
# Programmer: Jack Larson
# Date Created: 11/5/2026
# Last Revised: 11/19/2026
#
# Revisions:
#   11/5/2026  - Created the Player class with a username, ID,
#                lives, and a placeholder loseLife() method.
#   11/13/2026 - Renamed the file from Player.py to player.py.
#   11/19/2026 - Added default values for the username, ID, and
#                lives, with players starting at 3 lives.
#
# Preconditions:
#   - Lives must be a positive integer.
#   - The Session class must create and manage each player.
#
# Postconditions:
#   - The player's username, ID, and lives are stored.
#   - Losing a round removes one of the player's lives.
#
# Errors:
#   - loseLife() does not end the game when lives reach zero,
#     so the Session must check remaining lives to end it.
#   - Invalid lives values may cause incorrect game over
#     checks.
#
# Major Blocks:
#   - Initialization: Stores the username, ID, and lives.
#   - Life Management: Removes a life when the player loses a
#     round.
# ============================================================

#Jack Larson 11/5/2026
#Stores information regarding a given player, as well as handles lives management.
class Player:
    #Jack Larson 11/5/2026

    #joshua - 11/19.2026
    #clear default values & initalization 
    def __init__(self, username = "Steve", userID = -1, lives = 3):
        self.userName = username
        self.userID = userID
        self.lives = lives

    #Jack Larson 11/5/2026
    #Removes a life and checks for total loss.
    #Likely called by the Session class when a minigame returns a
    #GameResult object it deems as a failure when comparing to the other players'.
    def loseLife(self):
        self.lives = self.lives - 1
        if self.lives < 1:
            #End the game somehow.
            #Dummy code to avoid error.
            1+1
