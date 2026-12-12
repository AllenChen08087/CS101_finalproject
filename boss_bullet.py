import pygame
from pygame.sprite import Sprite

class BossBullet(Sprite):
    """A class to manage bullets fired from the boss."""

    def __init__(self, ai_game):
        """Create a bullet object at the boss's current position."""
        super().__init__() #runs Sprite's __init__ too, needed or adding the bullet to a group crashes
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.color = self.settings.boss_bullet_color

        # Create a bullet rect at (0, 0) and then set correct dimension.
        self.rect = pygame.Rect(0, 0, self.settings.boss_bullet_width,
            self.settings.boss_bullet_height)
        #start at the bottom middle of the boss
        self.rect.midtop = ai_game.boss.rect.midbottom

        # Store the bullet's position as a float.
        self.y = float(self.rect.y)

    def update(self):
        """Move the bullet down the screen."""
        # Update the exact position of the bullet.
        self.y += self.settings.boss_bullet_speed
        # Update the rect position.
        self.rect.y = self.y

    def draw_boss_bullet(self):
        """Draw the bullet to the screen."""
        pygame.draw.rect(self.screen, self.color, self.rect)
