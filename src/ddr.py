import pygame
import random
from minigame import Minigame

# John Platkowski - 12/4/2026
# DDR style arrow defense minigame
class DDR(Minigame):
    title = "Arrow Defense"
    instructions = "Use the arrow keys to turn your shield and block every arrow!"

    # Direction an arrow comes FROM, and the key that faces the shield that way
    directions = {
        "up": ((0, -1), pygame.K_UP),
        "down": ((0, 1), pygame.K_DOWN),
        "left": ((-1, 0), pygame.K_LEFT),
        "right": ((1, 0), pygame.K_RIGHT),
    }

    def __init__(self, game, difficulty, seed):
        super().__init__(game, difficulty, seed)
        rand = random.Random(seed)

        self.speed = 150 + 30 * difficulty # pixels per second
        self.shieldRadius = 40
        self.spawnDistance = 300
        self.facing = "up"
        self.elapsed = 0.0
        self.blocked = 0

        # Generate schedule of arrows based on difficulty
        gap = max(0.35, 1.0 - 0.1 * difficulty)
        count = 8 + 4 * difficulty
        self.schedule = [(1.0 + i * gap, rand.choice(list(self.directions))) for i in range(count)]
        self.total = count
        self.arrows = [] # [direction, distance from center]

    def handleEvent(self, event):
        if event.type != pygame.KEYDOWN or self.finished:
            return
        for name, (_, key) in self.directions.items():
            if event.key == key:
                self.facing = name

    def update(self, dt):
        if self.finished:
            return
        self.elapsed += dt

        while self.schedule and self.schedule[0][0] <= self.elapsed:
            self.arrows.append([self.schedule.pop(0)[1], self.spawnDistance])

        for arrow in self.arrows[:]:
            arrow[1] -= self.speed * dt
            if arrow[1] <= self.shieldRadius:
                self.arrows.remove(arrow)
                if arrow[0] == self.facing:
                    self.blocked += 1
                    self.result.score = self.blocked
                    self.result.progress = self.blocked / self.total
                else:
                    self.finish(False)
                    return

        if not self.schedule and not self.arrows:
            self.finish(True)

    def draw(self, surface):
        surface.fill((30, 30, 50))
        cx = surface.get_width() // 2 
        cy = surface.get_height() // 2

        pygame.draw.circle(surface, (50, 100, 255), (cx, cy), 15)

        # Create bar shield in the player facing direction
        (dx, dy), _ = self.directions[self.facing]
        sx = cx + dx * self.shieldRadius
        sy = cy + dy * self.shieldRadius
        pygame.draw.line(surface, (240, 240, 240), (sx - dy * 25, sy - dx * 25), (sx + dy * 25, sy + dx * 25), 6)

        # Create arrows 
        for name, dist in self.arrows:
            (dx, dy), _ = self.directions[name]
            ax = cx + dx * dist 
            ay = cy + dy * dist
            pygame.draw.line(surface, (255, 80, 80), (ax, ay), (ax + dx * 20, ay + dy * 20), 4)
            pygame.draw.circle(surface, (255, 80, 80), (int(ax), int(ay)), 6)

        font = pygame.font.Font(None, 32)
        surface.blit(font.render(f"{self.blocked}/{self.total}", True, (255, 255, 255)), (10, 10))
        self.gameInfo.draw(surface, self.game.session)
