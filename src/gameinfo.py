# ============================================================
# Program: Game Info Bar
# Description:
#   Implements the GameInfo class, which draws an information
#   bar in the top right corner of the screen. The bar shows
#   the current section number, the difficulty, and the
#   remaining lives of each player in the session.
#
# Programmer: Trey Timko
# Date Created: 11/6/2026
# Last Revised: 11/19/2026
#
# Revisions:
#   11/6/2026  - Created the game info display showing the
#                section number, difficulty, and player lives.
#   11/19/2026 - Changed the display to a single bar in the top
#                right corner with a background.
#
# Preconditions:
#   - Pygame and its font module must be initialized before a
#     GameInfo object is created.
#   - A valid session with a round number, difficulty, and
#     list of players must be provided when drawing.
#
# Postconditions:
#   - The info bar is drawn on top of the current screen.
#   - The bar is sized to fit all of the displayed information.
#
# Errors:
#   - A session missing the round number, difficulty, or
#     players causes an error when drawing.
#   - A narrow game surface may cut off the left side of the
#     info bar.
#
# Major Blocks:
#   - Initialization: Sets up the font, padding, and colors.
#   - Rendering: Builds the info text, sizes the bar, and draws
#     the background and text.
# ============================================================

import pygame

#Trey - 11/6/2026
#Draws the games info bar in the corner of the screen
class GameInfo:
    def __init__(self):
        self.font = pygame.font.SysFont(None, 22)
        self.padding = 10
        self.backgroundColor = (30, 30, 30)
        self.textColor = (255, 255, 255)

    #Draws the info bar
    def draw(self, surface, session):
        info = [
            f"Section: {session.roundNumber}",
            f"Difficulty: {session.difficulty}"
        ]

        for player in session.players:
            info.append(f"{player.userName}: {player.lives} Lives")

        #Render each piece of information
        texts = [self.font.render(item, True, self.textColor) for item in info]

        #Calculate bar dimensions
        width = sum(text.get_width() for text in texts)
        width += self.padding * (len(texts) + 1)
        height = max(text.get_height() for text in texts) + self.padding * 2

        #Draw background
        bar = pygame.Rect(surface.get_width() - width - 10, 10, width, height)
        pygame.draw.rect(surface, self.backgroundColor, bar, border_radius=6)

        #Draw information horizontally
        x = bar.x + self.padding
        y = bar.y + self.padding

        for text in texts:
            surface.blit(text, (x, y))
            x += text.get_width() + self.padding
