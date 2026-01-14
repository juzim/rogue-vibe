"""Autoplay Bot - AI that plays the game for debugging purposes"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import arcade
import random
import time
from game import (
    SpaceInvadersGame,
    PLAYING,
    SHOP,
    GAME_OVER,
    VICTORY,
    SIDESCROLL,
    JRPG,
    START,
    DATING,
)


class AutoPlayBot(SpaceInvadersGame):
    """AI-controlled version of the game for debugging"""

    def __init__(self, debug_mode=True, max_duration=300, cheat_mode=False):
        """
        Initialize the autoplay bot

        Args:
            debug_mode: Show debug overlay
            max_duration: Max seconds to run (0 = unlimited)
            cheat_mode: Instantly clear waves (for fast testing)
        """
        super().__init__()
        self.debug_mode = debug_mode
        self.max_duration = max_duration
        self.cheat_mode = cheat_mode
        self.start_time = time.time()

        # Bot state
        self.bot_action_counter = 0
        self.bot_state_timer = 0  # Timer for current state
        self.bot_target_x = 400
        self.bot_dodge_mode = False
        self.bot_dodge_timer = 0
        self.bot_previous_state = None
        self.bot_previous_wave = 0

        # Statistics
        self.stats = {
            "frames": 0,
            "shots_fired": 0,
            "enemies_killed": 0,
            "deaths": 0,
            "waves_completed": 0,
            "time_survived": 0,
            "state_changes": [],
            "bugs_found": [],
        }

        # Auto-start game
        self.start_new_run()

        print("\n" + "=" * 70)
        print("🤖 AUTOPLAY BOT STARTED")
        print("=" * 70)
        print(f"Debug Mode: {debug_mode}")
        print(f"Max Duration: {max_duration}s (0 = unlimited)")
        print("\nControls:")
        print("  [ESC] - Stop bot and quit")
        print("  [P] - Pause/unpause")
        print("  [G] - Toggle god mode")
        print("  [W] - Skip to next wave")
        print("=" * 70 + "\n")

    def on_update(self, delta_time):
        """Update with bot AI logic"""
        self.stats["frames"] += 1
        self.stats["time_survived"] = time.time() - self.start_time
        self.bot_action_counter += 1

        # Check max duration
        if self.max_duration > 0 and self.stats["time_survived"] > self.max_duration:
            print(f"\n⏰ Max duration reached ({self.max_duration}s)")
            self.print_stats()
            self.close()
            return

        # Track state changes and reset state timer
        current_state = self.game_state
        if current_state != self.bot_previous_state:
            self.stats["state_changes"].append(current_state)
            print(f"🎮 State: {current_state} (Wave {self.waves})")
            self.bot_state_timer = 0
            self.bot_previous_state = current_state
        else:
            self.bot_state_timer += 1

        # Track wave completion
        if self.waves > self.bot_previous_wave:
            self.stats["waves_completed"] = self.waves
            self.bot_previous_wave = self.waves
            print(f"🎯 Wave {self.waves} started!")

        # Handle different game states with bot AI
        if self.game_state == START:
            # Auto-start
            self.start_new_run()

        elif self.game_state == PLAYING:
            self.bot_play_invaders()

        elif self.game_state == SIDESCROLL:
            self.bot_play_sidescroll()

        elif self.game_state == JRPG:
            self.bot_play_jrpg()

        elif self.game_state == SHOP:
            self.bot_shop()

        elif self.game_state == DATING:
            self.bot_dating()

        elif self.game_state == GAME_OVER:
            self.stats["deaths"] += 1
            print(f"💀 Bot died! Deaths: {self.stats['deaths']}")
            # Go to shop
            self.enter_shop()

        elif self.game_state == VICTORY:
            # Go to shop to spend coins, then continue looping
            if self.bot_state_timer < 60:
                # Wait 1 second at victory screen
                pass
            elif self.bot_state_timer == 60:
                print("🎉 VICTORY! Loop complete! Going to shop...")
                from space_invaders import save_player_data

                save_player_data(self.player_data)
                self.enter_shop()
            return

        # Call parent update
        super().on_update(delta_time)

    def bot_play_invaders(self):
        """AI for regular invader mode"""
        # Cheat mode: instantly clear wave
        if self.cheat_mode:
            self.aliens = []
            self.boss = None
            return

        # Detect nearby enemy bullets for dodging
        enemy_bullets = [b for b in self.bullets if b.get("enemy", False)]
        player_x = self.player["x"]
        player_y = self.player["y"]

        # Check for bullets near player
        danger_bullets = [
            b
            for b in enemy_bullets
            if abs(b["x"] - player_x) < 50
            and b["y"] < player_y + 100
            and b["y"] > player_y - 50
        ]

        if danger_bullets:
            # Dodge mode!
            self.bot_dodge_mode = True
            self.bot_dodge_timer = 30

            # Pick dodge direction (away from bullet)
            closest_bullet = min(danger_bullets, key=lambda b: abs(b["x"] - player_x))
            if closest_bullet["x"] < player_x:
                self.bot_target_x = min(750, player_x + 100)
            else:
                self.bot_target_x = max(50, player_x - 100)

        # Update dodge timer
        if self.bot_dodge_timer > 0:
            self.bot_dodge_timer -= 1
            if self.bot_dodge_timer == 0:
                self.bot_dodge_mode = False

        # Movement logic
        if not self.bot_dodge_mode:
            # Follow nearest alien/boss
            if self.aliens:
                nearest_alien = min(self.aliens, key=lambda a: abs(a["x"] - player_x))
                self.bot_target_x = nearest_alien["x"]
            elif self.boss:
                self.bot_target_x = self.boss["x"]
            else:
                # No enemies, center position
                self.bot_target_x = 400

        # Move toward target
        if player_x < self.bot_target_x - 10:
            self.right_pressed = True
            self.left_pressed = False
        elif player_x > self.bot_target_x + 10:
            self.left_pressed = True
            self.right_pressed = False
        else:
            self.left_pressed = False
            self.right_pressed = False

        # Shoot constantly
        self.space_pressed = True
        if self.shoot_cooldown == 0:
            self.stats["shots_fired"] += 1

    def bot_play_sidescroll(self):
        """AI for sidescroll mode"""
        # Cheat mode: instantly complete sidescroll
        if self.cheat_mode:
            self.sidescroll_enemies = []
            self.sidescroll_boss = None
            self.sidescroll_duration = 601  # Trigger end
            return

        player_x = self.player["x"]
        player_y = self.player["y"]

        # Detect enemy bullets and enemies
        enemy_bullets = [b for b in self.bullets if b.get("enemy", False)]

        # Dodge bullets vertically
        danger_bullets = [
            b
            for b in enemy_bullets
            if b["x"] > player_x - 50 and abs(b["y"] - player_y) < 80
        ]

        if danger_bullets:
            # Dodge up or down
            closest = min(danger_bullets, key=lambda b: abs(b["y"] - player_y))
            if closest["y"] < player_y:
                self.up_pressed = True
                self.down_pressed = False
            else:
                self.down_pressed = True
                self.up_pressed = False

            # Also move left to avoid
            self.left_pressed = True
            self.right_pressed = False
        else:
            # No immediate danger - position for shooting
            target_y = 300  # Middle of screen

            if self.sidescroll_enemies:
                # Align with nearest enemy
                nearest = min(
                    self.sidescroll_enemies, key=lambda e: abs(e["y"] - player_y)
                )
                target_y = nearest["y"]

            if player_y < target_y - 20:
                self.up_pressed = True
                self.down_pressed = False
            elif player_y > target_y + 20:
                self.down_pressed = True
                self.up_pressed = False
            else:
                self.up_pressed = False
                self.down_pressed = False

            # Stay in left third of screen for better reaction time
            if player_x > 300:
                self.left_pressed = True
                self.right_pressed = False
            elif player_x < 200:
                self.right_pressed = True
                self.left_pressed = False
            else:
                self.left_pressed = False
                self.right_pressed = False

        # Shoot constantly
        self.space_pressed = True

    def bot_play_jrpg(self):
        """AI for JRPG combat mode"""
        # Cheat mode: instantly win JRPG battle
        if self.cheat_mode and self.jrpg_battle:
            self.jrpg_battle["enemies"] = []
            if "boss" in self.jrpg_battle:
                self.jrpg_battle["boss"]["hp"] = 0
            return

        # Auto-attack strongest enemy
        if not self.jrpg_in_target_select:
            # Press enter on Attack option
            self.jrpg_menu_index = 0
            # Simulate ENTER press by directly calling attack
            if self.jrpg_battle and self.bot_state_timer % 60 == 0:  # Every second
                from space_invaders import jrpg_player_attack, jrpg_enemy_turn

                # Find enemy with most HP
                enemies = self.jrpg_battle["enemies"]
                if enemies:
                    target_idx = max(
                        range(len(enemies)), key=lambda i: enemies[i]["hp"]
                    )
                    self.jrpg_battle = jrpg_player_attack(self.jrpg_battle, target_idx)
                    self.jrpg_battle_message = f"Bot attacked enemy {target_idx + 1}!"

                    # Enemy turn
                    self.jrpg_battle = jrpg_enemy_turn(self.jrpg_battle)

    def bot_shop(self):
        """AI for shop - buy cheapest affordable item"""
        if self.bot_state_timer % 60 == 0:  # Try every second
            # Try to buy something
            if self.shop_items_list:
                from space_invaders import can_purchase_upgrade

                # Find cheapest affordable item
                for i, item in enumerate(self.shop_items_list):
                    if can_purchase_upgrade(self.player_data, item["key"]):
                        self.shop_selected_index = i
                        # Simulate purchase (handled in parent on_update)
                        from space_invaders import purchase_upgrade, calculate_hearts

                        result = purchase_upgrade(
                            self.player_data, item["key"], self.current_shopkeeper
                        )
                        if result["success"]:
                            self.player_data = result["player_data"]
                            relationship = self.player_data["shopkeeper_relationships"][
                                self.current_shopkeeper
                            ]
                            coins_spent = relationship.get("coins_spent", 0)
                            new_hearts = calculate_hearts(coins_spent)
                            self.player_data["shopkeeper_relationships"][
                                self.current_shopkeeper
                            ]["hearts"] = new_hearts
                            print(
                                f"🛍️ Bot bought: {item['name']} for {result['price']} coins"
                            )
                        break

        # After shopping, continue playing by pressing R key
        if self.bot_state_timer > 120:  # Give 2 seconds in shop
            from space_invaders import (
                save_player_data,
                create_alien_grid,
                create_combo_state,
            )

            print("🎮 Bot exiting shop, continuing to next loop...")
            save_player_data(self.player_data)
            # Restart at wave 1 (simulating R key press)
            self.waves = 1  # Set to wave 1 since we're spawning wave 1 aliens
            self.game_state = PLAYING
            # Spawn first wave of new loop
            self.aliens = create_alien_grid(wave=1)
            self.bullets = []
            self.powerups = []
            self.boss = None
            self.combo = create_combo_state()
            print(f"🔄 Starting new loop at wave {self.waves}")

    def bot_dating(self):
        """AI for dating - always accept romance"""
        if self.bot_state_timer % 30 == 0:
            # Pick first date option and confirm
            self.dating_selected_index = 0

            from space_invaders import unlock_romance

            relationship = self.player_data["shopkeeper_relationships"][
                self.current_shopkeeper
            ]
            if not relationship.get("romanced", False):
                self.player_data["shopkeeper_relationships"][
                    self.current_shopkeeper
                ] = unlock_romance(relationship)
                from space_invaders import save_player_data

                save_player_data(self.player_data)
                print(f"💕 Bot romanced {self.current_shopkeeper}!")

            self.game_state = SHOP

    def on_draw(self):
        """Draw game with debug overlay"""
        super().on_draw()

        if self.debug_mode:
            self.draw_debug_overlay()

    def draw_debug_overlay(self):
        """Draw debug information overlay"""
        y = 570

        # Bot status
        arcade.draw_text(
            f"🤖 BOT | Frames: {self.stats['frames']} | Time: {self.stats['time_survived']:.1f}s",
            10,
            y,
            arcade.color.YELLOW,
            12,
            bold=True,
        )

        y -= 20
        arcade.draw_text(
            f"Shots: {self.stats['shots_fired']} | Deaths: {self.stats['deaths']} | Waves: {self.stats['waves_completed']}",
            10,
            y,
            arcade.color.WHITE,
            10,
        )

        # State info
        if self.game_state == PLAYING or self.game_state == SIDESCROLL:
            y -= 20
            arcade.draw_text(
                f"Target X: {self.bot_target_x:.0f} | Dodge: {self.bot_dodge_mode}",
                10,
                y,
                arcade.color.CYAN,
                10,
            )

            y -= 20
            enemy_bullets = len([b for b in self.bullets if b.get("enemy", False)])
            player_bullets = len([b for b in self.bullets if not b.get("enemy", False)])
            arcade.draw_text(
                f"Bullets: {player_bullets}P {enemy_bullets}E | Enemies: {len(self.aliens) + len(self.sidescroll_enemies)}",
                10,
                y,
                arcade.color.LIGHT_GRAY,
                10,
            )

        if self.game_state == SIDESCROLL:
            y -= 20
            arcade.draw_text(
                f"SIDESCROLL: Duration {self.sidescroll_duration}/600 | Enemies: {len(self.sidescroll_enemies)}",
                10,
                y,
                arcade.color.ORANGE,
                10,
            )

    def print_stats(self):
        """Print final statistics"""
        print("\n" + "=" * 70)
        print("🤖 AUTOPLAY BOT STATISTICS")
        print("=" * 70)
        print(
            f"Total Time: {self.stats['time_survived']:.1f}s ({self.stats['frames']} frames)"
        )
        print(f"Deaths: {self.stats['deaths']}")
        print(f"Highest Wave Reached: {self.stats['waves_completed']}")
        print(f"Shots Fired: {self.stats['shots_fired']}")
        print(f"Final Score: {self.score}")
        print(f"Current Wave: {self.waves}")
        print(f"Total Coins: {self.player_data['total_coins']}")
        print(f"Session Coins: {self.player.get('coins', 0)}")
        print(f"\nState Journey: {' → '.join(self.stats['state_changes'])}")

        # Count state transitions
        shop_visits = self.stats["state_changes"].count("shop")
        print(f"Shop Visits: {shop_visits}")
        print(f"Loops Completed: {shop_visits}")  # Each shop visit = 1 loop complete

        if self.stats["bugs_found"]:
            print(f"\n🐛 Bugs Found: {len(self.stats['bugs_found'])}")
            for bug in self.stats["bugs_found"]:
                print(f"  - {bug}")
        print("=" * 70 + "\n")

    def on_key_press(self, symbol, modifiers):
        """Handle debug controls"""
        if symbol == arcade.key.ESCAPE:
            print("\n🛑 Bot stopped by user")
            self.print_stats()
            self.close()
        elif symbol == arcade.key.P:
            # Pause (handled by setting update rate to 0)
            print("⏸️ Pause not implemented - press ESC to quit")
        elif symbol == arcade.key.G:
            # God mode - max out lives
            self.player["lives"] = 99
            print("😇 God mode activated!")
        elif symbol == arcade.key.W:
            # Skip wave
            self.aliens = []
            self.boss = None
            print("⏭️ Skipping to next wave...")


def main():
    """Run the autoplay bot"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Autoplay bot for Space Invaders debugging"
    )
    parser.add_argument(
        "--time", type=int, default=60, help="Max runtime in seconds (0 = unlimited)"
    )
    parser.add_argument("--no-debug", action="store_true", help="Disable debug overlay")
    parser.add_argument(
        "--cheat", action="store_true", help="Enable cheat mode (instant wave clear)"
    )
    args = parser.parse_args()

    bot = AutoPlayBot(
        debug_mode=not args.no_debug,
        max_duration=args.time,
        cheat_mode=args.cheat,
    )
    if args.cheat:
        print("🎮 CHEAT MODE ENABLED - Waves will clear instantly!")
    arcade.run()


if __name__ == "__main__":
    main()
