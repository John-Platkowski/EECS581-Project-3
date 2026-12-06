# ============================================================
# Program: Game Entry Point
# Description:
#   Serves as the entry point for the game. Creates the Game
#   object and starts the main game loop when the program is
#   run directly.
#
# Programmer: Tyler Oswald
# Date Created: 11/5/2026
# Last Revised: 11/5/2026
#
# Revisions:
#   11/5/2026  - Created the entry point that starts the main
#                game loop.
#
# Preconditions:
#   - Pygame must be installed.
#   - The game module and its dependencies must be available
#     in the src directory.
#
# Postconditions:
#   - The game window is opened and the main game loop runs
#     until the player closes the window.
#   - Pygame is shut down when the game loop ends.
#
# Errors:
#   - Missing pygame or game modules raise an ImportError at
#     startup.
#   - Errors raised during the game loop are not handled here
#     and end the program.
#
# Major Blocks:
#   - Main: Creates the Game object and runs the game loop.
#   - Entry Check: Runs main() only when this file is executed
#     directly rather than imported.
# ============================================================

from game import Game


def main():
    Game().run()

if __name__ == "__main__":
    main()