"""Space Invaders Game - Main Game Window"""

import arcade
from sprites import (  # type: ignore
    create_player_sprite,
    create_alien_sprite,
    create_boss_sprite,
    create_powerup_sprite,
    create_bullet_sprite,
    create_shopkeeper_sprite,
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
    create_inverted_bullet,
    apply_control_inversion,
    tick_inversion_timer,
    # New shop/progression imports
    load_player_data,
    save_player_data,
    create_player_with_lives,
    lose_life,
    is_player_alive,
    respawn_player,
    tick_invincibility,
    is_player_invincible,
    award_wave_completion_coins,
    award_boss_defeat_coins,
    get_session_coins,
    get_shop_items,
    get_upgrade_price,
    can_purchase_upgrade,
    purchase_upgrade,
    select_random_shopkeeper,
    get_shopkeeper_dialogue,
    get_shopkeeper_info,
    calculate_hearts,
    update_shopkeeper_hearts,
    get_romance_bonus,
    apply_romance_discount,
    is_romance_unlocked,
    unlock_romance,
    get_dating_choices,
    # Sector system
    get_sector_from_wave,
    get_sector_mode,
    is_sector_boss,
    is_game_complete,
    get_next_wave_content,
    # JRPG combat
    create_jrpg_battle,
    jrpg_player_attack,
    jrpg_player_defend,
    jrpg_enemy_turn,
    is_jrpg_battle_won,
    is_jrpg_battle_lost,
    get_jrpg_player_max_hp,
)

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Space Invaders"

# Game states
START = "start"
PLAYING = "playing"
SIDESCROLL = "sidescroll"
JRPG = "jrpg"
SHOP = "shop"
DATING = "dating"
GAME_OVER = "game_over"
VICTORY = "victory"


