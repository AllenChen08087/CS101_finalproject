import pygame
import random
from pygame.sprite import Sprite


class Bubble(Sprite):
    """A class that manages powerup bubbles"""

    def __init__(self, ai_game):
        """Initilize bubble and set its starting position"""
        super().__init__()

        self.screen = ai_game.screen
        self.settings = ai_game.settings

        #image setup
        self.image = pygame.image.load("images/bubble.bmp")
        self.image = pygame.transform.scale(self.image, (90, 80))
        self.rect = self.image.get_rect()

        #start the bubble at random position along the top
        self.rect.x = random.randint(0, self.settings.screen_width - self.rect.width)
        self.rect.y = 0

        # Store the bubble's position as a float.
        self.y = float(self.rect.y)

    def update(self):
        """Move the bubble down the screen."""
        self.y += self.settings.bubble_speed
        self.rect.y = self.y

