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
    move_coin,
    should_drop_coin,
    create_wave_counter,
    increment_wave,
    is_boss_wave,
    assign_boss_traits,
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
    jrpg_player_use_skill,
    jrpg_enemy_turn,
    is_jrpg_battle_won,
    is_jrpg_battle_lost,
    get_jrpg_player_max_hp,
    # Combo system
    create_combo_state,
    increment_combo_streak,
    apply_combo_to_score,
    tick_combo_timer,
    get_combo_display_text,
    reset_combo,
    get_combo_hud_text,
    get_combo_timer_percentage,
    get_combo_timer_color,
    # Sidescroll enhancements
    create_sidescroll_obstacle,
    move_sidescroll_obstacle,
    create_sidescroll_boss,
    damage_sidescroll_boss,
    is_sidescroll_boss_alive,
    get_sidescroll_boss_phase,
    update_sidescroll_boss_position,
    # JRPG boss
    create_jrpg_boss_battle,
    jrpg_boss_take_damage,
    get_jrpg_boss_phase,
    is_jrpg_boss_alive,
    get_jrpg_boss_damage_multiplier,
    jrpg_boss_special_attack,
)

# Import GenreHandlerRegistry for extensible genre dispatch
from game_architecture import GenreHandlerRegistry

# Game constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Rogue-Vibe"

