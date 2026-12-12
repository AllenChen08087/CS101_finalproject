import random
import sys
from time import sleep

import pygame
import random

from boss import Boss
from boss_bullet import BossBullet
from settings import Settings
from game_stats import GameStats
from ship import Ship
from bullet import Bullet
from alien import Alien
from ufo import Ufo
from ufo_bullet import UfoBullet
from bubble import Bubble
from powerup import PowerUp


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode(
            (self.settings.screen_width, self.settings.screen_height))
        pygame.display.set_caption("Alien Invasion")

        # Create an instance to store game statistics.
        self.stats = GameStats(self)

        #Player controls
        #each player's keys go in a dictionary, so one Ship class works for both players
        #pygame.K_... are pygame's codes for each key
        red_controls = {
            "left": pygame.K_a,
            "right": pygame.K_d,
            "fire": pygame.K_r
        }
        blue_controls = {
            "left": pygame.K_LEFT,
            "right": pygame.K_RIGHT,
            "fire": pygame.K_SPACE
        }
        width = self.settings.screen_width
        #Creating the 2 ships
        #same Ship class, just a different image, keys, and starting spot (1/3 and 2/3 across the screen)
        #the group lets us update, draw, and check collisions for both ships with one call
        #self.red_ship and self.blue_ship are kept too so _draw_lives can still find a ship after it's removed
        #test 6: test if both ships appear at the start of the game
        #expected result: a red ship at the bottom 1/3 of the way across the screen and a blue ship 2/3 of the way across
        self.ships = pygame.sprite.Group()
        self.red_ship = Ship(self, "images/ship_red.bmp", red_controls, width // 3)
        self.blue_ship = Ship(self, "images/ship_blue.bmp", blue_controls, 2 * width // 3)
        self.ships.add(self.red_ship, self.blue_ship)

        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.ufo_bullets = pygame.sprite.Group()
        self.ufo = Ufo(self)

        #boss fight setup
        #"if self.boss" is only true during the boss fight
        self.boss = None
        self.boss_bullets = pygame.sprite.Group()
        self.boss_last_shot_time = 0

        self._create_fleet()

        # Start Alien Invasion in an active state.
        self.game_active = True

        #set up end game screen
        self.font = pygame.font.Font(None, 80)
        self.lives_font = pygame.font.Font(None, 36)
        self.end_message = ""
        self.screen_rect = self.screen.get_rect()

        #cooldown timer
        self.ufo_last_shot_time = 0

        #ship crash explosion setup
        self.explosion_active = False
        self.explosion_start_time = 0
        self.explosion_duration = 700

        self.explosion_image = pygame.image.load('images/explosion.bmp')
        self.explosion_image = pygame.transform.scale(self.explosion_image, (150, 150))
        self.explosion_rect = self.explosion_image.get_rect()

        #powerup bubble setup
        self.bubbles = pygame.sprite.Group()
        self.bubble_spawn_time = pygame.time.get_ticks()
        self.bubble_cooldown = random.randint(self.settings.bubble_min_cooldown, self.settings.bubble_max_cooldown)




    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()
            
            if self.game_active:
                #check if explosion is active
                if self.explosion_active:
                    current_time = pygame.time.get_ticks()
                    if current_time - self.explosion_start_time >= self.explosion_duration:
                        self.explosion_active = False
                        self._ship_hit([self.blue_ship, self.red_ship])
                else:
                    self.ships.update() #the group calls update() on each ship
                    self._update_bullets()
                    #the boss replaces the aliens and the ufo during the boss fight
                    if self.boss:
                        self._update_boss()
                    else:
                        self._update_aliens()
                        self._update_ufo_bullets()
                        self.ufo.update()
                        self._ufo_fire_bullet()
                    self._check_ship_collision()
                    self._create_bubble()
                    self._update_bubbles()

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)

    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_q:
            sys.exit()
        #instead of hard coding the arrow keys, check the key against each ship's own controls
        #a ship that's out of lives isn't in self.ships anymore, so its keys stop doing anything
        #test 7: test if each player only controls their own ship
        #expected result: A/D only move the red ship and the left/right arrows only move the blue ship
        for ship in self.ships:
            if event.key == ship.controls["right"]:
                ship.moving_right = True
            elif event.key == ship.controls["left"]:
                ship.moving_left = True
            elif event.key == ship.controls["fire"]:
                self._fire_bullet(ship) #pass in the ship so we know who fired


    def _check_keyup_events(self, event):
        """Respond to key releases."""
        #same loop as keydown, letting go of a key stops that ship
        for ship in self.ships:
            if event.key == ship.controls["right"]:
                ship.moving_right = False
            elif event.key == ship.controls["left"]:
                ship.moving_left = False


    def _fire_bullet(self, ship):
        """Fire a bullet from the given ship if its cooldown is over."""

        #add the cooldown instead of having limit on the number of bullets
        #get_ticks() is the milliseconds since the game started
        #each ship has its own last_shot_time, so one player shooting doesn't block the other
        #test 8: test if each ship fires its own bullets with its own cooldown
        #expected result: R fires from the red ship and space fires from the blue ship,
        #                 both players can fire at the same time, and holding a fire key only shoots once per cooldown
        current_time = pygame.time.get_ticks()

        if current_time - ship.last_shot_time >= self.settings.bullets_cooldown:


            #double_shot powerup implementation
            #test 19: see if a ship can fire 2 bullets at once after getting double_bullet powerup
            if ship.active_powerup == "double_shot":
                new_bullet1 = Bullet(self, ship)
                new_bullet2 = Bullet(self, ship)

                new_bullet1.rect.x -= 15
                new_bullet2.rect.x += 15
                self.bullets.add(new_bullet1, new_bullet2)

            else:
                new_bullet = Bullet(self, ship)
                self.bullets.add(new_bullet)

            ship.last_shot_time = current_time

    def _update_bullets(self):
        """Update position of bullets and get rid of old bullets."""
        # Update bullet positions.
        self.bullets.update()

        # Get rid of bullets that have disappeared.
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        #the bullets hit the boss instead of the aliens during the boss fight
        if self.boss:
            self._check_bullet_boss_collisions()
        else:
            self._check_bullet_alien_collisions()

    def _ufo_fire_bullet(self):
        """Create a new ufo bullet and add it to the bullets group."""

        current_time = pygame.time.get_ticks()

        if current_time - self.ufo_last_shot_time >= self.settings.ufo_bullets_cooldown:
            new_bullet = UfoBullet(self)
            self.ufo_bullets.add(new_bullet)
            self.ufo_last_shot_time = current_time

    def _update_ufo_bullets(self):
        self.ufo_bullets.update()
        """Update the positions of the ufo bullets and get rid the of ones that reach the bottom"""

        #test 3: test if the ufo fires a bullet every while based on the cooldown indicated in the setting
        #expected result: the ufo fires a red and wide bullet (as indicated in the ufo_bullet file) that goes down the screen
        #                 and disappears once hitting the bottom of the screen\

        #test 4: test if the ufo bullet disappears once hitting the ship, then reset the game
        #expected result: the ufo bullet disappears when hitting the ship, the game should restart
        #                 the alien fleet, ship, and ufo should return to their original positions, and the number of ships left should decrease

        for bullet in self.ufo_bullets.copy():
            if bullet.rect.bottom >= self.settings.screen_height:
                self.ufo_bullets.remove(bullet)

        self._check_ufo_bullet_ship_collisions()

    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        # Remove any bullets and aliens that have collided.
        collisions = pygame.sprite.groupcollide(
                self.bullets, self.aliens, True, True)

        #start the boss fight once all the aliens are gone
        #check self.boss too, so only one boss gets created
        if not self.aliens and not self.boss:
            self._start_boss_fight()

    def _check_ufo_bullet_ship_collisions(self):
        """Respond to collisions between the ufo bullet and the ships"""
        #groupcollide checks every ship against every ufo bullet
        #False = keep the ships (we handle lives ourselves), True = delete the bullet that hit
        #it returns a dictionary {ship: [bullets that hit it]}, so the keys are the ships that got hit
        #test 9: test if only the ship that gets shot loses a life
        #expected result: when a ufo bullet hits one ship, only that ship's counter goes down, the other one stays the same
        collisions = pygame.sprite.groupcollide(self.ships, self.ufo_bullets, False, True)

        #shield powerup implementation
        #test 20: test if a ship is invincible from ufo bullets
        if collisions:
            hit_ships = []
            for ship in collisions:
                if ship.active_powerup == "shield":
                    continue
                hit_ships.append(ship)

            if hit_ships:
                self._ship_hit(hit_ships)


    def _check_ship_collision(self):
        """Check if the 2 ships collide with each other"""
        #blue ship is the right one and red is the left one
        #set explosion_active to true if the ships collide
        if self.blue_ship.alive() and self.red_ship.alive():
            if self.red_ship.rect.colliderect(self.blue_ship.rect):
                self.explosion_active = True
                self.explosion_start_time = pygame.time.get_ticks()
                #explosion image at the middle of the collision
                self.explosion_rect.center = (((self.red_ship.rect.centerx + self.blue_ship.rect.centerx) / 2),
                                              self.red_ship.rect.centery)

    def _create_bubble(self):
        """create a bubble after random cooldown time"""
        current_time = pygame.time.get_ticks()

        if (not self.bubbles and current_time - self.bubble_spawn_time >= self.bubble_cooldown):
            new_bubble = Bubble(self)
            self.bubbles.add(new_bubble)

    def _check_bubble_ship_collision(self):
        """Check if a ship collects a bubble"""

        # check collision, remove bubbles but not ships when collide
        collisions = pygame.sprite.groupcollide(self.ships, self.bubbles, False, True)
        if collisions:
            for ship in collisions:
                new_powerup = PowerUp(self, ship)
                new_powerup.activate()

            self.bubble_spawn_time = pygame.time.get_ticks()
            self.bubble_cooldown = random.randint(self.settings.bubble_min_cooldown,
                                                  self.settings.bubble_max_cooldown)

    def _update_bubbles(self):
        """Update the positions of the bubble and get rid the of ones that reach the bottom"""
        self.bubbles.update()

        self._check_bubble_ship_collision()

        for bubble in self.bubbles.copy():
            if bubble.rect.top >= self.settings.screen_height:
                self.bubbles.remove(bubble)

                #start new cooldown
                self.bubble_spawn_time = pygame.time.get_ticks()
                self.bubble_cooldown = random.randint(self.settings.bubble_min_cooldown,
                                                      self.settings.bubble_max_cooldown)

    def _reset_round(self):
        """Clear the bullets and aliens, make a new fleet, and move the ships back."""
        #used after any ship loses a life, so the round restarts the same way every time
        # Get rid of any remaining bullets and aliens.
        self.bullets.empty()
        self.aliens.empty()
        self.ufo_bullets.empty()
        self.boss_bullets.empty()
        #make sure explosion returns to false after reset
        self.explosion_active = False

        # Create a new fleet and center the ship.
        #no new fleet during the boss fight, or the aliens would come back
        if not self.boss:
            self._create_fleet()
        for ship in self.ships:
            ship.center_ship()
            ship.reset_powerup()

        # Pause.
        sleep(0.5)

    def _ship_hit(self, hit_ships):
        """Respond to one or more ships being hit by an alien or a ufo bullet."""
        #takes a list since more than one ship can get hit at once (like aliens reaching the bottom)
        #test 10: test if a player who runs out of lives is removed and the other player keeps playing
        #expected result: the ship that runs out disappears and its counter shows OUT, the other ship keeps playing,
        #                 and GAME OVER only shows once both ships are out
        for ship in hit_ships:
            if ship.ships_left > 0:
                # Decrement ships_left.
                ship.ships_left -= 1
            else:
                ship.kill() #kill() comes from Sprite, removes the ship from self.ships

        #an empty group counts as False, so this means at least one player is still alive
        if self.ships:
            self._reset_round()
        else:
            self.game_active = False
            self.end_message = "GAME OVER"

    def _update_aliens(self):
        """Update the positions of all aliens in the fleet."""
        """Check if the fleet is at an edge, then update positions."""
        self._check_fleet_edges()
        self.aliens.update()

        # Look for alien-ship collisions.
        #list comprehension: make a list of every ship that an alien is touching
        #spritecollideany returns the alien touching the ship, or None if there isn't one
        #test 11: test if an alien touching one ship only takes a life from that ship
        #expected result: the ship that touched the alien loses one life and the round resets
        hit_ships = [ship for ship in self.ships
                     if pygame.sprite.spritecollideany(ship, self.aliens)]
        if hit_ships:
            self._ship_hit(hit_ships)
            return #the round was just reset, so skip the bottom check this frame

        # Look for aliens hitting the bottom of the screen.
        self._check_aliens_bottom()

    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                # Treat this the same as if the ship got hit.
                #nobody stopped the aliens, so every ship still playing loses a life
                #test 12: test if aliens reaching the bottom take a life from both players
                #expected result: both counters go down by one and the round resets
                self._ship_hit(self.ships.sprites())
                break

    def _create_fleet(self):
        """Create the fleet of aliens."""
        # Create an alien and keep adding aliens until there's no room left.
        # Spacing between aliens is one alien width and one alien height.
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, (alien_height + 25)
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            # Finished a row; reset x value, and increment y value.
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        """Create an alien and place it in the fleet."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _draw_lives(self):
        """Show each player's ships left in the top corners."""
        #render() turns the text into an image, then we place it with get_rect() and draw it with blit()
        #alive() comes from Sprite, it's False once the ship was removed with kill()
        #test 13: test if each player's lives show up and update
        #expected result: "Red: 3" in the top left and "Blue: 3" in the top right, the number goes down when that ship gets hit,
        #                 and it shows OUT once the ship is removed
        #Red player, top left.
        if self.red_ship.alive():
            red_text = f"Red: {self.red_ship.ships_left}"
        else:
            red_text = "Red: OUT"
        red_image = self.lives_font.render(red_text, True, (200, 30, 30))
        red_rect = red_image.get_rect()
        red_rect.topleft = (20, 20)
        self.screen.blit(red_image, red_rect)

        #Blue player, top right.
        if self.blue_ship.alive():
            blue_text = f"Blue: {self.blue_ship.ships_left}"
        else:
            blue_text = "Blue: OUT"
        blue_image = self.lives_font.render(blue_text, True, (30, 70, 220))
        blue_rect = blue_image.get_rect()
        blue_rect.topright = (self.screen_rect.right - 20, 20)
        self.screen.blit(blue_image, blue_rect)

    def _update_screen(self):
        """Update images on the screen, and flip to the new screen."""
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        for ship in self.ships: #only ships still playing get drawn
            ship.blitme()
            ship.draw_powerup_message()
            ship.draw_active_powerup()

        self._draw_lives()
        #draw the boss instead of the ufo and aliens during the boss fight
        if self.boss:
            if self.boss.health > 0: #only draw the boss if it's still alive
                self.boss.blitme()
            for bullet in self.boss_bullets.sprites():
                bullet.draw_boss_bullet()
            self._draw_boss_health()
        else:
            self.ufo.blitme()
            self.aliens.draw(self.screen)

        for bullet in self.ufo_bullets.sprites():
            bullet.draw_ufo_bullet()

        #test 14: check if the ships explode, lost life, and the game reset after ship collision
        if self.explosion_active:
            self.screen.blit(self.explosion_image, self.explosion_rect)

        #end game screen
        #test 5: test if the end game message appears on the screen when the game ends
        #expected result: if the player kills the boss, the screen should display YOU WIN
        #                 if the player loses all the lives, the screen should display GAME OVER
        message = self.font.render(self.end_message, True, (0,0,0))
        message_rect = message.get_rect()
        message_rect.center = self.screen_rect.center
        self.screen.blit(message, message_rect)

        #test 15: see if bubbles drop over a random period of time, then disappear once reaching the bottom
        self.bubbles.draw(self.screen)

        pygame.display.flip()

    def _start_boss_fight(self):
        """Clear the bullets and create the boss."""
        #test 22: test if the boss appears after all the aliens are killed
        #expected result: the ufo and its bullets disappear, and the boss and its health bar appear at the top of the screen
        # Get rid of any remaining bullets.
        self.bullets.empty()
        self.ufo_bullets.empty()

        self.boss = Boss(self)

        #start the cooldown now so the boss doesn't fire right away
        self.boss_last_shot_time = pygame.time.get_ticks()

    def _update_boss(self):
        """Update the positions of the boss and its bullets and get rid of the ones that reach the bottom"""
        if self.boss.health <= 0:
            return #the boss died, so skip the update this frame

        self.boss.update()
        self._boss_fire_bullet()

        # Update bullet positions.
        self.boss_bullets.update()

        # Get rid of bullets that have disappeared.
        for bullet in self.boss_bullets.copy():
            if bullet.rect.top >= self.settings.screen_height:
                self.boss_bullets.remove(bullet)

        self._check_boss_bullet_ship_collisions()

    def _boss_fire_bullet(self):
        """Create a new boss bullet and add it to the bullets group."""
        #test 23: test if the boss fires a bullet every while based on the cooldown indicated in the setting
        #expected result: the boss fires a purple bullet that goes down the screen
        #                 and disappears once hitting the bottom of the screen
        current_time = pygame.time.get_ticks()

        if current_time - self.boss_last_shot_time >= self.settings.boss_bullets_cooldown:
            new_bullet = BossBullet(self)
            self.boss_bullets.add(new_bullet)
            self.boss_last_shot_time = current_time

    def _check_boss_bullet_ship_collisions(self):
        """Respond to collisions between the boss bullets and the ships"""
        #same as the ufo bullets, the keys of the dictionary are the ships that got hit
        #test 24: test if only the ship that gets shot by the boss loses a life
        #expected result: when a boss bullet hits one ship, only that ship's counter goes down, the other one stays the same,
        #                 and the boss's health doesn't reset
        collisions = pygame.sprite.groupcollide(self.ships, self.boss_bullets, False, True)

        #ships with a shield don't get hit
        hit_ships = []
        for ship in collisions:
            if ship.active_powerup != "shield":
                hit_ships.append(ship)

        if hit_ships:
            self._ship_hit(hit_ships)

    def _check_bullet_boss_collisions(self):
        """Respond to bullet-boss collisions."""
        #spritecollide checks the boss against every bullet
        #True = delete the bullet that hit
        #it returns a list of the bullets that hit, so the length is how much health the boss loses
        #test 25: test if the boss loses health when it gets shot
        #expected result: the bullet disappears when hitting the boss, and the boss's health goes down by one for each bullet
        hits = pygame.sprite.spritecollide(self.boss, self.bullets, True)
        self.boss.health -= len(hits)

        #test 26: test if the game ends once the boss runs out of health
        #expected result: the boss disappears, the health bar is empty, and the screen should display YOU WIN
        if self.boss.health <= 0:
            self.boss.health = 0 #double_shot can make it go below 0
            # Destroy existing bullets and print end game message.
            self.bullets.empty()
            self.boss_bullets.empty()
            self.game_active = False
            self.end_message = "YOU WIN"

    def _draw_boss_health(self):
        """Show the boss's health bar and health counter at the top of the screen."""
        #test 27: test if the boss's health bar and counter show up and update
        #expected result: a full red bar and "30/30" at the top of the screen,
        #                 the red part gets shorter and the number goes down when the boss gets hit
        bar_width = 400
        bar_height = 20

        #Whole bar, top center.
        bar_rect = pygame.Rect(0, 0, bar_width, bar_height)
        bar_rect.midtop = (self.screen_rect.centerx, 20)

        #Red part, its width is based on how much health is left.
        #15/30 health is 0.5, so the red part would be half of the bar
        health_fraction = self.boss.health / self.settings.boss_health
        health_rect = bar_rect.copy()
        health_rect.width = int(bar_width * health_fraction)

        #draw the gray background first, then the red part, then the black outline on top
        #the 2 means only draw an outline that is 2 pixels thick
        pygame.draw.rect(self.screen, (180, 180, 180), bar_rect)
        pygame.draw.rect(self.screen, (200, 30, 30), health_rect)
        pygame.draw.rect(self.screen, (0, 0, 0), bar_rect, 2)

        #Health counter, right of the bar.
        health_text = f"{self.boss.health}/{self.settings.boss_health}"
        text_image = self.lives_font.render(health_text, True, (0, 0, 0))
        text_rect = text_image.get_rect()
        text_rect.midleft = (bar_rect.right + 10, bar_rect.centery)
        self.screen.blit(text_image, text_rect)


if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()