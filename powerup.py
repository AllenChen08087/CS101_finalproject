import pygame
import random

import pygame.time

from ship import Ship


class PowerUp:
    """Managing poer up selection"""

    def __init__(self, ai_game, ship):
        """Initialize random powerup for ships"""
        self.settings = ai_game.settings
        self.ship = ship

        self.powerup_type = random.choice(["shield", "double_shot", "speed_boost"])

    def activate(self):
        """activate selected powerup"""
        self.ship.activate_powerup(self.powerup_type)
