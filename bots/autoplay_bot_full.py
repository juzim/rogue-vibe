"""Enhanced Autoplay Bot - Full feature coverage with shopkeeper rotation"""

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
    SCREEN_WIDTH,
    SCREEN_HEIGHT,
)
from space_invaders import (
    get_shop_items,
    get_upgrade_price,
    can_purchase_upgrade,
    purchase_upgrade,
    calculate_hearts,
    unlock_romance,
    save_player_data,
    jrpg_player_attack,
    jrpg_enemy_turn,
    get_shopkeeper_info,
)
from sprites import create_shopkeeper_sprite


class FullFeatureBot(SpaceInvadersGame):
    """Enhanced AI bot that guarantees full feature coverage"""

    def __init__(
        self,
        debug_mode=True,
        max_duration=600,
        god_mode=True,
        damage_multiplier=10,
        fullscreen=False,
    ):
        """
        Initialize the full feature bot

        Args:
            debug_mode: Show debug overlay
            max_duration: Max seconds to run (0 = unlimited)
            god_mode: Start with 999 lives
            damage_multiplier: Damage multiplier for faster kills (default 10x)
            fullscreen: Run in fullscreen mode
        """
        super().__init__()

        # Set fullscreen if requested
        if fullscreen:
            self.set_fullscreen(True)
            print("🖥️ Fullscreen mode enabled! Press F to toggle, ESC to exit.")

        self.debug_mode = debug_mode
        self.max_duration = max_duration
        self.start_time = time.time()
        self.god_mode_enabled = god_mode
        self.damage_multiplier = damage_multiplier

        # Shopkeeper rotation system
        self.shopkeeper_rotation = ["zara", "blorp", "gleep", "xylara", "boltz"]
        self.shopkeeper_index = 0
        self.shop_visit_count = 0

        # Bot state
        self.bot_action_counter = 0
        self.bot_target_x = 400
        self.bot_dodge_mode = False
        self.bot_dodge_timer = 0

        # Enhanced statistics
        self.stats = {
            "frames": 0,
            "shots_fired": 0,
            "enemies_killed": 0,
            "deaths": 0,
            "waves_completed": 0,
            "time_survived": 0,
            "state_changes": [],
            "bugs_found": [],
            "shop_visits": 0,
            "items_purchased": 0,
            "total_spent": 0,
            "romances_unlocked": 0,
            "sidescroll_reached": False,
            "jrpg_reached": False,
            "victory_reached": False,
        }

        # Sidescroll-specific tracking
        self.sidescroll_stats = {
            "bullets_fired": 0,
            "enemies_killed": 0,
            "duration_frames": 0,
            "bugs_detected": [],
        }

        # Auto-start game
        self.start_new_run()

        # Apply god mode if enabled
        if self.god_mode_enabled:
            self.player["lives"] = 999
            print(f"😇 God mode auto-enabled! (999 lives)")

        if self.damage_multiplier > 1:
            print(
                f"💥 Damage multiplier: {self.damage_multiplier}x (bosses die faster!)"
            )

        print("\n" + "=" * 70)
        print("🤖 FULL FEATURE BOT STARTED")
        print("=" * 70)
        print(f"Debug Mode: {debug_mode}")
        print(f"God Mode: {god_mode}")
        print(f"Damage Multiplier: {damage_multiplier}x")
        print(f"Max Duration: {max_duration}s (0 = unlimited)")
        print(f"Shopkeeper Rotation: {' → '.join(self.shopkeeper_rotation)}")
        print("\nGoal: Complete all 6 waves, buy all upgrades, romance all shopkeepers")
        print("\nControls:")
        print("  [ESC] - Stop bot and show statistics")
        print("  [W] - Skip to next wave")
        print("=" * 70 + "\n")

    def enter_shop(self):
        """Override to use rotating shopkeeper selection"""
        self.game_state = SHOP
        self.shop_selected_index = 0

        # Use next shopkeeper in rotation
        self.current_shopkeeper = self.shopkeeper_rotation[self.shopkeeper_index]
        self.shopkeeper_index = (self.shopkeeper_index + 1) % len(
            self.shopkeeper_rotation
        )
        self.shop_visit_count += 1
        self.stats["shop_visits"] += 1

        print(
            f"🛍️ Shop Visit #{self.shop_visit_count}: {self.current_shopkeeper.upper()}"
        )

        # Create shopkeeper sprite and sprite list
        self.shopkeeper_sprite = create_shopkeeper_sprite(self.current_shopkeeper, 0)
        self.shopkeeper_sprite_list = arcade.SpriteList()
        self.shopkeeper_sprite_list.append(self.shopkeeper_sprite)

        # Create shop items list (this shopkeeper's inventory only!)
        all_items = get_shop_items(self.current_shopkeeper)
        self.shop_items_list = []
        for key, item in all_items.items():
            self.shop_items_list.append({"key": key, **item})

        # Sort by price (ascending - bot will buy cheapest first to spread coins)
        self.shop_items_list.sort(
            key=lambda x: get_upgrade_price(
                x["key"],
                self.player_data["permanent_upgrades"].get(
                    x["key"], 0 if x["type"] == "numeric" else False
                ),
            )
        )

    def on_update(self, delta_time):
        """Update with bot AI logic"""
        self.stats["frames"] += 1
        self.stats["time_survived"] = time.time() - self.start_time
        self.bot_action_counter += (
            1  # INCREMENT EVERY FRAME, NOT JUST IN CERTAIN STATES!
        )

        # Check max duration
        if self.max_duration > 0 and self.stats["time_survived"] > self.max_duration:
            print(f"\n⏰ Max duration reached ({self.max_duration}s)")
            self.print_stats()
            self.close()
            return

        # Track state changes
        current_state = self.game_state
        if (
            len(self.stats["state_changes"]) == 0
            or self.stats["state_changes"][-1] != current_state
        ):
            self.stats["state_changes"].append(current_state)
            print(f"🎮 State Change: {current_state.upper()}")

            # Track special states
            if current_state == SIDESCROLL:
                self.stats["sidescroll_reached"] = True
                print("   ⭐ SIDESCROLL MODE - Watch carefully for bugs!")
            elif current_state == JRPG:
                self.stats["jrpg_reached"] = True
                print("   ⚔️ JRPG BATTLE")
            elif current_state == VICTORY:
                self.stats["victory_reached"] = True
                print("   🎉 VICTORY!")

        # Handle different game states with bot AI
        # Debug: Print current state every 2 seconds
        if self.bot_action_counter % 120 == 0:
            print(
                f"   🎯 Current state: {self.game_state}, frame: {self.bot_action_counter}"
            )

        if self.game_state == START:
            self.start_new_run()
            if self.god_mode_enabled:
                self.player["lives"] = 999

        elif self.game_state == PLAYING:
            self.bot_play_invaders()

        elif self.game_state == SIDESCROLL:
            self.bot_play_sidescroll()

        elif self.game_state == JRPG:
            self.bot_play_jrpg()

        elif self.game_state == SHOP:
            if self.bot_action_counter % 60 == 0:  # Debug output every second
                print(
                    f"   🔧 DEBUG: In shop, bot_action_counter={self.bot_action_counter}"
                )
            self.bot_shop()

        elif self.game_state == DATING:
            self.bot_dating()

        elif self.game_state == GAME_OVER:
            self.stats["deaths"] += 1
            print(f"💀 Bot died! Deaths: {self.stats['deaths']}")
            # Go to shop to continue
            self.enter_shop()

        elif self.game_state == VICTORY:
            if not hasattr(self, "_victory_count"):
                self._victory_count = 0
                print("🎉 VICTORY! Game completed successfully!")

            self._victory_count += 1

            # Only continue shopping if we have enough coins to romance more shopkeepers
            # Need at least 100 coins to get 5 hearts (100 / 20 = 5)
            if self._victory_count > 180 and self.player_data["total_coins"] >= 100:
                # Continue to shop for more purchases/romances
                self.enter_shop()
            elif self._victory_count > 180:
                # No more coins, stop the bot
                print(
                    f"\n✅ Bot complete! Not enough coins to romance more shopkeepers."
                )
                print(f"   Coins remaining: {self.player_data['total_coins']}")
                print(f"   Need 100+ coins to romance another shopkeeper")
                self.print_stats()
                self.close()

        # Call parent update
        super().on_update(delta_time)

        # Track wave completion
        if hasattr(self, "_last_wave"):
            if self.waves > self._last_wave:
                self.stats["waves_completed"] += 1
                print(f"✅ Wave {self._last_wave} → Wave {self.waves}")
        self._last_wave = self.waves

    def bot_play_invaders(self):
        """AI for regular invader mode"""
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

        # Shoot constantly (normal cooldown)
        self.space_pressed = True
        if self.shoot_cooldown == 0:
            self.stats["shots_fired"] += 1

        # Super Cheat: Instantly kill all enemies every second (no lag!)
        if self.damage_multiplier > 10 and self.bot_action_counter % 60 == 0:
            if self.aliens:
                print(f"   💥 Cheat: Destroying {len(self.aliens)} aliens!")
                self.aliens = []
            if self.boss:
                print(f"   💥 Cheat: Destroying boss!")
                self.boss = None  # Set to None, not just health to 0

    def bot_play_sidescroll(self):
        """AI for sidescroll mode with enhanced tracking"""
        self.sidescroll_stats["duration_frames"] += 1

        player_x = self.player["x"]
        player_y = self.player["y"]

        # Track bullet counts
        player_bullets = [b for b in self.bullets if not b.get("enemy", False)]
        enemy_bullets = [b for b in self.bullets if b.get("enemy", False)]

        # Detect if bullets are rendering (check if any exist)
        if len(player_bullets) == 0 and self.sidescroll_stats["duration_frames"] > 60:
            if "no_bullets" not in self.sidescroll_stats["bugs_detected"]:
                self.sidescroll_stats["bugs_detected"].append("no_bullets")
                print("   🐛 BUG DETECTED: No player bullets in sidescroll!")

        # Dodge enemy bullets vertically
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
        if self.shoot_cooldown == 0:
            self.sidescroll_stats["bullets_fired"] += 1

    def bot_play_jrpg(self):
        """AI for JRPG combat mode"""
        if not self.jrpg_in_target_select:
            self.jrpg_menu_index = 0
            if self.jrpg_battle and self.bot_action_counter % 60 == 0:  # Every second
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
        """AI for shop - buy items and romance shopkeepers"""
        # Track time in THIS shop visit
        if not hasattr(self, "_shop_entry_time"):
            self._shop_entry_time = self.bot_action_counter
            print(f"   🛒 Entered shop at frame {self.bot_action_counter}")
            print(f"   💰 Current coins: {self.player_data['total_coins']}")
            print(f"   🛍️ Items in shop: {len(self.shop_items_list)}")

        time_in_shop = self.bot_action_counter - self._shop_entry_time

        # Get relationship status
        relationship = self.player_data["shopkeeper_relationships"].get(
            self.current_shopkeeper,
            {"hearts": 0, "romanced": False, "coins_spent": 0},
        )

        # Check if there's anything affordable to buy
        can_buy_something = False
        if self.shop_items_list and self.player_data["total_coins"] >= 10:
            for item in self.shop_items_list:
                if can_purchase_upgrade(self.player_data, item["key"]):
                    can_buy_something = True
                    break

        # Debug print every second
        if self.bot_action_counter % 60 == 0:
            print(
                f"   🔧 Shop debug: time={time_in_shop}, can_buy={can_buy_something}, romanced={relationship.get('romanced', False)}"
            )

        # ALWAYS exit after max time OR if nothing to do
        should_exit = False
        exit_reason = ""

        # HARD LIMIT: Always exit after 5 seconds no matter what
        if time_in_shop > 300:  # 5 seconds absolute maximum
            should_exit = True
            exit_reason = "hard timeout (5 seconds)"
        # Exit if romanced and can't buy anything
        elif relationship.get("romanced", False) and not can_buy_something:
            if time_in_shop > 60:  # 1 second grace
                should_exit = True
                exit_reason = "already romanced, nothing to buy"
        # Exit if no coins and can't buy anything
        elif not can_buy_something:
            if time_in_shop > 60:  # 1 second grace
                should_exit = True
                exit_reason = "nothing affordable"

        if should_exit:
            print(
                f"   ▶️ Leaving shop ({exit_reason}) - coins: {self.player_data['total_coins']}"
            )
            save_player_data(self.player_data)
            self.game_state = PLAYING
            if hasattr(self, "_shop_entry_time"):
                del self._shop_entry_time
            return

        if self.bot_action_counter % 30 == 0:  # Try every 0.5 seconds
            # First, try to romance if 5 hearts
            if relationship.get("hearts", 0) >= 5 and not relationship.get(
                "romanced", False
            ):
                # Auto-enter dating mode
                print(
                    f"   💕 {self.current_shopkeeper} has 5 hearts! Auto-romancing..."
                )
                self.enter_dating()
                return

            # Try to buy something
            bought_something = False
            if self.shop_items_list and can_buy_something:
                # Find cheapest affordable item
                for i, item in enumerate(self.shop_items_list):
                    if can_purchase_upgrade(self.player_data, item["key"]):
                        self.shop_selected_index = i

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

                            self.stats["items_purchased"] += 1
                            self.stats["total_spent"] += result["price"]

                            print(
                                f"   🛍️ Bought: {item['name']} ({result['price']} coins) | Hearts: {new_hearts}/5"
                            )
                            bought_something = True
                        break

            # Check if we should exit shop
            should_exit = False
            exit_reason = ""

            # Exit if already romanced AND nothing left to buy
            if relationship.get("romanced", False) and not bought_something:
                should_exit = True
                exit_reason = "already romanced, nothing to buy"
            # Exit if spent enough time (5 seconds)
            elif time_in_shop > 300:
                should_exit = True
                exit_reason = f"timeout ({time_in_shop} frames)"
            # Exit if out of money
            elif self.player_data["total_coins"] < 10:
                should_exit = True
                exit_reason = "out of coins"

            if should_exit:
                save_player_data(self.player_data)
                print(
                    f"   ▶️ Leaving shop ({exit_reason}) - coins: {self.player_data['total_coins']}"
                )
                self.game_state = PLAYING
                del self._shop_entry_time  # Reset for next shop visit

    def bot_dating(self):
        """AI for dating - always accept romance"""
        if self.bot_action_counter % 30 == 0:
            # Pick first date option and confirm
            self.dating_selected_index = 0

            relationship = self.player_data["shopkeeper_relationships"][
                self.current_shopkeeper
            ]
            if not relationship.get("romanced", False):
                self.player_data["shopkeeper_relationships"][
                    self.current_shopkeeper
                ] = unlock_romance(relationship)
                save_player_data(self.player_data)
                self.stats["romances_unlocked"] += 1
                print(
                    f"   💕 Romanced {self.current_shopkeeper}! ({self.stats['romances_unlocked']}/5)"
                )

            self.game_state = SHOP

    def on_draw(self):
        """Draw game with debug overlay"""
        super().on_draw()

        if self.debug_mode:
            self.draw_debug_overlay()

    def draw_debug_overlay(self):
        """Draw enhanced debug information"""
        y = 570

        # Bot status
        arcade.draw_text(
            f"🤖 BOT | Time: {self.stats['time_survived']:.1f}s | Wave: {self.waves} | Lives: {self.player['lives']}",
            10,
            y,
            arcade.color.YELLOW,
            12,
            bold=True,
        )

        y -= 20
        arcade.draw_text(
            f"Shop Visits: {self.stats['shop_visits']} | Purchases: {self.stats['items_purchased']} | Spent: {self.stats['total_spent']} | Coins: {self.player_data['total_coins']}",
            10,
            y,
            arcade.color.WHITE,
            10,
        )

        y -= 20
        arcade.draw_text(
            f"Romances: {self.stats['romances_unlocked']}/5 | Sidescroll: {'✅' if self.stats['sidescroll_reached'] else '❌'} | JRPG: {'✅' if self.stats['jrpg_reached'] else '❌'} | Victory: {'✅' if self.stats['victory_reached'] else '❌'}",
            10,
            y,
            arcade.color.CYAN,
            10,
        )

        # State-specific info
        if self.game_state == PLAYING or self.game_state == SIDESCROLL:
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
                f"⭐ SIDESCROLL: {self.sidescroll_duration}/600 frames | Bullets Fired: {self.sidescroll_stats['bullets_fired']}",
                10,
                y,
                arcade.color.ORANGE,
                10,
                bold=True,
            )

            if self.sidescroll_stats["bugs_detected"]:
                y -= 20
                arcade.draw_text(
                    f"🐛 Bugs: {', '.join(self.sidescroll_stats['bugs_detected'])}",
                    10,
                    y,
                    arcade.color.RED,
                    10,
                    bold=True,
                )

    def print_stats(self):
        """Print comprehensive statistics"""
        print("\n" + "=" * 70)
        print("🤖 FULL FEATURE BOT STATISTICS")
        print("=" * 70)
        print(
            f"Total Time: {self.stats['time_survived']:.1f}s ({self.stats['frames']} frames)"
        )
        print(f"Deaths: {self.stats['deaths']}")
        print(f"Final Wave: {self.waves}")
        print(f"Final Score: {self.score}")
        print(f"Final Coins: {self.player_data['total_coins']}")
        print()
        print("SHOP & ROMANCE:")
        print(f"  Shop Visits: {self.stats['shop_visits']}")
        print(f"  Items Purchased: {self.stats['items_purchased']}")
        print(f"  Total Spent: {self.stats['total_spent']} coins")
        print(f"  Romances Unlocked: {self.stats['romances_unlocked']}/5")
        print()
        print("FEATURE COVERAGE:")
        print(
            f"  Sidescroll Reached: {'✅ YES' if self.stats['sidescroll_reached'] else '❌ NO'}"
        )
        print(f"  JRPG Reached: {'✅ YES' if self.stats['jrpg_reached'] else '❌ NO'}")
        print(
            f"  Victory Reached: {'✅ YES' if self.stats['victory_reached'] else '❌ NO'}"
        )
        print()
        print(f"State Journey: {' → '.join(self.stats['state_changes'])}")

        if self.stats["sidescroll_reached"]:
            print()
            print("SIDESCROLL ANALYSIS:")
            print(f"  Duration: {self.sidescroll_stats['duration_frames']} frames")
            print(f"  Bullets Fired: {self.sidescroll_stats['bullets_fired']}")
            if self.sidescroll_stats["bugs_detected"]:
                print(
                    f"  🐛 Bugs Detected: {', '.join(self.sidescroll_stats['bugs_detected'])}"
                )
            else:
                print(f"  ✅ No obvious bugs detected")

        print()
        print("SHOPKEEPER RELATIONSHIPS:")
        for name, rel in self.player_data["shopkeeper_relationships"].items():
            hearts = rel.get("hearts", 0)
            romanced = "💕" if rel.get("romanced", False) else "  "
            coins = rel.get("coins_spent", 0)
            print(f"  {romanced} {name:8} - {hearts}/5 hearts ({coins} coins spent)")

        print("=" * 70 + "\n")

    def on_key_press(self, symbol, modifiers):
        """Handle debug controls"""
        if symbol == arcade.key.ESCAPE:
            print("\n🛑 Bot stopped by user")
            self.print_stats()
            self.close()
        elif symbol == arcade.key.F:
            # Toggle fullscreen
            self.set_fullscreen(not self.fullscreen)
            print(f"🖥️ Fullscreen: {'ON' if self.fullscreen else 'OFF'}")
        elif symbol == arcade.key.W:
            # Skip wave
            self.aliens = []
            self.boss = None
            print("⏭️ Skipping to next wave...")


def main():
    """Run the full feature bot"""
    import argparse

    parser = argparse.ArgumentParser(description="Full feature autoplay bot")
    parser.add_argument(
        "--time", type=int, default=600, help="Max runtime in seconds (0 = unlimited)"
    )
    parser.add_argument("--no-debug", action="store_true", help="Disable debug overlay")
    parser.add_argument("--no-god", action="store_true", help="Disable god mode")
    parser.add_argument(
        "--damage", type=int, default=10, help="Damage multiplier (default 10x)"
    )
    parser.add_argument(
        "--fullscreen", "-f", action="store_true", help="Run in fullscreen mode"
    )
    args = parser.parse_args()

    bot = FullFeatureBot(
        debug_mode=not args.no_debug,
        max_duration=args.time,
        god_mode=not args.no_god,
        damage_multiplier=args.damage,
        fullscreen=args.fullscreen,
    )
    arcade.run()


if __name__ == "__main__":
    main()
