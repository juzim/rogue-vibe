"""Space Invaders Game - Main Game Window"""

import arcade
from sprites import (  # type: ignore
    create_player_sprite,
    create_alien_sprite,
    create_boss_sprite,
    create_powerup_sprite,
    create_bullet_sprite,
)

from space_invaders import (
    create_player_ship,
    move_player_left,
    move_player_right,
    create_bullet,
    move_bullet,
    create_alien_grid,
    move_aliens_right,
    move_aliens_left,
    move_aliens_down,
    check_collision,
    create_score,
    increase_score,
    create_boss,
    damage_boss,
    is_boss_alive,
    create_powerup,
    move_powerup,
    should_drop_powerup,
    apply_powerup,
    create_wave_counter,
    increment_wave,
    is_boss_wave,
    assign_boss_traits,
    are_all_powerups_maxed,
    create_coin,
    collect_coin,
    should_alien_shoot,
)

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Space Invaders"


class SpaceInvadersGame(arcade.Window):
    """Main game class"""

    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.set_update_rate(1 / 60)
        self.background_color = arcade.color.BLACK

        # Game state
        self.player = {"x": 400, "y": 50, "powerups": {}, "coins": 0}
        self.bullets = []
        self.aliens = create_alien_grid()
        self.score = create_score()
        self.waves = create_wave_counter()
        self.boss = None
        self.powerups = []
        self.current_powerup_count = 0

        # Alien movement state
        self.alien_direction = 1  # 1 for right, -1 for left
        self.alien_move_counter = 0
        self.alien_move_speed = 30  # Move every 30 frames

        # Player movement state
        self.left_pressed = False
        self.right_pressed = False

        # Shooting state
        self.shoot_cooldown = 0
        self.shoot_speed = 15  # Frames between shots
        self.space_pressed = False

        # Create sprite lists
        self.player_sprite_list = arcade.SpriteList()
        self.bullet_sprite_list = arcade.SpriteList()
        self.alien_sprite_list = arcade.SpriteList()
        self.boss_sprite_list = arcade.SpriteList()
        self.powerup_sprite_list = arcade.SpriteList()

        # Create player sprite
        self.player_sprite = create_player_sprite(0)
        self.player_sprite_list.append(self.player_sprite)

    def on_update(self, delta_time):
        """Update game state"""
        # Handle continuous player movement
        if self.left_pressed:
            self.player = move_player_left(self.player)
        if self.right_pressed:
            self.player = move_player_right(self.player)

        # Clamp player position to screen
        self.player["x"] = max(20, min(SCREEN_WIDTH - 20, self.player["x"]))

        # Update shoot cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        # Move bullets
        new_bullets = []
        for bullet in self.bullets:
            is_enemy = bullet.get("enemy", False)
            is_homing = bullet.get("homing", False)

            if is_enemy:
                # Enemy bullets move down
                if is_homing:
                    # Homing bullets slowly track player
                    dx = self.player["x"] - bullet["x"]
                    dy = self.player["y"] - bullet["y"]
                    distance = (dx**2 + dy**2) ** 0.5
                    if distance > 0:
                        bullet["x"] = bullet["x"] + dx / distance * 2
                        bullet["y"] = bullet["y"] + dy / distance * 3
                else:
                    bullet["y"] -= 5

                # Check if enemy bullet hits player
                if check_collision(bullet, self.player):
                    # Player takes damage - for now just ignore the bullet
                    continue

                # Keep bullet if it's still in bounds (above bottom of screen)
                if bullet["y"] > 0:
                    new_bullets.append(bullet)
            else:
                # Player bullets move up
                # Check if bullet has velocity components (spread bullets)
                if "vx" in bullet and "vy" in bullet:
                    bullet["x"] = bullet["x"] + bullet["vx"]
                    bullet["y"] = bullet["y"] + bullet["vy"]
                    moved_bullet = bullet
                else:
                    moved_bullet = move_bullet(bullet)

                if (
                    moved_bullet["y"] < SCREEN_HEIGHT
                    and moved_bullet["x"] > 0
                    and moved_bullet["x"] < SCREEN_WIDTH
                ):
                    new_bullets.append(moved_bullet)
        self.bullets = new_bullets

        # Handle continuous shooting
        if self.space_pressed and self.shoot_cooldown == 0:
            powerups = self.player.get("powerups", {})

            # Apply speed powerup - faster shooting rate
            speed_level = powerups.get("speed", 0)
            if speed_level == 1:
                self.shoot_speed = 12
            elif speed_level == 2:
                self.shoot_speed = 9
            elif speed_level >= 3:
                self.shoot_speed = 6
            else:
                self.shoot_speed = 15

            # Get powerup levels
            count_level = powerups.get("count", 0) or powerups.get(
                "multi", 0
            )  # Support both names
            spread_level = powerups.get("spread", 0)

            # Count powerup: 1-3 bullets straight ahead
            # Level 0=1 bullet, 1=2 bullets, 2=3 bullets, 3=3 bullets (max)
            num_bullets = min(1 + count_level, 3)

            if spread_level > 0:
                # Spread powerup: shoot extra bullets at angles
                import math

                angles = [0]  # Center bullet

                # Add angled bullets based on spread level
                for level in range(1, spread_level + 1):
                    angle_deg = level * 5  # 5, 10, 15 degrees
                    angles.append(angle_deg)
                    angles.append(-angle_deg)

                # Shoot bullets at each angle
                for angle_deg in angles:
                    angle_rad = math.radians(angle_deg)
                    # Create bullet with velocity components
                    bullet = create_bullet(self.player)
                    bullet["vx"] = math.sin(angle_rad) * 5  # Horizontal velocity
                    bullet["vy"] = (
                        math.cos(angle_rad) * 10
                    )  # Vertical velocity (main component)
                    self.bullets.append(bullet)
            else:
                # No spread: just shoot straight bullets based on count
                spacing = 8
                for i in range(num_bullets):
                    offset = (i - (num_bullets - 1) / 2) * spacing
                    bullet = create_bullet(
                        {"x": self.player["x"] + offset, "y": self.player["y"]}
                    )
                    self.bullets.append(bullet)

            self.shoot_cooldown = self.shoot_speed

        # Update player sprite based on total powerup count
        total_powerups = sum(self.player.get("powerups", {}).values())
        if total_powerups != self.current_powerup_count:
            self.current_powerup_count = total_powerups
            self.player_sprite_list.clear()
            self.player_sprite = create_player_sprite(total_powerups)
            self.player_sprite_list.append(self.player_sprite)

        # Check if wave is complete
        if not self.aliens and not self.boss:
            self.waves = increment_wave(self.waves)
            if is_boss_wave(self.waves):
                # Spawn boss with random traits
                self.boss = create_boss()
                self.boss = assign_boss_traits(self.boss)
                self.boss["action_counter"] = 0
                self.boss["direction"] = 1
            else:
                # Spawn new alien wave
                self.aliens = create_alien_grid(self.waves)

        # Boss AI and trait behaviors
        if self.boss and is_boss_alive(self.boss):
            action_counter = self.boss.get("action_counter", 0) + 1
            self.boss["action_counter"] = action_counter
            traits = self.boss.get("traits", [])

            if isinstance(traits, list):
                # Basic boss movement - slide back and forth
                if action_counter % 60 == 0:
                    direction = self.boss.get("direction", 1)
                    boss_x = self.boss["x"]
                    if boss_x >= SCREEN_WIDTH - 60:
                        direction = -1
                    elif boss_x <= 60:
                        direction = 1
                    self.boss["direction"] = direction
                    self.boss["x"] = boss_x + direction * 10

                # Rush Attack trait
                if "rush_attack" in traits and action_counter % 180 == 0:
                    # Quick dash toward player
                    if self.boss["y"] > 300:
                        self.boss["y"] = self.boss["y"] - 50

                # Teleport trait
                if "teleport" in traits and action_counter % 200 == 0:
                    import random

                    self.boss["x"] = random.randint(100, SCREEN_WIDTH - 100)

                # Rapid Fire trait
                if "rapid_fire" in traits and action_counter % 20 == 0:
                    # Boss shoots at player
                    boss_bullet = {
                        "x": self.boss["x"],
                        "y": self.boss["y"] - 30,
                        "enemy": True,
                    }
                    self.bullets.append(boss_bullet)

                # Spread Shot trait
                if "spread_shot" in traits and action_counter % 40 == 0:
                    for offset in [-20, 0, 20]:
                        boss_bullet = {
                            "x": self.boss["x"] + offset,
                            "y": self.boss["y"] - 30,
                            "enemy": True,
                        }
                        self.bullets.append(boss_bullet)

                # Homing Missiles trait
                if "homing_missiles" in traits and action_counter % 120 == 0:
                    boss_bullet = {
                        "x": self.boss["x"],
                        "y": self.boss["y"] - 30,
                        "enemy": True,
                        "homing": True,
                    }
                    self.bullets.append(boss_bullet)

                # Return boss to top slowly
                boss_y = self.boss["y"]
                if boss_y < 450:
                    self.boss["y"] = int(boss_y + 0.5)

        # Check bullet-alien collisions
        new_aliens = []
        for alien in self.aliens:
            alien_destroyed = False
            for bullet in self.bullets[:]:
                if not bullet.get("enemy", False) and check_collision(bullet, alien):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)

                    # Damage alien
                    alien["health"] = alien.get("health", 1) - 1
                    self.score = increase_score(self.score, 1)  # 1 point per hit

                    if alien["health"] <= 0:
                        alien_destroyed = True
                        self.score = increase_score(
                            self.score, 9
                        )  # Bonus 9 for destruction (total 10)

                        # Random powerup/coin drop only on destruction
                        if should_drop_powerup():
                            import random

                            # If all powerups maxed, drop coin instead
                            if are_all_powerups_maxed(self.player):
                                powerup = create_coin(alien["x"], alien["y"])
                            else:
                                powerup_types = ["spread", "speed", "count"]
                                powerup_type = random.choice(powerup_types)
                                powerup = create_powerup(
                                    alien["x"], alien["y"], powerup_type
                                )
                            self.powerups.append(powerup)
                        break

            if not alien_destroyed:
                new_aliens.append(alien)
        self.aliens = new_aliens

        # Check bullet-bullet collisions (player bullets destroy enemy homing missiles)
        player_bullets = [b for b in self.bullets if not b.get("enemy", False)]
        enemy_bullets = [b for b in self.bullets if b.get("enemy", False)]

        bullets_to_remove = set()
        for player_bullet in player_bullets:
            for enemy_bullet in enemy_bullets:
                if enemy_bullet.get("homing", False) and check_collision(
                    player_bullet, enemy_bullet
                ):
                    bullets_to_remove.add(id(player_bullet))
                    bullets_to_remove.add(id(enemy_bullet))
                    self.score = increase_score(
                        self.score, 5
                    )  # Bonus for destroying missile

        self.bullets = [b for b in self.bullets if id(b) not in bullets_to_remove]

        # Check bullet-boss collisions (only player bullets)
        if self.boss and is_boss_alive(self.boss):
            for bullet in self.bullets[:]:
                if not bullet.get("enemy", False) and check_collision(
                    bullet, self.boss
                ):
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    self.boss = damage_boss(self.boss, 1)
                    self.score = increase_score(self.score, 5)

            if not is_boss_alive(self.boss):
                self.score = increase_score(self.score, 100)
                self.boss = None

        # Move powerups
        new_powerups = []
        for powerup in self.powerups:
            moved_powerup = move_powerup(powerup)
            if moved_powerup["y"] > 0:
                # Check player collision
                if check_collision(self.player, moved_powerup):
                    if moved_powerup["type"] == "coin":
                        self.player = collect_coin(self.player)
                    else:
                        self.player = apply_powerup(self.player, moved_powerup)
                else:
                    new_powerups.append(moved_powerup)
        self.powerups = new_powerups

        # Move aliens
        if self.aliens:
            self.alien_move_counter += 1
            if self.alien_move_counter >= self.alien_move_speed:
                self.alien_move_counter = 0

                # Check if aliens need to change direction
                rightmost = max(alien["x"] for alien in self.aliens)
                leftmost = min(alien["x"] for alien in self.aliens)

                if rightmost >= SCREEN_WIDTH - 50 and self.alien_direction == 1:
                    self.aliens = move_aliens_down(self.aliens)
                    self.alien_direction = -1
                elif leftmost <= 50 and self.alien_direction == -1:
                    self.aliens = move_aliens_down(self.aliens)
                    self.alien_direction = 1

                # Move aliens horizontally
                if self.alien_direction == 1:
                    self.aliens = move_aliens_right(self.aliens)
                else:
                    self.aliens = move_aliens_left(self.aliens)

            # Aliens shoot bullets based on their type
            for alien in self.aliens:
                if should_alien_shoot(alien, self.waves):
                    alien_bullet = {
                        "x": alien["x"],
                        "y": alien["y"] - 15,
                        "enemy": True,
                    }
                    self.bullets.append(alien_bullet)

        # Update sprites
        self.bullet_sprite_list.clear()
        for bullet in self.bullets:
            bullet_sprite = create_bullet_sprite(
                is_enemy=bullet.get("enemy", False),
                is_homing=bullet.get("homing", False),
            )
            bullet_sprite.center_x = bullet["x"]
            bullet_sprite.center_y = bullet["y"]
            self.bullet_sprite_list.append(bullet_sprite)

        self.alien_sprite_list.clear()
        for alien in self.aliens:
            alien_type = alien.get("type", "basic")
            alien_sprite = create_alien_sprite(alien_type)
            alien_sprite.center_x = alien["x"]
            alien_sprite.center_y = alien["y"]
            self.alien_sprite_list.append(alien_sprite)

        self.boss_sprite_list.clear()
        if self.boss and is_boss_alive(self.boss):
            boss_traits = self.boss.get("traits", [])
            boss_sprite = create_boss_sprite(boss_traits)
            boss_sprite.center_x = self.boss["x"]
            boss_sprite.center_y = self.boss["y"]
            self.boss_sprite_list.append(boss_sprite)

        self.powerup_sprite_list.clear()
        for powerup in self.powerups:
            powerup_sprite = create_powerup_sprite(powerup["type"])
            powerup_sprite.center_x = powerup["x"]
            powerup_sprite.center_y = powerup["y"]
            self.powerup_sprite_list.append(powerup_sprite)

    def on_draw(self):
        """Render the screen"""
        self.clear()

        # Update player sprite position from game state
        self.player_sprite.center_x = self.player["x"]
        self.player_sprite.center_y = self.player["y"]

        # Draw everything
        self.player_sprite_list.draw()
        self.bullet_sprite_list.draw()
        self.alien_sprite_list.draw()
        self.boss_sprite_list.draw()
        self.powerup_sprite_list.draw()

        # Draw score, wave, and coins
        coins = self.player.get("coins", 0)
        arcade.draw_text(
            f"Score: {self.score}  Wave: {self.waves}  Coins: {coins}",
            10,
            SCREEN_HEIGHT - 30,
            arcade.color.WHITE,
            20,
        )

        # Draw active powerup levels
        powerups = self.player.get("powerups", {})
        # Debug: print what we have
        # print(f"DEBUG: player powerups = {powerups}")
        if powerups:
            y_offset = SCREEN_HEIGHT - 60
            for powerup_type, level in powerups.items():
                # Color code by type
                color_map = {
                    "spread": arcade.color.CYAN,
                    "speed": arcade.color.ORANGE,
                    "count": arcade.color.YELLOW,
                    "multi": arcade.color.YELLOW,  # Keep for backwards compat
                }
                color = color_map.get(powerup_type, arcade.color.WHITE)

                powerup_text = f"{powerup_type.title()}: Lv{level}"
                arcade.draw_text(
                    powerup_text,
                    10,
                    y_offset,
                    color,
                    16,
                )
                y_offset -= 25

        # Draw boss health and traits
        if self.boss and is_boss_alive(self.boss):
            arcade.draw_text(
                f"BOSS HP: {self.boss['health']}",
                SCREEN_WIDTH // 2 - 80,
                SCREEN_HEIGHT - 30,
                arcade.color.PURPLE,
                20,
            )

            # Draw boss traits
            if "traits" in self.boss:
                traits = self.boss.get("traits", [])
                if isinstance(traits, list) and traits:
                    traits_list = [str(t).replace("_", " ").title() for t in traits]
                    traits_text = "Boss: " + ", ".join(traits_list)
                    arcade.draw_text(
                        traits_text,
                        10,
                        SCREEN_HEIGHT - 90,
                        arcade.color.PURPLE,
                        14,
                    )

        # Draw total ship upgrade count
        total_upgrades = sum(self.player.get("powerups", {}).values())
        if total_upgrades > 0:
            arcade.draw_text(
                f"Ship Level: {total_upgrades}",
                SCREEN_WIDTH - 180,
                SCREEN_HEIGHT - 30,
                arcade.color.GOLD,
                18,
            )

        # Draw game over message
        if self.aliens and min(alien["y"] for alien in self.aliens) < 100:
            arcade.draw_text(
                "GAME OVER - Press ESC to quit",
                SCREEN_WIDTH // 2 - 200,
                SCREEN_HEIGHT // 2,
                arcade.color.RED,
                30,
            )

    def on_key_press(self, symbol, modifiers):
        """Handle key presses"""
        if symbol == arcade.key.LEFT:
            self.left_pressed = True
        elif symbol == arcade.key.RIGHT:
            self.right_pressed = True
        elif symbol == arcade.key.SPACE:
            self.space_pressed = True
        elif symbol == arcade.key.ESCAPE:
            # Exit game
            self.close()

    def on_key_release(self, symbol, modifiers):
        """Handle key releases"""
        if symbol == arcade.key.LEFT:
            self.left_pressed = False
        elif symbol == arcade.key.RIGHT:
            self.right_pressed = False
        elif symbol == arcade.key.SPACE:
            self.space_pressed = False


def main():
    """Main function to run the game"""
    game = SpaceInvadersGame()
    arcade.run()


if __name__ == "__main__":
    main()