class SpaceInvadersGame(arcade.Window):
    """Main game class"""

    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.set_update_rate(1 / 60)
        self.background_color = arcade.color.BLACK

        # Load persistent data
        self.player_data = load_player_data()
        self.initial_coins = self.player_data["total_coins"]

        # Game state - start at START screen
        self.game_state = START
        self.game_over_message = ""

        # Initialize placeholder values (will be set in start_new_run)
        self.player = {"x": 400, "y": 50, "lives": 3, "powerups": {}, "coins": 0}
        self.bullets = []
        self.aliens = []
        self.score = 0
        self.waves = 0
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
        self.up_pressed = False
        self.down_pressed = False

        # Shooting state
        self.shoot_cooldown = 0
        self.shoot_speed = 15  # Frames between shots
        self.space_pressed = False

        # Shop state
        self.shop_selected_index = 0
        self.shop_items_list = []
        self.current_shopkeeper = None
        self.shopkeeper_sprite = None
        self.shopkeeper_sprite_list = None
        self.shopkeeper_anim_frame = 0

        # Dating state
        self.dating_selected_index = 0
        self.dating_choices = []

        # Sidescroll state
        self.sidescroll_scroll_x = 0
        self.sidescroll_enemies = []
        self.sidescroll_duration = 0
        self.sidescroll_max_duration = 600  # 10 seconds at 60fps

        # JRPG state
        self.jrpg_battle = None
        self.jrpg_menu_index = 0  # 0=Attack, 1=Defend, 2=Skills
        self.jrpg_target_index = 0  # Which enemy to target
        self.jrpg_in_target_select = False
        self.jrpg_battle_message = ""

        # Create sprite lists
        self.player_sprite_list = arcade.SpriteList()
        self.bullet_sprite_list = arcade.SpriteList()
        self.alien_sprite_list = arcade.SpriteList()
        self.boss_sprite_list = arcade.SpriteList()
        self.powerup_sprite_list = arcade.SpriteList()

        # Create player sprite
        self.player_sprite = create_player_sprite(0)
        self.player_sprite_list.append(self.player_sprite)

    def start_new_run(self):
        """Initialize a new game run with permanent upgrades applied"""
        # Get extra lives from upgrades
        extra_lives = self.player_data["permanent_upgrades"].get("extra_lives", 0)

        # Create player with lives
        self.player = create_player_with_lives(base_lives=3, extra_lives=extra_lives)

        # Apply starting powerups
        starting_powerups = {}
        if self.player_data["permanent_upgrades"].get("starting_spread", 0) > 0:
            starting_powerups["spread"] = self.player_data["permanent_upgrades"][
                "starting_spread"
            ]
        if self.player_data["permanent_upgrades"].get("starting_speed", 0) > 0:
            starting_powerups["speed"] = self.player_data["permanent_upgrades"][
                "starting_speed"
            ]
        if self.player_data["permanent_upgrades"].get("starting_count", 0) > 0:
            starting_powerups["count"] = self.player_data["permanent_upgrades"][
                "starting_count"
            ]

        self.player["powerups"] = starting_powerups
        self.player["coins"] = 0  # Session coins

        # Reset game state
        self.bullets = []
        self.aliens = create_alien_grid()
        self.score = create_score()
        self.waves = create_wave_counter()
        self.boss = None
        self.powerups = []
        self.current_powerup_count = 0
        self.game_state = PLAYING

    def enter_shop(self):
        """Transition to shop state"""
        self.game_state = SHOP
        self.shop_selected_index = 0

        # Select random shopkeeper
        self.current_shopkeeper = select_random_shopkeeper()

        # Create shopkeeper sprite and sprite list
        self.shopkeeper_sprite = create_shopkeeper_sprite(self.current_shopkeeper, 0)
        self.shopkeeper_sprite_list = arcade.SpriteList()
        self.shopkeeper_sprite_list.append(self.shopkeeper_sprite)

        # Create shop items list (filter to this shopkeeper's inventory)
        all_items = get_shop_items(self.current_shopkeeper)
        self.shop_items_list = []
        for key, item in all_items.items():
            self.shop_items_list.append({"key": key, **item})

        # Sort by price
        self.shop_items_list.sort(
            key=lambda x: get_upgrade_price(
                x["key"],
                self.player_data["permanent_upgrades"].get(
                    x["key"], 0 if x["type"] == "numeric" else False
                ),
            )
        )

    def enter_dating(self):
        """Enter dating mode with current shopkeeper"""
        self.game_state = DATING
        self.dating_selected_index = 0
        self.dating_choices = get_dating_choices(self.current_shopkeeper)

    def enter_game_over(self):
        """Transition to game over state"""
        import random

        # Random "git gud" messages
        messages = [
            "Git gud, scrub! 💀",
            "Try harder next time! 🎮",
            "You died. Again. Maybe upgrade? 🛍️",
            "The aliens send their regards... 👽",
            "Skill issue detected 🔍",
            "Have you tried not dying? 🤔",
            "Maybe romance a shopkeeper for help? 💕",
            "L + Ratio + You died 💀",
            "Better luck next run! ⚔️",
            "The void claims another soul... 🌌",
            "Did you forget to dodge? 🤷",
            "Those purple bullets don't even damage! 😂",
            "Pro tip: Don't get hit 🧠",
            "Game over, man! Game over! 🎬",
            "Insert coin to continue... oh wait 💰",
        ]

        self.game_over_message = random.choice(messages)
        self.game_state = GAME_OVER

    def enter_victory(self):
        """Transition to victory state"""
        # Save final stats
        self.player_data["stats"]["highest_wave"] = max(
            self.player_data["stats"].get("highest_wave", 0), self.waves
        )
        save_player_data(self.player_data)
        self.game_state = VICTORY

    def enter_sidescroll(self):
        """Enter side-scrolling mode"""
        self.game_state = SIDESCROLL
        self.sidescroll_scroll_x = 0
        self.sidescroll_duration = 0
        self.sidescroll_enemies = []

        # Spawn initial enemies for sidescroll
        for i in range(5):
            enemy = {
                "x": SCREEN_WIDTH + i * 150,
                "y": 200 + (i % 3) * 100,
                "type": "basic",
                "health": 1,
            }
            self.sidescroll_enemies.append(enemy)

    def enter_jrpg(self):
        """Enter JRPG combat mode"""
        self.game_state = JRPG
        # Create battle with current wave number
        self.jrpg_battle = create_jrpg_battle(self.waves)
        # Sync player HP with lives (100 base HP)
        self.jrpg_battle["player_hp"] = get_jrpg_player_max_hp(self.player)
        self.jrpg_battle["player_max_hp"] = get_jrpg_player_max_hp(self.player)
        self.jrpg_menu_index = 0
        self.jrpg_target_index = 0
        self.jrpg_in_target_select = False
        self.jrpg_battle_message = "Battle Start!"

    def update_sidescroll(self):
        """Update sidescroll mode"""
        # Scroll background
        self.sidescroll_scroll_x += 3

        # Move player (can move up/down/left/right in sidescroll!)
        if self.left_pressed:
            self.player["x"] = max(20, self.player["x"] - 5)
        if self.right_pressed:
            self.player["x"] = min(SCREEN_WIDTH - 20, self.player["x"] + 5)

        # Vertical movement in sidescroll
        if self.up_pressed:
            self.player["y"] = min(SCREEN_HEIGHT - 50, self.player["y"] + 5)
        if self.down_pressed:
            self.player["y"] = max(50, self.player["y"] - 5)

        # Move enemies from right to left
        new_enemies = []
        for enemy in self.sidescroll_enemies:
            enemy["x"] -= 2  # Scroll speed
            if enemy["x"] > -50:  # Keep if still visible
                new_enemies.append(enemy)
        self.sidescroll_enemies = new_enemies

        # Spawn new enemies
        if len(self.sidescroll_enemies) < 8 and self.sidescroll_duration % 60 == 0:
            import random

            enemy = {
                "x": SCREEN_WIDTH + 50,
                "y": random.randint(100, SCREEN_HEIGHT - 100),
                "type": random.choice(["basic", "shooter", "bouncer"]),
                "health": 2,
            }
            self.sidescroll_enemies.append(enemy)

        # Handle shooting
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        if self.space_pressed and self.shoot_cooldown == 0:
            bullet = {"x": self.player["x"] + 20, "y": self.player["y"], "enemy": False}
            self.bullets.append(bullet)
            self.shoot_cooldown = self.shoot_speed

        # Move bullets (rightward in sidescroll!)
        new_bullets = []
        for bullet in self.bullets:
            bullet["x"] += 10  # Move right
            if bullet["x"] < SCREEN_WIDTH:
                # Check collisions with enemies
                hit = False
                for enemy in self.sidescroll_enemies[:]:
                    if check_collision(bullet, enemy):
                        enemy["health"] -= 1
                        if enemy["health"] <= 0:
                            self.sidescroll_enemies.remove(enemy)
                            self.score = increase_score(self.score, 10)
                        hit = True
                        break
                if not hit:
                    new_bullets.append(bullet)
        self.bullets = new_bullets

        # Increment duration
        self.sidescroll_duration += 1

        # End sidescroll after duration
        if self.sidescroll_duration >= self.sidescroll_max_duration:
            # Return to normal gameplay
            self.game_state = PLAYING
            self.bullets = []
            self.player["y"] = 50  # Reset to bottom

    def on_update(self, delta_time):
        """Update game state"""
        # Handle JRPG state
        if self.game_state == JRPG and self.jrpg_battle:
            # Check battle end conditions
            if is_jrpg_battle_won(self.jrpg_battle):
                # Battle won - return to normal gameplay
                self.game_state = PLAYING
                self.jrpg_battle = None
                # Continue to next wave
            elif is_jrpg_battle_lost(self.jrpg_battle):
                # Battle lost - player takes damage based on HP lost
                # Each 33 HP lost = 1 life lost
                hp_lost = (
                    self.jrpg_battle["player_max_hp"] - self.jrpg_battle["player_hp"]
                )
                lives_to_lose = max(1, hp_lost // 33)

                for _ in range(lives_to_lose):
                    if is_player_alive(self.player):
                        self.player = lose_life(self.player)

                # Check if player dead
                if not is_player_alive(self.player):
                    self.enter_game_over()
                else:
                    # Respawn and return to gameplay
                    self.player = respawn_player(self.player)
                    self.game_state = PLAYING
                    self.jrpg_battle = None
            return

        # Handle sidescroll state
        if self.game_state == SIDESCROLL:
            self.update_sidescroll()
            return

        # Handle shop state separately
        if self.game_state == SHOP:
            # Animate shopkeeper (recreate sprite every 10 frames for bobbing)
            self.shopkeeper_anim_frame += 1
            if self.shopkeeper_sprite_list and self.shopkeeper_anim_frame % 10 == 0:
                # Recreate sprite for animation
                new_sprite = create_shopkeeper_sprite(
                    self.current_shopkeeper, self.shopkeeper_anim_frame
                )
                new_sprite.center_x = SCREEN_WIDTH // 2
                new_sprite.center_y = SCREEN_HEIGHT - 120

                # Replace in sprite list
                self.shopkeeper_sprite_list.clear()
                self.shopkeeper_sprite = new_sprite
                self.shopkeeper_sprite_list.append(self.shopkeeper_sprite)
            return

        # Only update gameplay in PLAYING state
        if self.game_state != PLAYING:
            return

        # Tick down control inversion timer
        self.player = tick_inversion_timer(self.player)

        # Tick down invincibility frames
        self.player = tick_invincibility(self.player)

        # Handle continuous player movement (with inversion)
        controls_inverted = self.player.get("controls_inverted", False)
        if self.left_pressed:
            self.player = (
                move_player_right(self.player)
                if controls_inverted
                else move_player_left(self.player)
            )
        if self.right_pressed:
            self.player = (
                move_player_left(self.player)
                if controls_inverted
                else move_player_right(self.player)
            )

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
                elif "vx" in bullet and "vy" in bullet:
                    # Angled bullets (spread shots and bouncers)
                    bullet["x"] = bullet["x"] + bullet["vx"]
                    bullet["y"] = bullet["y"] + bullet["vy"]

                    # Handle wall bouncing for bouncer bullets
                    if bullet.get("bouncing", False):
                        # Bounce off left and right walls
                        if bullet["x"] <= 10 or bullet["x"] >= SCREEN_WIDTH - 10:
                            bullet["vx"] = -bullet["vx"]  # Reverse X direction
                        # Bounce off top
                        if bullet["y"] >= SCREEN_HEIGHT - 10:
                            bullet["vy"] = -bullet["vy"]  # Reverse Y direction
                else:
                    # Straight down
                    bullet["y"] -= 5

                # Check if enemy bullet hits player
                if check_collision(bullet, self.player):
                    # Only damage if not invincible
                    if not is_player_invincible(self.player):
                        # Apply control inversion if it's an inverted bullet (NO DAMAGE!)
                        if bullet.get("inverts_controls", False):
                            self.player = apply_control_inversion(
                                self.player, 300
                            )  # 5 seconds at 60fps
                            # Purple bullets don't damage, only invert!
                        else:
                            # Regular bullets damage and give invincibility
                            self.player = lose_life(self.player)
                            self.player["invincible_frames"] = 120  # 2 seconds at 60fps

                        # Check if player died
                        if not is_player_alive(self.player):
                            # Transfer session coins to total
                            self.player_data["total_coins"] += self.player.get(
                                "coins", 0
                            )
                            self.player_data["stats"]["deaths"] = (
                                self.player_data["stats"].get("deaths", 0) + 1
                            )

                            # Save and show game over
                            save_player_data(self.player_data)
                            self.enter_game_over()
                        else:
                            # Respawn with invincibility
                            self.player = respawn_player(self.player)

                    # Bullet hits player - remove it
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
            # Award coin for wave completion
            self.player_data = award_wave_completion_coins(self.player_data)
            self.player["coins"] = self.player.get("coins", 0) + 1  # Session coins
            save_player_data(self.player_data)  # Save immediately after earning coins

            self.waves = increment_wave(self.waves)

            # Determine what content to spawn for this wave
            content = get_next_wave_content(self.waves)

            if content["type"] == "complete":
                # Game complete - show victory screen
                self.enter_victory()
            elif content["type"] == "boss":
                # Spawn boss with random traits
                self.boss = create_boss()
                self.boss = assign_boss_traits(self.boss)
                self.boss["action_counter"] = 0
                self.boss["direction"] = 1
            elif content["type"] == "sidescroll":
                # Enter sidescroll mode at wave 3
                self.enter_sidescroll()
            elif content["type"] == "jrpg":
                # Enter JRPG mode at wave 5
                self.enter_jrpg()
            elif content["type"] == "invaders":
                # Regular invaders mode
                self.aliens = create_alien_grid(self.waves)

        # Boss AI and trait behaviors
        if self.boss and is_boss_alive(self.boss):
            action_counter = self.boss.get("action_counter", 0) + 1
            self.boss["action_counter"] = action_counter
            traits = self.boss.get("traits", [])

            if isinstance(traits, list):
                # Basic boss movement - slide back and forth (FASTER!)
                if action_counter % 30 == 0:  # Move twice as often (was 60)
                    direction = self.boss.get("direction", 1)
                    boss_x = self.boss["x"]
                    if boss_x >= SCREEN_WIDTH - 60:
                        direction = -1
                    elif boss_x <= 60:
                        direction = 1
                    self.boss["direction"] = direction
                    self.boss["x"] = boss_x + direction * 20  # Move faster (was 10)

                # Rush Attack trait
                if "rush_attack" in traits and action_counter % 180 == 0:
                    # Quick dash toward player
                    if self.boss["y"] > 300:
                        self.boss["y"] = self.boss["y"] - 50

                # Teleport trait
                if "teleport" in traits and action_counter % 200 == 0:
                    import random

                    self.boss["x"] = random.randint(100, SCREEN_WIDTH - 100)

                # Rapid Fire trait (MUCH FASTER!)
                if (
                    "rapid_fire" in traits and action_counter % 10 == 0
                ):  # Was 20, now 10
                    # Boss shoots at player
                    boss_bullet = {
                        "x": self.boss["x"],
                        "y": self.boss["y"] - 30,
                        "enemy": True,
                    }
                    self.bullets.append(boss_bullet)

                # Spread Shot trait (MORE BULLETS!)
                if (
                    "spread_shot" in traits and action_counter % 25 == 0
                ):  # Was 40, now 25
                    for offset in [-30, -15, 0, 15, 30]:  # 5 bullets instead of 3!
                        boss_bullet = {
                            "x": self.boss["x"] + offset,
                            "y": self.boss["y"] - 30,
                            "enemy": True,
                        }
                        self.bullets.append(boss_bullet)

                # Homing Missiles trait (MORE FREQUENT!)
                if (
                    "homing_missiles" in traits and action_counter % 60 == 0
                ):  # Was 120, now 60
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
                    self.bullets.remove(bullet)

                    # Damage alien and add hit animation
                    alien["health"] = alien.get("health", 1) - 1
                    alien["hit_flash"] = 10  # Flash for 10 frames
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
                    self.bullets.remove(bullet)
                    self.boss = damage_boss(self.boss, 1)
                    self.score = increase_score(self.score, 5)

            if not is_boss_alive(self.boss):
                self.score = increase_score(self.score, 100)

                # Award bonus coins for boss defeat
                self.player_data = award_boss_defeat_coins(self.player_data)
                self.player["coins"] = self.player.get("coins", 0) + 5  # Session coins

                self.boss = None

                # After boss defeat, go to shop
                # Wave will increment on next frame when wave complete check runs
                save_player_data(self.player_data)
                self.enter_shop()

        # Move powerups
        new_powerups = []
        for powerup in self.powerups:
            moved_powerup = move_powerup(powerup)
            if moved_powerup["y"] > 0:
                # Check player collision
                if check_collision(self.player, moved_powerup):
                    if moved_powerup["type"] == "coin":
                        self.player = collect_coin(self.player)

                        # Apply Boltz's 2x coin bonus
                        boltz_relationship = self.player_data[
                            "shopkeeper_relationships"
                        ].get("boltz", {"hearts": 0, "romanced": False})
                        if boltz_relationship.get("romanced", False):
                            self.player = collect_coin(
                                self.player
                            )  # Collect again for 2x!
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
                    alien_type = alien.get("type", "basic")

                    if alien_type == "shooter":
                        # Purple (shooter) aliens shoot 3-way spread of inverted bullets
                        for angle_offset in [-15, 0, 15]:  # degrees
                            import math

                            alien_bullet = create_inverted_bullet(
                                alien["x"], alien["y"] - 15
                            )
                            # Add velocity for angled shots
                            angle_rad = math.radians(angle_offset)
                            alien_bullet["vx"] = math.sin(angle_rad) * 3
                            alien_bullet["vy"] = -5  # Downward velocity
                            self.bullets.append(alien_bullet)

                    elif alien_type == "tank":
                        # Orange (tank) aliens shoot 2-bullet burst
                        for x_offset in [-5, 5]:
                            alien_bullet = {
                                "x": alien["x"] + x_offset,
                                "y": alien["y"] - 15,
                                "enemy": True,
                            }
                            self.bullets.append(alien_bullet)

                    elif alien_type == "bouncer":
                        # Blue (bouncer) aliens shoot angled bouncing bullets
                        import math
                        import random

                        # Random angle between -45 and 45 degrees
                        angle = random.uniform(-45, 45)
                        angle_rad = math.radians(angle)
                        speed = 6

                        alien_bullet = {
                            "x": alien["x"],
                            "y": alien["y"] - 15,
                            "enemy": True,
                            "vx": math.sin(angle_rad) * speed,
                            "vy": -math.cos(angle_rad) * speed,
                            "bouncing": True,
                        }
                        self.bullets.append(alien_bullet)

                    else:
                        # Basic aliens shoot single bullet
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
                is_inverted=bullet.get("inverts_controls", False),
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

            # Flash red when hit
            if alien.get("hit_flash", 0) > 0:
                alien_sprite.color = (255, 100, 100)  # Red tint
                alien["hit_flash"] -= 1
            else:
                alien_sprite.color = (255, 255, 255)  # Normal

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

    def draw_shop(self):
        """Render the shop UI"""
        # Update shopkeeper sprite position (animation handled in update)
        if self.shopkeeper_sprite and self.shopkeeper_sprite_list:
            self.shopkeeper_sprite.center_x = SCREEN_WIDTH // 2
            self.shopkeeper_sprite.center_y = SCREEN_HEIGHT - 120
            self.shopkeeper_sprite_list.draw()

        # Draw shop title
        arcade.draw_text(
            "🛍️ COSMIC UPGRADE EMPORIUM 🛍️",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 30,
            arcade.color.GOLD,
            20,
            anchor_x="center",
            bold=True,
        )

        # Draw coin info
        total_coins = self.player_data["total_coins"]
        session_coins = self.player.get("coins", 0)
        arcade.draw_text(
            f"Total: {total_coins}💰 | Session: +{session_coins}💰",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 55,
            arcade.color.WHITE,
            16,
            anchor_x="center",
        )

        # Draw shopkeeper info and hearts
        info = get_shopkeeper_info(self.current_shopkeeper)
        relationship = self.player_data["shopkeeper_relationships"].get(
            self.current_shopkeeper, {"hearts": 0, "romanced": False, "coins_spent": 0}
        )
        hearts = relationship.get("hearts", 0)
        romanced = relationship.get("romanced", False)
        heart_str = "❤️" * hearts + "🖤" * (5 - hearts)

        # Add romance indicator
        if romanced:
            name_text = f"💕 {info['full_name']} 💕 {heart_str}"
            name_color = arcade.color.PINK
        else:
            name_text = f"{info['full_name']} {heart_str}"
            name_color = arcade.color.CYAN

        arcade.draw_text(
            name_text,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 200,
            name_color,
            14,
            anchor_x="center",
        )

        # Show active romance bonus
        if romanced:
            bonus = get_romance_bonus(self.current_shopkeeper)
            arcade.draw_text(
                f"💖 Bonus: {bonus['description']}",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT - 175,
                arcade.color.GOLD,
                12,
                anchor_x="center",
            )

        # Draw dialogue
        dialogue = get_shopkeeper_dialogue(self.current_shopkeeper, hearts)
        arcade.draw_text(
            f'"{dialogue}"',
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 225,
            arcade.color.WHITE,
            12,
            anchor_x="center",
            width=700,
            align="center",
        )

        # Draw shop items (max 8 visible)
        y_start = 320
        visible_items = self.shop_items_list[:8]

        for i, item in enumerate(visible_items):
            y = y_start - i * 35

            # Get current level and price
            current_level = self.player_data["permanent_upgrades"].get(
                item["key"], 0 if item["type"] == "numeric" else False
            )
            price = get_upgrade_price(item["key"], current_level)

            # Apply Zara's romance discount
            relationship = self.player_data["shopkeeper_relationships"].get(
                self.current_shopkeeper, {"hearts": 0, "romanced": False}
            )
            romanced = relationship.get("romanced", False)
            price = apply_romance_discount(price, self.current_shopkeeper, romanced)

            can_afford = can_purchase_upgrade(self.player_data, item["key"])

            # Highlight selected item
            if i == self.shop_selected_index:
                prefix = "→ "
            else:
                prefix = "  "

            # Format level display
            if item["type"] == "boolean":
                level_str = "Owned" if current_level else f"[{price}💰]"
            else:
                level_str = f"Lv {current_level}/{item['max_level']} [{price}💰]"

            # Color based on affordability
            if not can_afford:
                color = arcade.color.DARK_GRAY
            elif i == self.shop_selected_index:
                color = arcade.color.YELLOW
            else:
                color = arcade.color.WHITE

            arcade.draw_text(
                f"{prefix}{item['name']:20} {level_str}",
                50,
                y,
                color,
                14,
            )

        # Draw controls
        relationship = self.player_data["shopkeeper_relationships"].get(
            self.current_shopkeeper, {"hearts": 0, "romanced": False, "coins_spent": 0}
        )

        if is_romance_unlocked(relationship):
            if relationship.get("romanced", False):
                controls_text = "[↑↓] Navigate  [ENTER] Purchase  [D] Date 💕  [R] Continue  [ESC] Quit"
            else:
                controls_text = "[↑↓] Navigate  [ENTER] Purchase  [D] Romance! 💖  [R] Continue  [ESC] Quit"
        else:
            controls_text = "[↑↓] Navigate  [ENTER] Purchase  [R] Continue  [ESC] Quit"

        arcade.draw_text(
            controls_text,
            SCREEN_WIDTH // 2,
            30,
            arcade.color.LIGHT_GRAY,
            12,
            anchor_x="center",
        )

        # Draw lives indicator
        lives = self.player_data["permanent_upgrades"].get("extra_lives", 0) + 3
        arcade.draw_text(
            f"Starting Lives: {'❤️' * lives}",
            SCREEN_WIDTH // 2,
            10,
            arcade.color.RED,
            14,
            anchor_x="center",
        )

    def draw_dating(self):
        """Render the dating screen"""
        # Draw shopkeeper sprite
        if self.shopkeeper_sprite and self.shopkeeper_sprite_list:
            self.shopkeeper_sprite.center_x = SCREEN_WIDTH // 2
            self.shopkeeper_sprite.center_y = SCREEN_HEIGHT - 120
            self.shopkeeper_sprite_list.draw()

        # Title
        info = get_shopkeeper_info(self.current_shopkeeper)
        relationship = self.player_data["shopkeeper_relationships"].get(
            self.current_shopkeeper, {"hearts": 0, "romanced": False, "coins_spent": 0}
        )
        hearts = relationship.get("hearts", 0)
        romanced = relationship.get("romanced", False)

        if romanced:
            title = f"💕 Date with {info['full_name']} 💕"
            title_color = arcade.color.PINK
        else:
            title = f"💖 Romance {info['full_name']}? 💖"
            title_color = arcade.color.RED

        arcade.draw_text(
            title,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 30,
            title_color,
            22,
            anchor_x="center",
            bold=True,
        )

        # Heart display
        heart_str = "❤️" * hearts + "🖤" * (5 - hearts)
        arcade.draw_text(
            heart_str,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 200,
            arcade.color.RED,
            20,
            anchor_x="center",
        )

        # Dating prompt
        if not romanced:
            arcade.draw_text(
                "You've earned 5 hearts! Take them on a date to unlock romance!",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT - 240,
                arcade.color.YELLOW,
                14,
                anchor_x="center",
                width=700,
                align="center",
            )
        else:
            bonus = get_romance_bonus(self.current_shopkeeper)
            arcade.draw_text(
                f"Romance Bonus Active: {bonus['description']}",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT - 240,
                arcade.color.GREEN,
                14,
                anchor_x="center",
                width=700,
                align="center",
            )

        # Dating choices
        y_start = 360
        arcade.draw_text(
            "Choose a date location:",
            SCREEN_WIDTH // 2,
            y_start + 40,
            arcade.color.WHITE,
            18,
            anchor_x="center",
            bold=True,
        )

        for i, choice in enumerate(self.dating_choices):
            y = y_start - i * 50

            # Highlight selected
            if i == self.dating_selected_index:
                prefix = "→ "
                color = arcade.color.YELLOW
            else:
                prefix = "  "
                color = arcade.color.WHITE

            hearts_text = "❤️" * choice["hearts_gained"]
            arcade.draw_text(
                f"{prefix}{choice['text']} {hearts_text}",
                SCREEN_WIDTH // 2 - 200,
                y,
                color,
                16,
                bold=(i == self.dating_selected_index),
            )

        # Controls
        arcade.draw_text(
            "[↑↓] Navigate  [ENTER] Choose  [ESC] Back to Shop",
            SCREEN_WIDTH // 2,
            30,
            arcade.color.LIGHT_GRAY,
            12,
            anchor_x="center",
        )

    def draw_start_screen(self):
        """Render the start screen"""
        # Title
        arcade.draw_text(
            "SPACE INVADERS",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 150,
            arcade.color.CYAN,
            60,
            anchor_x="center",
            bold=True,
        )

        # Subtitle
        arcade.draw_text(
            "🛍️ With Shop & Romance System 💖",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 220,
            arcade.color.MAGENTA,
            20,
            anchor_x="center",
        )

        # Instructions
        instructions = [
            "HOW TO PLAY:",
            "",
            "← → : Move ship",
            "SPACE : Shoot",
            "",
            "ENEMIES:",
            "🔴 Red: Basic alien (damages)",
            "🟣 Purple: Control inverter (no damage!)",
            "🟠 Orange: Tank (2 bullets, high HP)",
            "🔵 Blue: Bouncer (angled bouncing bullets)",
            "",
            "SURVIVE, EARN COINS, BUY UPGRADES!",
            "Romance shopkeepers for bonuses! 💕",
        ]

        y = 350
        for line in instructions:
            color = (
                arcade.color.YELLOW
                if ":" in line and line != ":"
                else arcade.color.WHITE
            )
            size = 16 if ":" in line else 14
            arcade.draw_text(
                line,
                SCREEN_WIDTH // 2,
                y,
                color,
                size,
                anchor_x="center",
                bold=":" in line,
            )
            y -= 25

        # Start prompt
        arcade.draw_text(
            "Press ENTER to Start",
            SCREEN_WIDTH // 2,
            60,
            arcade.color.GREEN,
            24,
            anchor_x="center",
            bold=True,
        )

        # Your stats
        total_coins = self.player_data["total_coins"]
        extra_lives = self.player_data["permanent_upgrades"].get("extra_lives", 0)
        arcade.draw_text(
            f"Total Coins: {total_coins} 💰 | Starting Lives: {3 + extra_lives} ❤️",
            SCREEN_WIDTH // 2,
            20,
            arcade.color.GOLD,
            14,
            anchor_x="center",
        )

    def draw_game_over(self):
        """Render the game over screen"""
        # Game over title
        arcade.draw_text(
            "GAME OVER",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 150,
            arcade.color.RED,
            60,
            anchor_x="center",
            bold=True,
        )

        # Git gud message
        arcade.draw_text(
            self.game_over_message,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 220,
            arcade.color.ORANGE,
            24,
            anchor_x="center",
            width=700,
            align="center",
        )

        # Stats
        arcade.draw_text(
            f"Final Score: {self.score}",
            SCREEN_WIDTH // 2,
            300,
            arcade.color.YELLOW,
            20,
            anchor_x="center",
        )

        arcade.draw_text(
            f"Waves Survived: {self.waves}",
            SCREEN_WIDTH // 2,
            260,
            arcade.color.CYAN,
            20,
            anchor_x="center",
        )

        session_coins = self.player.get("coins", 0)
        arcade.draw_text(
            f"Coins Earned: {session_coins} 💰",
            SCREEN_WIDTH // 2,
            220,
            arcade.color.GOLD,
            20,
            anchor_x="center",
        )

        # Options
        arcade.draw_text(
            "Press ENTER to Continue to Shop",
            SCREEN_WIDTH // 2,
            100,
            arcade.color.GREEN,
            18,
            anchor_x="center",
        )

        arcade.draw_text(
            "Press ESC to Quit",
            SCREEN_WIDTH // 2,
            60,
            arcade.color.LIGHT_GRAY,
            14,
            anchor_x="center",
        )

    def draw_victory(self):
        """Render the victory screen"""
        # Victory title with sparkles
        arcade.draw_text(
            "🎉 VICTORY! 🎉",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 120,
            arcade.color.GOLD,
            70,
            anchor_x="center",
            bold=True,
        )

        # Congratulations message
        arcade.draw_text(
            "You've conquered all 3 sectors!",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 200,
            arcade.color.CYAN,
            24,
            anchor_x="center",
        )

        # Stats display
        stats_y = 350
        arcade.draw_text(
            f"Final Score: {self.score}",
            SCREEN_WIDTH // 2,
            stats_y,
            arcade.color.YELLOW,
            22,
            anchor_x="center",
            bold=True,
        )

        arcade.draw_text(
            f"Waves Completed: {self.waves}",
            SCREEN_WIDTH // 2,
            stats_y - 50,
            arcade.color.WHITE,
            20,
            anchor_x="center",
        )

        session_coins = self.player.get("coins", 0)
        total_coins = self.player_data["total_coins"]
        arcade.draw_text(
            f"Total Coins: {total_coins} 💰 (Session: +{session_coins})",
            SCREEN_WIDTH // 2,
            stats_y - 100,
            arcade.color.GOLD,
            20,
            anchor_x="center",
        )

        bosses_defeated = self.player_data["stats"].get("bosses_defeated", 0)
        arcade.draw_text(
            f"Bosses Defeated: {bosses_defeated} 👾",
            SCREEN_WIDTH // 2,
            stats_y - 150,
            arcade.color.PURPLE,
            20,
            anchor_x="center",
        )

        # Celebration message
        arcade.draw_text(
            "You are a true Space Defender!",
            SCREEN_WIDTH // 2,
            120,
            arcade.color.GREEN,
            18,
            anchor_x="center",
            italic=True,
        )

        # Continue options
        arcade.draw_text(
            "Press ENTER to visit the Shop",
            SCREEN_WIDTH // 2,
            80,
            arcade.color.LIGHT_BLUE,
            16,
            anchor_x="center",
        )

        arcade.draw_text(
            "Press ESC to Quit",
            SCREEN_WIDTH // 2,
            50,
            arcade.color.LIGHT_GRAY,
            14,
            anchor_x="center",
        )

    def draw_sidescroll(self):
        """Render sidescroll mode"""
        # Draw scrolling background effect
        for i in range(0, SCREEN_WIDTH + 100, 100):
            x = i - (self.sidescroll_scroll_x % 100)
            arcade.draw_line(x, 0, x, SCREEN_HEIGHT, arcade.color.DARK_GRAY, 1)

        # Draw player
        self.player_sprite.center_x = self.player["x"]
        self.player_sprite.center_y = self.player["y"]
        self.player_sprite_list.draw()

        # Draw enemies
        self.alien_sprite_list.clear()
        for enemy in self.sidescroll_enemies:
            alien_sprite = create_alien_sprite(enemy.get("type", "basic"))
            alien_sprite.center_x = enemy["x"]
            alien_sprite.center_y = enemy["y"]
            self.alien_sprite_list.append(alien_sprite)
        self.alien_sprite_list.draw()

        # Draw bullets
        self.bullet_sprite_list.clear()
        for bullet in self.bullets:
            bullet_sprite = create_bullet_sprite(is_enemy=bullet.get("enemy", False))
            bullet_sprite.center_x = bullet["x"]
            bullet_sprite.center_y = bullet["y"]
            self.bullet_sprite_list.append(bullet_sprite)
        self.bullet_sprite_list.draw()

        # Draw UI
        arcade.draw_text(
            "SIDE-SCROLLING BONUS STAGE!",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 30,
            arcade.color.CYAN,
            20,
            anchor_x="center",
            bold=True,
        )

        time_left = (self.sidescroll_max_duration - self.sidescroll_duration) // 60
        arcade.draw_text(
            f"Time: {time_left}s | Score: {self.score}",
            10,
            SCREEN_HEIGHT - 60,
            arcade.color.YELLOW,
            16,
        )

    def draw_jrpg(self):
        """Render JRPG combat mode"""
        if not self.jrpg_battle:
            return

        # Draw title
        arcade.draw_text(
            "JRPG BATTLE!",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 40,
            arcade.color.GOLD,
            24,
            anchor_x="center",
            bold=True,
        )

        # Draw player HP
        player_hp = self.jrpg_battle["player_hp"]
        player_max_hp = self.jrpg_battle["player_max_hp"]
        hp_percent = player_hp / player_max_hp

        # HP bar as text blocks
        hp_blocks = int(hp_percent * 20)
        hp_bar = "█" * hp_blocks + "░" * (20 - hp_blocks)

        arcade.draw_text(
            f"Player HP: {player_hp}/{player_max_hp}",
            150,
            SCREEN_HEIGHT - 100,
            arcade.color.GREEN if hp_percent > 0.5 else arcade.color.RED,
            16,
            anchor_x="center",
            bold=True,
        )
        arcade.draw_text(
            hp_bar,
            150,
            SCREEN_HEIGHT - 125,
            arcade.color.GREEN if hp_percent > 0.5 else arcade.color.RED,
            14,
            anchor_x="center",
        )

        # Draw enemies
        enemies = self.jrpg_battle["enemies"]
        for i, enemy in enumerate(enemies):
            y_pos = 400 - i * 80

            # Enemy name and HP
            enemy_name = enemy["type"].capitalize()
            arcade.draw_text(
                f"{i + 1}. {enemy_name}",
                500,
                y_pos + 20,
                arcade.color.CYAN
                if i == self.jrpg_target_index
                else arcade.color.WHITE,
                16,
                bold=i == self.jrpg_target_index,
            )

            # Enemy HP bar as text
            hp_percent = enemy["hp"] / enemy["max_hp"]
            hp_blocks = int(hp_percent * 10)
            hp_bar = "█" * hp_blocks + "░" * (10 - hp_blocks)

            arcade.draw_text(
                f"HP: {hp_bar} {enemy['hp']}/{enemy['max_hp']}",
                500,
                y_pos - 5,
                arcade.color.RED if hp_percent < 0.5 else arcade.color.WHITE,
                12,
            )

        # Draw menu
        menu_options = ["Attack", "Defend", "Skills (TODO)"]

        if self.jrpg_in_target_select:
            arcade.draw_text(
                "Select Target (↑↓ to choose, ENTER to confirm)",
                SCREEN_WIDTH // 2,
                150,
                arcade.color.YELLOW,
                14,
                anchor_x="center",
            )
        else:
            arcade.draw_text(
                "Your Turn:",
                100,
                200,
                arcade.color.WHITE,
                18,
                bold=True,
            )

            for i, option in enumerate(menu_options):
                y = 160 - i * 30
                color = (
                    arcade.color.YELLOW
                    if i == self.jrpg_menu_index
                    else arcade.color.WHITE
                )
                prefix = "→ " if i == self.jrpg_menu_index else "  "
                arcade.draw_text(
                    f"{prefix}{option}",
                    100,
                    y,
                    color,
                    16,
                )

        # Draw battle message
        if self.jrpg_battle_message:
            arcade.draw_text(
                self.jrpg_battle_message,
                SCREEN_WIDTH // 2,
                50,
                arcade.color.CYAN,
                14,
                anchor_x="center",
            )

        # Draw controls
        arcade.draw_text(
            "[↑↓] Navigate  [ENTER] Confirm  [ESC] Back",
            SCREEN_WIDTH // 2,
            20,
            arcade.color.LIGHT_GRAY,
            12,
            anchor_x="center",
        )

    def on_draw(self):
        """Render the screen"""
        self.clear()

        # Render based on game state
        if self.game_state == START:
            self.draw_start_screen()
            return

        if self.game_state == SHOP:
            self.draw_shop()
            return

        if self.game_state == DATING:
            self.draw_dating()
            return

        if self.game_state == GAME_OVER:
            self.draw_game_over()
            return

        if self.game_state == VICTORY:
            self.draw_victory()
            return

        if self.game_state == SIDESCROLL:
            self.draw_sidescroll()
            return

        if self.game_state == JRPG:
            self.draw_jrpg()
            return

        # PLAYING state rendering
        # Update player sprite position from game state
        self.player_sprite.center_x = self.player["x"]
        self.player_sprite.center_y = self.player["y"]

        # Flash player white when invincible (hit animation)
        if is_player_invincible(self.player):
            # Flash effect: show/hide sprite every 5 frames
            if (self.player.get("invincible_frames", 0) // 5) % 2 == 0:
                self.player_sprite.alpha = 128  # Semi-transparent
            else:
                self.player_sprite.alpha = 255  # Fully visible
        else:
            self.player_sprite.alpha = 255

        # Draw everything
        self.player_sprite_list.draw()
        self.bullet_sprite_list.draw()
        self.alien_sprite_list.draw()
        self.boss_sprite_list.draw()
        self.powerup_sprite_list.draw()

        # Draw score, wave, coins, and lives
        session_coins = self.player.get("coins", 0)
        total_coins = self.player_data["total_coins"]
        lives = self.player.get("lives", 3)
        lives_str = "❤️" * lives
        arcade.draw_text(
            f"Score: {self.score}  Wave: {self.waves}  Coins: {total_coins} (+{session_coins})  {lives_str}",
            10,
            SCREEN_HEIGHT - 30,
            arcade.color.WHITE,
            20,
        )

        # Draw control inversion warning
        if self.player.get("controls_inverted", False):
            timer = self.player.get("inversion_timer", 0)
            seconds_left = timer / 60  # Convert frames to seconds
            arcade.draw_text(
                f"⚠ CONTROLS INVERTED! ({seconds_left:.1f}s) ⚠",
                SCREEN_WIDTH // 2 - 180,
                SCREEN_HEIGHT // 2,
                arcade.color.MAGENTA,
                24,
                bold=True,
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
        # Start screen controls
        if self.game_state == START:
            if symbol == arcade.key.ENTER:
                self.start_new_run()
            elif symbol == arcade.key.ESCAPE:
                self.close()
            return

        # Game over controls
        if self.game_state == GAME_OVER:
            if symbol == arcade.key.ENTER:
                # Go to shop
                self.enter_shop()
            elif symbol == arcade.key.ESCAPE:
                self.close()
            return

        # Victory screen controls
        if self.game_state == VICTORY:
            if symbol == arcade.key.ENTER:
                # Go to shop to spend earned coins
                self.enter_shop()
            elif symbol == arcade.key.ESCAPE:
                self.close()
            return

        # JRPG controls
        if self.game_state == JRPG and self.jrpg_battle:
            if self.jrpg_in_target_select:
                # In target selection mode
                if symbol == arcade.key.UP:
                    self.jrpg_target_index = max(0, self.jrpg_target_index - 1)
                elif symbol == arcade.key.DOWN:
                    max_index = len(self.jrpg_battle["enemies"]) - 1
                    self.jrpg_target_index = min(max_index, self.jrpg_target_index + 1)
                elif symbol == arcade.key.ENTER:
                    # Execute attack on selected target
                    self.jrpg_battle = jrpg_player_attack(
                        self.jrpg_battle, self.jrpg_target_index
                    )
                    self.jrpg_battle_message = (
                        f"You attacked enemy {self.jrpg_target_index + 1}!"
                    )
                    self.jrpg_in_target_select = False

                    # Enemy turn if battle not over
                    if not is_jrpg_battle_won(
                        self.jrpg_battle
                    ) and not is_jrpg_battle_lost(self.jrpg_battle):
                        self.jrpg_battle = jrpg_enemy_turn(self.jrpg_battle)
                        self.jrpg_battle_message = "Enemy attacked!"
                elif symbol == arcade.key.ESCAPE:
                    # Cancel target selection
                    self.jrpg_in_target_select = False
                    self.jrpg_battle_message = ""
            else:
                # In menu selection mode
                if symbol == arcade.key.UP:
                    self.jrpg_menu_index = max(0, self.jrpg_menu_index - 1)
                elif symbol == arcade.key.DOWN:
                    self.jrpg_menu_index = min(2, self.jrpg_menu_index + 1)
                elif symbol == arcade.key.ENTER:
                    if self.jrpg_menu_index == 0:  # Attack
                        self.jrpg_in_target_select = True
                        self.jrpg_target_index = 0
                        self.jrpg_battle_message = "Select target..."
                    elif self.jrpg_menu_index == 1:  # Defend
                        self.jrpg_battle = jrpg_player_defend(self.jrpg_battle)
                        self.jrpg_battle_message = "You defend!"

                        # Enemy turn
                        if not is_jrpg_battle_won(
                            self.jrpg_battle
                        ) and not is_jrpg_battle_lost(self.jrpg_battle):
                            self.jrpg_battle = jrpg_enemy_turn(self.jrpg_battle)
                            self.jrpg_battle_message = (
                                "Enemy attacked! (Damage reduced)"
                            )
                    elif self.jrpg_menu_index == 2:  # Skills
                        self.jrpg_battle_message = "Skills not implemented yet!"
            return

        # Shop controls
        if self.game_state == SHOP:
            if symbol == arcade.key.UP:
                self.shop_selected_index = max(0, self.shop_selected_index - 1)
            elif symbol == arcade.key.DOWN:
                self.shop_selected_index = min(
                    len(self.shop_items_list) - 1, self.shop_selected_index + 1
                )
            elif symbol == arcade.key.ENTER:
                # Purchase selected item
                if self.shop_selected_index < len(self.shop_items_list):
                    item = self.shop_items_list[self.shop_selected_index]
                    result = purchase_upgrade(
                        self.player_data, item["key"], self.current_shopkeeper
                    )

                    if result["success"]:
                        self.player_data = result["player_data"]

                        # Update relationship hearts
                        relationship = self.player_data["shopkeeper_relationships"][
                            self.current_shopkeeper
                        ]
                        coins_spent = relationship.get("coins_spent", 0)
                        new_hearts = calculate_hearts(coins_spent)
                        self.player_data["shopkeeper_relationships"][
                            self.current_shopkeeper
                        ]["hearts"] = new_hearts

                        # Save immediately
                        save_player_data(self.player_data)
            elif symbol == arcade.key.D:
                # Dating menu - check if romance unlocked for current shopkeeper
                relationship = self.player_data["shopkeeper_relationships"].get(
                    self.current_shopkeeper,
                    {"hearts": 0, "romanced": False, "coins_spent": 0},
                )
                if is_romance_unlocked(relationship):
                    self.enter_dating()
            elif symbol == arcade.key.R:
                # Continue playing (don't reset waves!)
                save_player_data(self.player_data)
                self.game_state = PLAYING
            elif symbol == arcade.key.ESCAPE:
                self.close()
            return

        # Dating controls
        if self.game_state == DATING:
            if symbol == arcade.key.UP:
                self.dating_selected_index = max(0, self.dating_selected_index - 1)
            elif symbol == arcade.key.DOWN:
                self.dating_selected_index = min(
                    len(self.dating_choices) - 1, self.dating_selected_index + 1
                )
            elif symbol == arcade.key.ENTER:
                # Go on the date!
                choice = self.dating_choices[self.dating_selected_index]
                relationship = self.player_data["shopkeeper_relationships"][
                    self.current_shopkeeper
                ]

                # First date unlocks romance
                if not relationship.get("romanced", False):
                    self.player_data["shopkeeper_relationships"][
                        self.current_shopkeeper
                    ] = unlock_romance(relationship)
                    save_player_data(self.player_data)

                # Return to shop
                self.game_state = SHOP
            elif symbol == arcade.key.ESCAPE:
                # Back to shop
                self.game_state = SHOP
            return

        # Playing and sidescroll controls
        if symbol == arcade.key.LEFT:
            self.left_pressed = True
        elif symbol == arcade.key.RIGHT:
            self.right_pressed = True
        elif symbol == arcade.key.UP:
            self.up_pressed = True
        elif symbol == arcade.key.DOWN:
            self.down_pressed = True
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
        elif symbol == arcade.key.UP:
            self.up_pressed = False
        elif symbol == arcade.key.DOWN:
            self.down_pressed = False
        elif symbol == arcade.key.SPACE:
            self.space_pressed = False


def main():
    """Main function to run the game"""
    game = SpaceInvadersGame()
    arcade.run()


if __name__ == "__main__":
    main()
