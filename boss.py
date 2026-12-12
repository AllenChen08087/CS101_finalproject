import math
import random

import pygame


class Boss:
    """A class to manage the boss"""

    def __init__(self, ai_game):
        """Initialize the boss and set its starting position."""
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        # Load the boss image and get its rect.
        self.image = pygame.image.load('images/alien2.bmp')
        self.image = pygame.transform.scale(self.image, (200, 150))
        self.rect = self.image.get_rect()

        # Start the boss near the top center of the screen.
        #80 pixels down so the health bar fits above it
        self.rect.midtop = (self.screen_rect.centerx, 80)

        # Store a float for the boss's horizontal and vertical position.
        #rect can only hold whole numbers but the boss's speed is a random decimal
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        #boss health setup
        self.health = self.settings.boss_health

        #pick the first direction so the boss moves right away
        self._pick_new_direction()

    def _pick_new_direction(self):
        """Pick a random speed and angle for the boss."""
        #uniform() gives a random decimal between the two numbers
        #the angle is in radians, so 2 * pi is a full circle
        speed = random.uniform(self.settings.boss_min_speed, self.settings.boss_max_speed)
        angle = random.uniform(0, 2 * math.pi)

        #cos and sin split the speed into 2 parts
        #dx = how far the boss moves left/right each frame, dy = how far it moves up/down
        self.dx = speed * math.cos(angle)
        self.dy = speed * math.sin(angle)

        #start the timer for this direction
        self.move_start_time = pygame.time.get_ticks()
        self.move_duration = random.randint(self.settings.boss_min_move_time,
                                            self.settings.boss_max_move_time)

    def update(self):
        """Update the boss's position based on its random speed and angle."""

        #test 21: test if the boss moves at a random speed and angle
        #expected result: the boss keeps changing its speed and direction, turns around once hitting the boundary,
        #                 and stays in the top half of the screen

        #pick a new direction once the time is up
        current_time = pygame.time.get_ticks()
        if current_time - self.move_start_time >= self.move_duration:
            self._pick_new_direction()

        # Update the exact position of the boss.
        self.x += self.dx
        self.y += self.dy

        #boundary of the boss, subtract its size since x and y are its left and top edges
        max_x = self.screen_rect.width - self.rect.width
        min_y = 60 #leave room for the health bar
        max_y = self.screen_rect.height // 2 - self.rect.height #stay in the top half of the screen

        #changing direction of the boss once hitting the left or right boundary
        #put it back on the boundary too, so it doesn't get stuck
        if self.x < 0:
            self.x = 0
            self.dx *= -1
        elif self.x > max_x:
            self.x = max_x
            self.dx *= -1

        #changing direction of the boss once hitting the top or bottom boundary
        if self.y < min_y:
            self.y = min_y
            self.dy *= -1
        elif self.y > max_y:
            self.y = max_y
            self.dy *= -1

        # Update rect object from self.x and self.y.
        self.rect.x = self.x
        self.rect.y = self.y

    def blitme(self):
        """Draw the boss at its current location."""
        self.screen.blit(self.image, self.rect)