# Game states
START = "start"
PLAYING = "playing"
SIDESCROLL = "sidescroll"
JRPG = "jrpg"
MATCH3 = "match3"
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
        self.start_screen_frame = 0  # For pulsing animation

        # Initialize placeholder values (will be set in start_new_run)
        self.player = {"x": 400, "y": 50, "lives": 3, "powerups": {}, "coins": 0}
        self.bullets = []
        self.aliens = []
        self.score = 0
        self.waves = 0
        self.boss = None
        self.powerups = []  # NOTE: Now stores coins instead of powerups (enemies drop coins)
        self.current_powerup_count = 0  # Tracks permanent shop upgrades
        self.combo = create_combo_state()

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
        self.sidescroll_obstacles = []
        self.sidescroll_boss = None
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
        self.powerup_sprite_list = (
            arcade.SpriteList()
        )  # Coins (kept name for compatibility)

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
        self.powerups = []  # Coins dropped by enemies
        self.current_powerup_count = 0
        self.combo = create_combo_state()
        self.game_state = PLAYING

    def enter_shop(self):
        """Transition to shop state"""
        self.game_state = SHOP
        self.shop_selected_index = 0

        # Clear all bullets during transition
        self.bullets = []

        # Reset combo when entering shop
        self.combo = reset_combo(self.combo)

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

        # Reset player position and rotation (important for sidescroller)
        self.player["y"] = 50
        self.player_sprite.angle = 0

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
        self.sidescroll_obstacles = []  # Environmental hazards

        # Clear all bullets during transition
        self.bullets = []

        # Reset combo when entering sidescroll
        self.combo = reset_combo(self.combo)

        # Reset player sprite angle (will be set to 90 in draw)
        self.player_sprite.angle = 0

        # Check if this is a boss wave (wave 6)
        if self.waves == 6:
            # Boss mode - spawn boss instead of regular enemies
            self.sidescroll_boss = create_sidescroll_boss(wave=self.waves)
            print(
                f"🎯 SIDESCROLL BOSS SPAWNED! Health: {self.sidescroll_boss['health']}"
            )
        else:
            # Regular sidescroll - spawn initial enemies
            self.sidescroll_boss = None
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
        self.jrpg_menu_index = 0
        self.jrpg_target_index = 0
        self.jrpg_in_target_select = False
        self.jrpg_battle_message = ""

        # Clear all bullets during transition
        self.bullets = []

        # Check if this is a boss wave (wave 9)
        if self.waves == 9:
            # Boss battle!
            self.jrpg_battle = create_jrpg_boss_battle(wave=self.waves)
            print(f"⚔️ JRPG BOSS BATTLE! {self.jrpg_battle['boss']['name']}")
        else:
            # Regular battle
            self.jrpg_battle = create_jrpg_battle(self.waves)

        # Sync player HP with lives (100 base HP)
        self.jrpg_battle["player_hp"] = get_jrpg_player_max_hp(self.player)
        self.jrpg_battle["player_max_hp"] = get_jrpg_player_max_hp(self.player)
        self.jrpg_menu_index = 0
        self.jrpg_target_index = 0
        self.jrpg_in_target_select = False
        self.jrpg_in_skill_select = False
        self.jrpg_skill_index = 0
        self.jrpg_battle_message = "Battle Start!"
        self.jrpg_damage_numbers = []  # List of floating damage numbers
        self.jrpg_animation_timer = 0

    def update_sidescroll(self):
        """Update sidescroll mode"""
        import random

        # Scroll background
        self.sidescroll_scroll_x += 3

        # Update coins (move left in sidescroll)
        new_coins = []
        for coin in self.powerups:
            coin["x"] -= 2  # Move left

            # Check collection
            if check_collision(coin, self.player):
                # Collect coin
                self.player = collect_coin(self.player)
                # Apply Boltz romance bonus (2x coins)
                if self.player_data["shopkeeper_relationships"]["boltz"]["romanced"]:
                    self.player = collect_coin(self.player)
            elif coin["x"] > -50:  # Keep if still on screen
                new_coins.append(coin)
        self.powerups = new_coins  # Keep variable name for now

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

        # Move enemies from right to left and handle shooting
        new_enemies = []
        for enemy in self.sidescroll_enemies:
            enemy["x"] -= 2  # Scroll speed
            if enemy["x"] > -50:  # Keep if still visible
                # Check collision with player
                if check_collision(enemy, self.player):
                    if not is_player_invincible(self.player):
                        self.player = lose_life(self.player)
                        self.player["invincible_frames"] = 120
                        self.combo = reset_combo(self.combo)

                        if not is_player_alive(self.player):
                            self.player_data["total_coins"] += self.player.get(
                                "coins", 0
                            )
                            self.player_data["stats"]["deaths"] = (
                                self.player_data["stats"].get("deaths", 0) + 1
                            )
                            save_player_data(self.player_data)
                            self.enter_game_over()
                            return
                    # Enemy is destroyed on collision regardless
                    continue  # Don't add to new_enemies

                new_enemies.append(enemy)

                # Enemies shoot back!
                enemy_type = enemy.get("type", "basic")
                shoot_chance = 0.02 if enemy_type == "shooter" else 0.005
                if random.random() < shoot_chance:
                    bullet = {
                        "x": enemy["x"],
                        "y": enemy["y"],
                        "enemy": True,
                        "vx": -5,  # Move left toward player
                        "vy": 0,
                    }
                    self.bullets.append(bullet)
        self.sidescroll_enemies = new_enemies

        # Check if this is a boss wave (wave 6)
        is_boss_mode = (
            hasattr(self, "sidescroll_boss") and self.sidescroll_boss is not None
        )

        if not is_boss_mode:
            # Regular enemy spawning
            if len(self.sidescroll_enemies) < 12:
                # Spawn more frequently
                if self.sidescroll_duration % 40 == 0:
                    # Wave pattern spawn
                    for i in range(3):
                        enemy = {
                            "x": SCREEN_WIDTH + 50 + i * 100,
                            "y": 150 + i * 150,
                            "type": random.choice(["basic", "shooter"]),
                            "health": 2,
                        }
                        self.sidescroll_enemies.append(enemy)
                elif self.sidescroll_duration % 80 == 20:
                    # Single tough enemy
                    enemy = {
                        "x": SCREEN_WIDTH + 50,
                        "y": random.randint(150, SCREEN_HEIGHT - 150),
                        "type": "shooter",
                        "health": 4,
                    }
                    self.sidescroll_enemies.append(enemy)

            # Spawn asteroids/obstacles
            if self.sidescroll_duration % 90 == 0:
                obstacle = create_sidescroll_obstacle(
                    x=SCREEN_WIDTH + 100,
                    y=random.randint(100, SCREEN_HEIGHT - 100),
                    obstacle_type="asteroid",
                )
                self.sidescroll_obstacles.append(obstacle)

        # Update and move obstacles
        new_obstacles = []
        for obstacle in self.sidescroll_obstacles:
            moved = move_sidescroll_obstacle(obstacle)

            # Check collision with player
            if check_collision(moved, self.player):
                if not is_player_invincible(self.player):
                    self.player = lose_life(self.player)
                    self.player["invincible_frames"] = 120
                    self.combo = reset_combo(self.combo)

                    if not is_player_alive(self.player):
                        self.player_data["total_coins"] += self.player.get("coins", 0)
                        self.player_data["stats"]["deaths"] = (
                            self.player_data["stats"].get("deaths", 0) + 1
                        )
                        save_player_data(self.player_data)
                        self.enter_game_over()
                        return
                # Obstacle is destroyed on collision
                continue

            # Keep if still on screen
            if moved["x"] > -50:
                new_obstacles.append(moved)
        self.sidescroll_obstacles = new_obstacles

        # Update boss if present
        if self.sidescroll_boss and is_sidescroll_boss_alive(self.sidescroll_boss):
            # Update boss position
            self.sidescroll_boss = update_sidescroll_boss_position(
                self.sidescroll_boss, 1
            )

            # Boss shooting pattern based on phase
            phase = get_sidescroll_boss_phase(self.sidescroll_boss)
            shoot_chance = 0.03 * phase  # More aggressive each phase

            if random.random() < shoot_chance:
                # Shoot at player position
                bullet = {
                    "x": self.sidescroll_boss["x"],
                    "y": self.sidescroll_boss["y"],
                    "enemy": True,
                    "vx": -6,  # Faster than regular bullets
                    "vy": (self.player["y"] - self.sidescroll_boss["y"])
                    * 0.05,  # Aim toward player
                }
                self.bullets.append(bullet)

        # Handle shooting
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1

        if self.space_pressed and self.shoot_cooldown == 0:
            bullet = {"x": self.player["x"] + 20, "y": self.player["y"], "enemy": False}
            self.bullets.append(bullet)
            self.shoot_cooldown = self.shoot_speed

        # Move bullets
        new_bullets = []
        for bullet in self.bullets:
            is_enemy = bullet.get("enemy", False)

            if is_enemy:
                # Enemy bullets move left
                bullet["x"] += bullet.get("vx", -5)
                bullet["y"] += bullet.get("vy", 0)

                # Check if hit player
                if check_collision(bullet, self.player):
                    if not is_player_invincible(self.player):
                        self.player = lose_life(self.player)
                        self.player["invincible_frames"] = 120
                        self.combo = reset_combo(self.combo)

                        if not is_player_alive(self.player):
                            self.player_data["total_coins"] += self.player.get(
                                "coins", 0
                            )
                            self.player_data["stats"]["deaths"] = (
                                self.player_data["stats"].get("deaths", 0) + 1
                            )
                            save_player_data(self.player_data)
                            self.enter_game_over()
                            return
                elif bullet["x"] > 0:  # Keep if still on screen
                    new_bullets.append(bullet)
            else:
                # Player bullets move right
                bullet["x"] += 10
                if bullet["x"] < SCREEN_WIDTH:
                    hit = False

                    # Check collision with boss first
                    if self.sidescroll_boss and is_sidescroll_boss_alive(
                        self.sidescroll_boss
                    ):
                        if check_collision(bullet, self.sidescroll_boss):
                            self.sidescroll_boss = damage_sidescroll_boss(
                                self.sidescroll_boss, 1
                            )
                            boss_hit_points = apply_combo_to_score(5, self.combo)
                            self.score = increase_score(self.score, boss_hit_points)
                            hit = True

                            # Check if boss defeated
                            if not is_sidescroll_boss_alive(self.sidescroll_boss):
                                self.combo = increment_combo_streak(
                                    self.combo, frames=180
                                )
                                boss_defeat_points = apply_combo_to_score(
                                    200, self.combo
                                )
                                self.score = increase_score(
                                    self.score, boss_defeat_points
                                )

                                # Award coins
                                self.player_data = award_boss_defeat_coins(
                                    self.player_data
                                )
                                self.player["coins"] = self.player.get("coins", 0) + 5

                                print(
                                    f"🎉 SIDESCROLL BOSS DEFEATED! Score: +{boss_defeat_points}"
                                )

                    # Check collisions with regular enemies
                    if not hit:
                        for enemy in self.sidescroll_enemies[:]:
                            if check_collision(bullet, enemy):
                                enemy["health"] -= 1
                                if enemy["health"] <= 0:
                                    enemy_x = enemy["x"]
                                    enemy_y = enemy["y"]
                                    self.sidescroll_enemies.remove(enemy)

                                    # Apply combo system!
                                    self.combo = increment_combo_streak(
                                        self.combo, frames=120
                                    )
                                    kill_points = apply_combo_to_score(10, self.combo)
                                    self.score = increase_score(self.score, kill_points)

                                    # Always drop coins in sidescroll
                                    if should_drop_coin():
                                        coin = create_coin(enemy_x, enemy_y)
                                        self.powerups.append(
                                            coin
                                        )  # Using same list for coins
                                hit = True
                                break

                    if not hit:
                        new_bullets.append(bullet)
        self.bullets = new_bullets

        # Increment duration
        self.sidescroll_duration += 1

        # End sidescroll after duration OR boss defeat
        boss_defeated = self.sidescroll_boss and not is_sidescroll_boss_alive(
            self.sidescroll_boss
        )
        time_expired = self.sidescroll_duration >= self.sidescroll_max_duration

        if time_expired or boss_defeated:
            # Return to normal gameplay or shop
            if boss_defeated:
                # Boss defeated - go to shop
                self.game_state = PLAYING
                self.bullets = []
                self.player["y"] = 50
                self.player_sprite.angle = 0
                self.enter_shop()
            else:
                # Time expired - continue to next wave
                self.game_state = PLAYING
                self.bullets = []
                self.player["y"] = 50
                self.player_sprite.angle = 0

    def on_update(self, delta_time):
        """Update game state"""
        # Handle JRPG state
        if self.game_state == JRPG and self.jrpg_battle:
            # Check if this is a boss battle
            is_boss_battle = "boss" in self.jrpg_battle

            # Check battle end conditions
            if is_boss_battle:
                # Boss battle - check if boss defeated
                boss = self.jrpg_battle.get("boss")
                if boss and not is_jrpg_boss_alive(boss):
                    # Boss defeated!
                    self.combo = increment_combo_streak(self.combo, frames=180)
                    boss_points = apply_combo_to_score(300, self.combo)
                    self.score = increase_score(self.score, boss_points)

                    # Award coins
                    self.player_data = award_boss_defeat_coins(self.player_data)
                    self.player["coins"] = self.player.get("coins", 0) + 10

                    print(
                        f"👑 JRPG BOSS DEFEATED! {boss['name']} - Score: +{boss_points}"
                    )

                    self.game_state = PLAYING
                    self.jrpg_battle = None

                    # Advance wave and check if loop complete
                    self.waves = increment_wave(self.waves)
                    content = get_next_wave_content(self.waves)

                    if content["type"] == "complete":
                        # Loop complete - go to victory/shop
                        self.enter_victory()
                    else:
                        # Use GenreHandlerRegistry for extensible dispatch
                        GenreHandlerRegistry.dispatch(self, content)
                    return
            elif is_jrpg_battle_won(self.jrpg_battle):
                # Regular battle won - increment wave and determine next content
                self.game_state = PLAYING
                self.jrpg_battle = None

                # Increment wave
                self.waves = increment_wave(self.waves)

                # Determine what content to spawn for next wave
                content = get_next_wave_content(self.waves)

                if content["type"] == "complete":
                    self.enter_victory()
                    return
                else:
                    # Use GenreHandlerRegistry for extensible dispatch
                    GenreHandlerRegistry.dispatch(self, content)
                    # Check if we entered a different mode (sidescroll/jrpg/match3)
                    if self.game_state != PLAYING:
                        return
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

        # Tick down combo timer
        self.combo = tick_combo_timer(self.combo)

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

                            # Reset combo when hit
                            self.combo = reset_combo(self.combo)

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
            else:
                # Use GenreHandlerRegistry for extensible dispatch
                GenreHandlerRegistry.dispatch(self, content)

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

                    # Apply combo multiplier to hit points
                    hit_points = apply_combo_to_score(1, self.combo)
                    self.score = increase_score(self.score, hit_points)

                    if alien["health"] <= 0:
                        alien_destroyed = True

                        # Increment combo streak on kill
                        self.combo = increment_combo_streak(self.combo, frames=120)

                        # Apply combo multiplier to destruction bonus
                        destroy_points = apply_combo_to_score(9, self.combo)
                        self.score = increase_score(self.score, destroy_points)

                        # Always drop coins when enemy destroyed
                        if should_drop_coin():
                            coin = create_coin(alien["x"], alien["y"])
                            self.powerups.append(coin)  # Using same list for coins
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

                    # Apply combo multiplier to missile destruction
                    missile_points = apply_combo_to_score(5, self.combo)
                    self.score = increase_score(self.score, missile_points)

        self.bullets = [b for b in self.bullets if id(b) not in bullets_to_remove]

        # Check bullet-boss collisions (only player bullets)
        if self.boss and is_boss_alive(self.boss):
            for bullet in self.bullets[:]:
                if not bullet.get("enemy", False) and check_collision(
                    bullet, self.boss
                ):
                    self.bullets.remove(bullet)
                    self.boss = damage_boss(self.boss, 1)

                    # Apply combo multiplier to boss hit
                    boss_hit_points = apply_combo_to_score(5, self.combo)
                    self.score = increase_score(self.score, boss_hit_points)

            if not is_boss_alive(self.boss):
                # Increment combo for boss kill
                self.combo = increment_combo_streak(self.combo, frames=180)

                # Apply combo multiplier to boss defeat bonus
                boss_defeat_points = apply_combo_to_score(100, self.combo)
                self.score = increase_score(self.score, boss_defeat_points)

                # Award bonus coins for boss defeat
                self.player_data = award_boss_defeat_coins(self.player_data)
                self.player["coins"] = self.player.get("coins", 0) + 5  # Session coins

                self.boss = None

                # After boss defeat, wave will increment on next frame
                # Shop only appears after loop complete (wave 9) or death
                save_player_data(self.player_data)

        # Move coins (renamed from powerups, now only coins)
        new_coins = []
        for coin in self.powerups:
            moved_coin = move_coin(coin)
            if moved_coin["y"] > 0:
                # Check player collision
                if check_collision(self.player, moved_coin):
                    # Collect coin
                    self.player = collect_coin(self.player)

                    # Apply Boltz's 2x coin bonus
                    boltz_relationship = self.player_data[
                        "shopkeeper_relationships"
                    ].get("boltz", {"hearts": 0, "romanced": False})
                    if boltz_relationship.get("romanced", False):
                        self.player = collect_coin(self.player)  # Collect again for 2x!
                else:
                    new_coins.append(moved_coin)
        self.powerups = (
            new_coins  # Keep variable name for now to avoid breaking other code
        )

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
        self.start_screen_frame += 1
        import math

        # Title with shadow effect
        arcade.draw_text(
            "ROGUE-VIBE",
            SCREEN_WIDTH // 2 + 2,
            SCREEN_HEIGHT - 80 - 2,
            (0, 0, 0),  # Shadow
            54,
            anchor_x="center",
            bold=True,
        )
        arcade.draw_text(
            "ROGUE-VIBE",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 80,
            arcade.color.CYAN,
            54,
            anchor_x="center",
            bold=True,
        )

        # Subtitle
        arcade.draw_text(
            "🎮 Genre-Switching Roguelite 🎮",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 130,
            arcade.color.MAGENTA,
            18,
            anchor_x="center",
        )

        # Divider line
        arcade.draw_line(
            150,
            SCREEN_HEIGHT - 155,
            650,
            SCREEN_HEIGHT - 155,
            arcade.color.DARK_GRAY,
            2,
        )

        # Description
        y = SCREEN_HEIGHT - 190
        arcade.draw_text(
            "Built 100% with AI pair programming using strict TDD.",
            SCREEN_WIDTH // 2,
            y,
            arcade.color.LIGHT_GRAY,
            12,
            anchor_x="center",
        )

        y -= 25
        arcade.draw_text(
            "Proof-of-concept for AI-augmented software craftsmanship.",
            SCREEN_WIDTH // 2,
            y,
            arcade.color.LIGHT_GRAY,
            12,
            anchor_x="center",
        )

        y -= 40
        arcade.draw_text(
            "Loop through unexpected genres. Romance shopkeepers.",
            SCREEN_WIDTH // 2,
            y,
            arcade.color.YELLOW,
            14,
            anchor_x="center",
            bold=True,
        )

        y -= 30
        arcade.draw_text(
            "Infinite loops. Infinite possibilities.",
            SCREEN_WIDTH // 2,
            y,
            arcade.color.MAGENTA,
            14,
            anchor_x="center",
            bold=True,
        )

        # Controls section
        y -= 35
        arcade.draw_text(
            "CONTROLS",
            SCREEN_WIDTH // 2,
            y,
            arcade.color.ORANGE,
            14,
            anchor_x="center",
            bold=True,
        )

        y -= 28
        controls = [
            "Arrow Keys: Move  •  Space: Shoot",
            "Shop: Buy upgrades & romance shopkeepers 💕",
        ]
        for control in controls:
            arcade.draw_text(
                control,
                SCREEN_WIDTH // 2,
                y,
                arcade.color.LIGHT_GRAY,
                12,
                anchor_x="center",
            )
            y -= 24

        # Player stats box
        total_coins = self.player_data["total_coins"]
        extra_lives = self.player_data["permanent_upgrades"].get("extra_lives", 0)
        highest_wave = self.player_data["stats"].get("highest_wave", 0)

        stats_y = 110
        # Background box (left, bottom, width, height)
        arcade.draw_lbwh_rectangle_outline(
            (SCREEN_WIDTH - 520) // 2, stats_y - 27, 520, 55, arcade.color.CYAN, 2
        )

        arcade.draw_text(
            f"💰 {total_coins} Coins  |  ❤️ {3 + extra_lives} Lives  |  🏆 Best Wave: {highest_wave}",
            SCREEN_WIDTH // 2,
            stats_y,
            arcade.color.GOLD,
            13,
            anchor_x="center",
            bold=True,
        )

        # Start prompt with pulsing effect
        pulse = int(127 + 128 * abs(math.sin(self.start_screen_frame / 30)))
        arcade.draw_text(
            "▶ PRESS ENTER TO START ◀",
            SCREEN_WIDTH // 2,
            45,
            (pulse, 255, pulse),
            20,
            anchor_x="center",
            bold=True,
        )

        # Version/credit
        arcade.draw_text(
            "Built with Claude + OpenCode | codecentric",
            SCREEN_WIDTH // 2,
            12,
            (100, 100, 100),
            9,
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
            "🛍️ Press ENTER to visit the Shop 🛍️",
            SCREEN_WIDTH // 2,
            100,
            arcade.color.GOLD,
            18,
            anchor_x="center",
            bold=True,
        )

        arcade.draw_text(
            "Press R to Continue to Next Loop",
            SCREEN_WIDTH // 2,
            70,
            arcade.color.LIGHT_BLUE,
            16,
            anchor_x="center",
        )

        arcade.draw_text(
            "Press ESC to Quit",
            SCREEN_WIDTH // 2,
            40,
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

        # Draw player (rotated 90 degrees to face right in sidescroll!)
        self.player_sprite.center_x = self.player["x"]
        self.player_sprite.center_y = self.player["y"]
        self.player_sprite.angle = (
            90  # Rotate 90 degrees to face right (was -90, ship was upside down)
        )
        self.player_sprite_list.draw()

        # Draw boss (if present)
        if self.sidescroll_boss and is_sidescroll_boss_alive(self.sidescroll_boss):
            self.boss_sprite_list.clear()
            boss_sprite = create_boss_sprite()
            boss_sprite.center_x = self.sidescroll_boss["x"]
            boss_sprite.center_y = self.sidescroll_boss["y"]
            boss_sprite.scale = 1.5  # Bigger than regular boss
            self.boss_sprite_list.append(boss_sprite)
            self.boss_sprite_list.draw()
        else:
            # Draw enemies (only in non-boss mode)
            self.alien_sprite_list.clear()
            for enemy in self.sidescroll_enemies:
                alien_sprite = create_alien_sprite(enemy.get("type", "basic"))
                alien_sprite.center_x = enemy["x"]
                alien_sprite.center_y = enemy["y"]
                self.alien_sprite_list.append(alien_sprite)
            self.alien_sprite_list.draw()

        # Draw obstacles (asteroids)
        for obstacle in self.sidescroll_obstacles:
            # Draw as a gray circle
            arcade.draw_circle_filled(
                obstacle["x"], obstacle["y"], 20, arcade.color.GRAY
            )

        # Draw bullets
        self.bullet_sprite_list.clear()
        for bullet in self.bullets:
            bullet_sprite = create_bullet_sprite(is_enemy=bullet.get("enemy", False))
            bullet_sprite.center_x = bullet["x"]
            bullet_sprite.center_y = bullet["y"]
            self.bullet_sprite_list.append(bullet_sprite)
        self.bullet_sprite_list.draw()

        # Draw UI - Sidescroll is a FULL GAME MODE, not a bonus!
        arcade.draw_text(
            "⚡ SECTOR 2: ASTEROID FIELD ⚡",
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 30,
            arcade.color.CYAN,
            24,
            anchor_x="center",
            bold=True,
        )

        # Draw score and time with combo
        lives = self.player.get("lives", 3)
        lives_str = "❤️" * lives
        time_left = (self.sidescroll_max_duration - self.sidescroll_duration) // 60
        arcade.draw_text(
            f"Score: {self.score} | Time: {time_left}s | {lives_str}",
            10,
            SCREEN_HEIGHT - 60,
            arcade.color.YELLOW,
            18,
        )

        # Show combo in sidescroll too!
        combo_text = get_combo_hud_text(self.combo)
        combo_color = get_combo_timer_color(self.combo)
        arcade.draw_text(
            combo_text,
            SCREEN_WIDTH - 10,
            SCREEN_HEIGHT - 60,
            combo_color,
            18,
            anchor_x="right",
            bold=True,
        )

        # Boss health bar if boss is present
        if self.sidescroll_boss and is_sidescroll_boss_alive(self.sidescroll_boss):
            boss_health = self.sidescroll_boss["health"]
            boss_max = self.sidescroll_boss["max_health"]
            phase = get_sidescroll_boss_phase(self.sidescroll_boss)

            # Draw health bar
            bar_width = 400
            bar_height = 20
            bar_x = SCREEN_WIDTH // 2 - bar_width // 2
            bar_y = SCREEN_HEIGHT - 80

            # Background
            arcade.draw_lbwh_rectangle_filled(
                bar_x, bar_y, bar_width, bar_height, (50, 50, 50)
            )

            # Health (color based on phase)
            health_percent = boss_health / boss_max
            filled_width = bar_width * health_percent
            phase_colors = {
                1: arcade.color.GREEN,
                2: arcade.color.YELLOW,
                3: arcade.color.RED,
            }
            arcade.draw_lbwh_rectangle_filled(
                bar_x,
                bar_y,
                filled_width,
                bar_height,
                phase_colors.get(phase, arcade.color.RED),
            )

            # Border
            arcade.draw_lbwh_rectangle_outline(
                bar_x, bar_y, bar_width, bar_height, arcade.color.WHITE, 2
            )

            # Boss text
            arcade.draw_text(
                f"⚔️ ASTEROID GUARDIAN - PHASE {phase} ⚔️",
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT - 110,
                arcade.color.PURPLE,
                20,
                anchor_x="center",
                bold=True,
            )

            arcade.draw_text(
                f"{boss_health}/{boss_max} HP",
                SCREEN_WIDTH // 2,
                bar_y + 2,
                arcade.color.WHITE,
                14,
                anchor_x="center",
            )

    def draw_jrpg(self):
        """Render JRPG combat mode"""
        if not self.jrpg_battle:
            return

        # Draw darker background
        arcade.draw_lbwh_rectangle_filled(
            0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, (20, 10, 40)
        )

        # Draw battle arena floor with perspective
        arcade.draw_lbwh_rectangle_filled(0, 0, SCREEN_WIDTH, 200, (50, 40, 70))
        arcade.draw_line(0, 200, SCREEN_WIDTH, 200, arcade.color.PURPLE, 3)

        # Check if boss battle
        is_boss_battle = "boss" in self.jrpg_battle

        # Draw title
        title = "⚔️ BOSS BATTLE ⚔️" if is_boss_battle else "⚔️ JRPG BATTLE ⚔️"
        arcade.draw_text(
            title,
            SCREEN_WIDTH // 2,
            SCREEN_HEIGHT - 40,
            arcade.color.PURPLE if is_boss_battle else arcade.color.GOLD,
            32,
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

        # Draw boss or enemies
        if is_boss_battle:
            # Draw boss
            boss = self.jrpg_battle["boss"]
            boss_hp = boss["hp"]
            boss_max_hp = boss["max_hp"]
            boss_hp_percent = boss_hp / boss_max_hp
            phase = boss.get("phase", 1)

            # Boss sprite (large circle with phase-based color)
            phase_colors = {
                1: (100, 255, 100),  # Green
                2: (255, 255, 100),  # Yellow
                3: (255, 100, 100),  # Red
            }
            boss_color = phase_colors.get(phase, arcade.color.PURPLE)

            # Boss body (pulsing)
            pulse = 1.0 + (self.jrpg_animation_timer % 60) / 120.0
            boss_size = 60 * pulse
            arcade.draw_circle_filled(SCREEN_WIDTH // 2, 400, boss_size, boss_color)
            arcade.draw_circle_outline(
                SCREEN_WIDTH // 2, 400, boss_size, arcade.color.WHITE, 4
            )

            # Boss eyes
            arcade.draw_circle_filled(SCREEN_WIDTH // 2 - 20, 410, 8, arcade.color.RED)
            arcade.draw_circle_filled(SCREEN_WIDTH // 2 + 20, 410, 8, arcade.color.RED)

            # Boss name with shadow
            arcade.draw_text(
                boss["name"],
                SCREEN_WIDTH // 2 + 2,
                472,
                arcade.color.BLACK,
                24,
                anchor_x="center",
                bold=True,
            )
            arcade.draw_text(
                boss["name"],
                SCREEN_WIDTH // 2,
                475,
                arcade.color.PURPLE,
                24,
                anchor_x="center",
                bold=True,
            )

            # Phase indicator
            phase_colors = {
                1: arcade.color.GREEN,
                2: arcade.color.YELLOW,
                3: arcade.color.RED,
            }
            arcade.draw_text(
                f"PHASE {phase}",
                SCREEN_WIDTH // 2,
                370,
                phase_colors.get(phase, arcade.color.WHITE),
                18,
                anchor_x="center",
                bold=True,
            )

            # Boss HP bar (large)
            bar_width = 400
            bar_height = 30
            bar_x = SCREEN_WIDTH // 2 - bar_width // 2
            bar_y = 320

            # Background
            arcade.draw_lbwh_rectangle_filled(
                bar_x, bar_y, bar_width, bar_height, (50, 50, 50)
            )

            # Health
            filled_width = bar_width * boss_hp_percent
            arcade.draw_lbwh_rectangle_filled(
                bar_x,
                bar_y,
                filled_width,
                bar_height,
                phase_colors.get(phase, arcade.color.RED),
            )

            # Border
            arcade.draw_lbwh_rectangle_outline(
                bar_x, bar_y, bar_width, bar_height, arcade.color.WHITE, 3
            )

            # HP text
            arcade.draw_text(
                f"{boss_hp}/{boss_max_hp} HP",
                SCREEN_WIDTH // 2,
                bar_y + 7,
                arcade.color.WHITE,
                16,
                anchor_x="center",
                bold=True,
            )

        # Draw regular enemies (if not boss battle)
        if not is_boss_battle:
            enemies = self.jrpg_battle["enemies"]
            enemy_colors = {
                "basic": arcade.color.CYAN,
                "tank": arcade.color.GREEN,
                "shooter": arcade.color.RED,
            }

            for i, enemy in enumerate(enemies):
                x_pos = 500 + (i * 120)
                y_pos = 350

                # Enemy sprite (different shapes by type)
                enemy_type = enemy.get("type", "basic")
                color = enemy_colors.get(enemy_type, arcade.color.WHITE)

                # Selection glow
                if i == self.jrpg_target_index and self.jrpg_in_target_select:
                    arcade.draw_circle_filled(x_pos, y_pos, 45, (255, 255, 0, 100))

                # Enemy body
                if enemy_type == "tank":
                    # Tank = square (draw_lbwh uses left-bottom-width-height)
                    arcade.draw_lbwh_rectangle_filled(
                        x_pos - 30, y_pos - 30, 60, 60, color
                    )
                    arcade.draw_lbwh_rectangle_outline(
                        x_pos - 30, y_pos - 30, 60, 60, arcade.color.WHITE, 3
                    )
                elif enemy_type == "shooter":
                    # Shooter = triangle
                    arcade.draw_triangle_filled(
                        x_pos,
                        y_pos + 30,
                        x_pos - 30,
                        y_pos - 20,
                        x_pos + 30,
                        y_pos - 20,
                        color,
                    )
                else:
                    # Basic = circle
                    arcade.draw_circle_filled(x_pos, y_pos, 30, color)
                    arcade.draw_circle_outline(x_pos, y_pos, 30, arcade.color.WHITE, 3)

                # Enemy eyes
                arcade.draw_circle_filled(x_pos - 10, y_pos + 5, 4, arcade.color.BLACK)
                arcade.draw_circle_filled(x_pos + 10, y_pos + 5, 4, arcade.color.BLACK)

                # Enemy name
                enemy_name = enemy["type"].capitalize()
                arcade.draw_text(
                    enemy_name,
                    x_pos,
                    y_pos - 50,
                    arcade.color.YELLOW
                    if i == self.jrpg_target_index
                    else arcade.color.WHITE,
                    14,
                    anchor_x="center",
                    bold=i == self.jrpg_target_index,
                )

                # Enemy HP bar (graphical)
                hp_percent = enemy["hp"] / enemy["max_hp"]
                bar_width = 60
                bar_height = 8
                bar_x = x_pos - bar_width // 2
                bar_y = y_pos - 70

                # Background
                arcade.draw_lbwh_rectangle_filled(
                    bar_x, bar_y, bar_width, bar_height, (50, 50, 50)
                )
                # Health
                filled = int(bar_width * hp_percent)
                hp_color = arcade.color.RED if hp_percent < 0.5 else arcade.color.GREEN
                arcade.draw_lbwh_rectangle_filled(
                    bar_x, bar_y, filled, bar_height, hp_color
                )
                # Border
                arcade.draw_lbwh_rectangle_outline(
                    bar_x, bar_y, bar_width, bar_height, arcade.color.WHITE, 2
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

        if self.game_state == MATCH3:
            # Use Match3Mode to draw
            from modes.match3_mode import Match3Mode

            mode = Match3Mode()
            mode.draw(self)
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

        # Draw combo display
        combo_text = get_combo_display_text(self.combo)
        if combo_text:
            # Pulsing effect based on combo timer
            alpha = min(255, self.combo["timer"] * 2)
            color = (255, 215, 0, alpha)  # Gold color with alpha

            # Position above center screen
            arcade.draw_text(
                combo_text,
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2 + 100,
                color,
                32,
                anchor_x="center",
                bold=True,
            )

            # Show multiplier
            multiplier_text = f"{self.combo['multiplier']:.2f}x Score"
            arcade.draw_text(
                multiplier_text,
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2 + 60,
                arcade.color.YELLOW,
                20,
                anchor_x="center",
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

        # Draw combo HUD (always visible in top-right)
        combo_text = get_combo_hud_text(self.combo)
        combo_color = get_combo_timer_color(self.combo)

        # Combo text
        arcade.draw_text(
            combo_text,
            SCREEN_WIDTH - 10,
            SCREEN_HEIGHT - 60,
            combo_color,
            18,
            anchor_x="right",
            bold=True,
        )

        # Timer progress bar
        timer_percentage = get_combo_timer_percentage(self.combo)
        if timer_percentage > 0:
            bar_width = 120
            bar_height = 8
            bar_x = SCREEN_WIDTH - 10 - bar_width
            bar_y = SCREEN_HEIGHT - 85

            # Background (dark gray)
            arcade.draw_lbwh_rectangle_filled(
                bar_x,
                bar_y,
                bar_width,
                bar_height,
                (50, 50, 50),
            )

            # Foreground (colored based on time remaining)
            filled_width = bar_width * timer_percentage
            arcade.draw_lbwh_rectangle_filled(
                bar_x,
                bar_y,
                filled_width,
                bar_height,
                combo_color,
            )

            # Border
            arcade.draw_lbwh_rectangle_outline(
                bar_x,
                bar_y,
                bar_width,
                bar_height,
                arcade.color.WHITE,
                2,
            )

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

        # Universal ESC key - quit game from any gameplay mode
        # Note: Mode-specific ESC handling (like Match-3 selection cancel) happens later
        # Only quit if no mode-specific handler consumes the ESC key

        # CHEAT CODES (work in any state except start/game over/victory)
        if self.game_state not in [START, GAME_OVER, VICTORY]:
            # [S] - Jump to Sidescroll mode
            if symbol == arcade.key.S:
                print("🎮 CHEAT: Jumping to Sidescroll mode!")
                self.waves = 3  # Set wave to 4 (sidescroll wave)
                self.enter_sidescroll()
                return
            # [J] - Jump to JRPG mode
            elif symbol == arcade.key.J:
                print("🎮 CHEAT: Jumping to JRPG mode!")
                self.waves = 6  # Set wave to 7 (JRPG wave)
                self.enter_jrpg()
                return
            # [M] - Jump to Match-3 mode (wave 10)
            elif symbol == arcade.key.M:
                print("🎮 CHEAT: Jumping to Match-3 mode!")
                self.waves = 9  # Set wave to 10 (Match-3 wave)
                # Trigger wave progression to enter match3
                self.aliens = []
                self.boss = None
                return
            # [1] - Jump to Sidescroll Boss (wave 6)
            elif symbol == arcade.key.KEY_1:
                print("🎮 CHEAT: Jumping to Sidescroll BOSS!")
                self.waves = 6
                self.enter_sidescroll()
                return
            # [2] - Jump to JRPG Boss (wave 9)
            elif symbol == arcade.key.KEY_2:
                print("🎮 CHEAT: Jumping to JRPG BOSS!")
                self.waves = 9
                self.enter_jrpg()
                return
            # [B] - Spawn boss immediately
            elif symbol == arcade.key.B:
                print("🎮 CHEAT: Spawning boss!")
                self.aliens = []
                if not self.boss:
                    self.boss = create_boss()
                    self.boss = assign_boss_traits(self.boss)
                return
            # [G] - God mode (99 lives)
            elif symbol == arcade.key.G:
                print("🎮 CHEAT: God mode activated! (99 lives)")
                self.player["lives"] = 99
                return
            # [C] - Add 100 coins
            elif symbol == arcade.key.C:
                print("🎮 CHEAT: +100 coins!")
                self.player["coins"] = self.player.get("coins", 0) + 100
                return
            # [N] - Next wave (skip current wave/mode)
            elif symbol == arcade.key.N:
                print("🎮 CHEAT: Skipping to next wave!")
                # Clear current mode content to trigger progression
                self.aliens = []
                self.boss = None
                self.sidescroll_enemies = []
                self.sidescroll_boss = None
                if self.game_state == SIDESCROLL:
                    self.sidescroll_duration = 601  # Trigger end
                elif self.game_state == JRPG and self.jrpg_battle:
                    # Force battle won
                    self.jrpg_battle["enemies"] = []
                    if "boss" in self.jrpg_battle:
                        self.jrpg_battle["boss"]["hp"] = 0
                elif self.game_state == MATCH3:
                    # Force match-3 completion
                    self.game_state = PLAYING
                    self.waves = increment_wave(self.waves)
                print(f"   → Advancing to wave {self.waves + 1}")
                return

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
            elif symbol == arcade.key.R:
                # Continue to next loop - restart at wave 1 with same progress
                self.waves = 0  # Reset to wave 0, will become 1 on first spawn
                self.game_state = PLAYING
                # Spawn first wave of new loop
                self.aliens = create_alien_grid(wave=1)
                self.bullets = []
                self.powerups = []
                self.boss = None
            elif symbol == arcade.key.ESCAPE:
                self.close()
            return

        # JRPG controls
        if self.game_state == JRPG and self.jrpg_battle:
            is_boss_battle = "boss" in self.jrpg_battle

            if self.jrpg_in_target_select:
                # In target selection mode
                if not is_boss_battle:
                    if symbol == arcade.key.UP:
                        self.jrpg_target_index = max(0, self.jrpg_target_index - 1)
                    elif symbol == arcade.key.DOWN:
                        max_index = len(self.jrpg_battle["enemies"]) - 1
                        self.jrpg_target_index = min(
                            max_index, self.jrpg_target_index + 1
                        )

                if symbol == arcade.key.ENTER:
                    # Execute attack
                    if is_boss_battle:
                        # Attack boss
                        import random

                        damage = random.randint(10, 20)
                        boss = self.jrpg_battle["boss"]
                        self.jrpg_battle["boss"] = jrpg_boss_take_damage(boss, damage)
                        self.jrpg_battle_message = (
                            f"You dealt {damage} damage to {boss['name']}!"
                        )
                    else:
                        # Attack regular enemy
                        self.jrpg_battle = jrpg_player_attack(
                            self.jrpg_battle, self.jrpg_target_index
                        )
                        self.jrpg_battle_message = (
                            f"You attacked enemy {self.jrpg_target_index + 1}!"
                        )

                    self.jrpg_in_target_select = False

                    # Enemy/Boss turn if battle not over
                    boss_alive = is_boss_battle and is_jrpg_boss_alive(
                        self.jrpg_battle["boss"]
                    )
                    enemies_alive = not is_boss_battle and not is_jrpg_battle_won(
                        self.jrpg_battle
                    )

                    if (boss_alive or enemies_alive) and not is_jrpg_battle_lost(
                        self.jrpg_battle
                    ):
                        if is_boss_battle:
                            # Boss attacks with special move
                            attack_result = jrpg_boss_special_attack(
                                self.jrpg_battle, self.jrpg_battle["boss"]
                            )
                            damage = attack_result["damage"]
                            attack_name = attack_result["attack_name"]
                            self.jrpg_battle["player_hp"] -= damage
                            self.jrpg_battle_message = f"{self.jrpg_battle['boss']['name']} used {attack_name}! {damage} damage!"
                        else:
                            self.jrpg_battle = jrpg_enemy_turn(self.jrpg_battle)
                            self.jrpg_battle_message = "Enemy attacked!"
                elif symbol == arcade.key.ESCAPE:
                    # Cancel target selection
                    self.jrpg_in_target_select = False
                    self.jrpg_battle_message = ""
            else:
                # In menu selection mode
                if symbol == arcade.key.ESCAPE:
                    # ESC from menu - quit game
                    print("👋 Quitting game...")
                    self.close()
                    return
                elif symbol == arcade.key.UP:
                    self.jrpg_menu_index = max(0, self.jrpg_menu_index - 1)
                elif symbol == arcade.key.DOWN:
                    self.jrpg_menu_index = min(2, self.jrpg_menu_index + 1)
                elif symbol == arcade.key.ENTER:
                    if self.jrpg_menu_index == 0:  # Attack
                        self.jrpg_in_target_select = True
                        self.jrpg_target_index = 0
                        if is_boss_battle:
                            self.jrpg_battle_message = "Attack the boss!"
                        else:
                            self.jrpg_battle_message = "Select target..."
                    elif self.jrpg_menu_index == 1:  # Defend
                        self.jrpg_battle = jrpg_player_defend(self.jrpg_battle)
                        self.jrpg_battle_message = "You defend!"

                        # Enemy/Boss turn
                        boss_alive = is_boss_battle and is_jrpg_boss_alive(
                            self.jrpg_battle["boss"]
                        )
                        enemies_alive = not is_boss_battle and not is_jrpg_battle_won(
                            self.jrpg_battle
                        )

                        if (boss_alive or enemies_alive) and not is_jrpg_battle_lost(
                            self.jrpg_battle
                        ):
                            if is_boss_battle:
                                # Boss attacks
                                attack_result = jrpg_boss_special_attack(
                                    self.jrpg_battle, self.jrpg_battle["boss"]
                                )
                                damage = attack_result["damage"]
                                attack_name = attack_result["attack_name"]
                                self.jrpg_battle["player_hp"] -= damage
                                self.jrpg_battle_message = f"{self.jrpg_battle['boss']['name']} used {attack_name}! {damage} damage! (Reduced)"
                            else:
                                self.jrpg_battle = jrpg_enemy_turn(self.jrpg_battle)
                                self.jrpg_battle_message = (
                                    "Enemy attacked! (Damage reduced)"
                                )
                    elif self.jrpg_menu_index == 2:  # Skills
                        self.jrpg_battle_message = "Skills not implemented yet!"
            return

        # Match-3 controls
        if self.game_state == MATCH3:
            from modes.match3_mode import Match3Mode

            mode = Match3Mode()
            mode.on_key_press(self, symbol, modifiers)
            return  # Match-3 handles all its own keys including ESC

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
                # Continue to next loop - restart at wave 1
                save_player_data(self.player_data)
                self.waves = 0  # Reset to wave 0, will become 1 on first spawn
                self.game_state = PLAYING
                # Spawn first wave of new loop
                self.aliens = create_alien_grid(wave=1)
                self.bullets = []
                self.powerups = []
                self.boss = None
                self.combo = create_combo_state()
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
