import pygame
from pygame.sprite import Sprite

import powerup


#Ship inherits from Sprite so both ships can go in one group and use kill()/alive()
class Ship(Sprite):
    """A class to manage one player's ship."""

    #everything that's different between the two players gets passed in,
    #so we can make as many ships as we want from the same class
    def __init__(self, ai_game, image_files, controls, starting_x_position):
        """Initialize the ship and set its starting position."""
        super().__init__() #runs Sprite's __init__ too, needed or adding the ship to a group crashes
        self.screen = ai_game.screen
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()
        self.controls = controls #Player Keys
        self.starting_x_position = starting_x_position #Where ship starts on the screen
        self.ships_left = self.settings.ship_limit #Ship's life, each ship tracks its own instead of GameStats
        self.last_shot_time = 0 #Ship's cooldown, time of this ship's last shot in milliseconds

        # Load the ship image and get its rect.
        self.image = pygame.image.load(image_files)
        self.rect = self.image.get_rect()


        #We move ship to their own starting spot instead of the center

        # Movement flags; start with a ship that's not moving.
        self.moving_right = False
        self.moving_left = False

        self.center_ship() #called last since it needs self.rect and starting_x_position

        #powerup setups
        self.powerup_message = ""
        self.powerup_message_start_time = 0


        self.last_shot_time = 0
        self.active_powerup = None
        self.powerup_start_time = 0

        self.powerup_images = {
            "shield": pygame.transform.scale(pygame.image.load("images/shield.bmp"), (50,50)),
            "double_shot": pygame.transform.scale(pygame.image.load("images/double_shot.bmp"), (50,50)),
            "speed_boost": pygame.transform.scale(pygame.image.load("images/speed_boost.bmp"), (50,50))
        }

    def center_ship(self):
        """Move the ship back to its own starting spot at the bottom of the screen."""
        #midbottom is the middle of the bottom edge of the rect
        self.rect.midbottom = (self.starting_x_position, self.screen_rect.bottom)
        #rect can only hold whole numbers but ship_speed is 1.5, so the exact position is kept as a float
        self.x = float(self.rect.x)

    def activate_powerup(self, powerup_type):
        "Active powerup for the ship"
        self.active_powerup = powerup_type
        self.powerup_start_time = pygame.time.get_ticks()

        #show message
        self.show_powerup_message(powerup_type)

    def check_powerup(self):
        """check if powerup has expired"""
        if self.active_powerup:
            current_time = pygame.time.get_ticks()

            if current_time - self.powerup_start_time >= self.settings.powerup_duration:
                self.active_powerup = None
                self.powerup_start_time = 0

    def show_powerup_message(self, powerup_type):
        """Show a message when a ship collects a powerup"""
        if powerup_type == "shield":
            self.powerup_message = "SHIELD"
        elif powerup_type == "double_shot":
            self.powerup_message = "DOUBLE SHOT"
        elif powerup_type == "speed_boost":
            self.powerup_message = "SPEED BOOST"

        self.powerup_message_start_time = pygame.time.get_ticks()


    #test 16: see if a power up message pops up after player collects a bubble
    def draw_powerup_message(self):
        """Draw powerup message above the ship"""
        if self.powerup_message:
            current_time = pygame.time.get_ticks()

            if current_time - self.powerup_message_start_time < self.settings.powerup_message_duration:
                font = pygame.font.Font("fonts/DotGothic16-Regular.ttf", 30)

                #change color based on the powerup
                if self.powerup_message == "SHIELD":
                    color = (50, 50, 250)

                elif self.powerup_message == "DOUBLE SHOT":
                    color = (255, 120, 180)

                elif self.powerup_message == "SPEED BOOST":
                    color = (255, 100, 80)

                #position the powerup
                message_image = font.render(self.powerup_message, True, color)
                message_rect = message_image.get_rect()
                message_rect.center = self.rect.center

                rotated_image = pygame.transform.rotate(message_image, -25)

                message_rect = rotated_image.get_rect()
                message_rect.midbottom = (self.rect.right + 15, self.rect.top+20)

                self.screen.blit(rotated_image, message_rect)

            else:
                self.powerup_message = ""


    #test 17: see if images are attached to the ship after collecting bubbles
    def draw_active_powerup(self):
        """Draw power up images"""
        if self.active_powerup:
            powerup_image = self.powerup_images[self.active_powerup]

            powerup_rect = powerup_image.get_rect()

            powerup_rect.centerx = self.rect.centerx
            powerup_rect.centery = self.rect.centery

            self.screen.blit(powerup_image, powerup_rect)


    def reset_powerup(self):
        """Remove all power ups"""
        self.active_powerup = None
        self.powerup_start_time = 0
        self.powerup_message = ""
        self.powerup_message_start_time = 0


    def update(self):
        """Update the ship's position based on movement flags."""
        self.check_powerup()

        #speed boost power up implementation
        #test 18: test if the speed of the ship increases after getting the speed_bost powerup
        current_speed = self.settings.ship_speed

        if self.active_powerup == "speed_boost":
            current_speed *= 3

        # Update the ship's x value, not the rect.
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += current_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= current_speed
            
        # Update rect object from self.x.
        self.rect.x = self.x

    def blitme(self):
        """Draw the ship at its current location."""
        self.screen.blit(self.image, self.rect)