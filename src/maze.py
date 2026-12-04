
# Joshua Lin - November 12, 2026
# Implements the Maze minigame, including maze display and player navigation.
# Handles directional movement, collision detection, and destination completion.

import pygame
from minigame import Minigame
from mazeGenerator import generateMaze


class Maze(Minigame):
    title = "Maze"
    instructions = "Navigate through the maze and reach the destination!"

    def __init__(self, game, difficulty, seed):
        super().__init__(game, difficulty, seed)

        self.cellSize = 30
        self.font = pygame.font.Font(None, 32)

        # Dimensions must stay odd for the generator
        self.rows = min(11 + 2 * (difficulty - 1), 21)
        self.cols = min(11 + 4 * (difficulty - 1), 41)

        # Generate the maze
        self.maze = generateMaze(self.rows, self.cols, seed)

        # Find player starting position and destination
        self.playerPosition = self.findStart()
        self.opponentPosition = self.playerPosition
        self.destination = self.findDestination()
        self.portals = [(x, y) for y, row in enumerate(self.maze) for x, cell in enumerate(row) if cell == 4]

    # Finds the starting position in the maze
    def findStart(self):
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == 2:
                    return (x, y)

        return None

    # Finds the destination in the maze
    def findDestination(self):
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                if cell == 3:
                    return (x, y)

        return None

    def handleEvent(self, event):
        if event.type == pygame.KEYDOWN and not self.finished:
            if event.key == pygame.K_UP:
                self.move(0, -1)
            elif event.key == pygame.K_DOWN:
                self.move(0, 1)
            elif event.key == pygame.K_LEFT:
                self.move(-1, 0)
            elif event.key == pygame.K_RIGHT:
                self.move(1, 0)

    # Moves the player if the destination tile is traversable
    def move(self, dx, dy):
        newX = self.playerPosition[0] + dx
        newY = self.playerPosition[1] + dy

        # Prevent movement outside the maze
        if not (0 <= newX < self.cols and 0 <= newY < self.rows):
            return

        # Prevent movement through walls
        if self.maze[newY][newX] == 1:
            return

        self.playerPosition = (newX, newY)

        # Portals come in pairs; stepping on one jumps to the other
        if self.playerPosition in self.portals and len(self.portals) == 2:
            self.playerPosition = self.portals[1 - self.portals.index(self.playerPosition)]

        if not self.game.session.isSingle():
            self.game.session.send({"type": "maze_position", "position": self.playerPosition})

        # Check whether the player reached the destination
        if self.playerPosition == self.destination:
            self.finish()

    #Jack Larson 11/24/2026
    #Network other player ghost
    def handleNetMessage(self, message):
        if message.get("type") == "maze_position":
            self.opponentPosition = message.get("position")

    def draw(self, surface):
        surface.fill((30, 30, 50))

        # Shrink cells so larger mazes still fit the window (leaving room for the info bar)
        self.cellSize = max(4, min(30, surface.get_width() // self.cols, (surface.get_height() - 60) // self.rows))

        # Center the maze within the game window
        mazeWidth = self.cols * self.cellSize
        mazeHeight = self.rows * self.cellSize
        offsetX = (surface.get_width() - mazeWidth) // 2
        offsetY = (surface.get_height() - mazeHeight) // 2

        # Draw each maze cell
        for y in range(self.rows):
            for x in range(self.cols):
                rect = pygame.Rect(
                    offsetX + x * self.cellSize,
                    offsetY + y * self.cellSize,
                    self.cellSize,
                    self.cellSize
                )

                if self.maze[y][x] == 1:
                    color = (50, 50, 50)       # Wall
                elif self.maze[y][x] == 4:
                    color = (160, 60, 220)     # Portal
                else:
                    color = (220, 220, 220)    # Path

                pygame.draw.rect(surface, color, rect)
                pygame.draw.rect(surface, (100, 100, 100), rect, 1)

        # Draw destination
        destinationRect = pygame.Rect(
            offsetX + self.destination[0] * self.cellSize,
            offsetY + self.destination[1] * self.cellSize,
            self.cellSize,
            self.cellSize
        )
        pygame.draw.rect(surface, (0, 200, 0), destinationRect)

        #Jack Larson 11/24/2026
        #Add other player ghost
        if not self.game.session.isSingle():
            # Draw other player
            # Draw other player as a smaller circle inside the current tile
            playerCenter = (
                offsetX + self.opponentPosition[0] * self.cellSize + self.cellSize // 2,
                offsetY + self.opponentPosition[1] * self.cellSize + self.cellSize // 2
            )

            pygame.draw.circle(
                surface,
                (255, 100, 50),
                playerCenter,
                self.cellSize // 3
            )

        # Draw player
        # Draw player as a smaller circle inside the current tile
        playerCenter = (
            offsetX + self.playerPosition[0] * self.cellSize + self.cellSize // 2,
            offsetY + self.playerPosition[1] * self.cellSize + self.cellSize // 2
        )

        pygame.draw.circle(
            surface,
            (50, 100, 255),
            playerCenter,
            self.cellSize // 3
        )


        elapsed = (pygame.time.get_ticks() - self.startTime) / 1000


        if not self.result.completed or elapsed % 1 > 0.5:

            if self.result.completed and elapsed >= self.result.time:
                elapsed = self.result.time

            timerText = self.font.render(
                f"Time: {elapsed:.2f}s", True, (255, 255, 255)
            )
            surface.blit(timerText, (10, 10))
        self.gameInfo.draw(surface, self.game.session)
