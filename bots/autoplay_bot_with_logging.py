#!/usr/bin/env python3
"""
Enhanced Autoplay Bot with Comprehensive Logging
Tracks progress through all sections and loops, then quits after 3 loops
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import arcade
import random
import time
from datetime import datetime

try:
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
except ImportError:
    print("❌ ERROR: Could not import game module")
    print("Make sure you're running this from the game directory")
    sys.exit(1)


class LoggedAutoPlayBot(SpaceInvadersGame):
    """AI bot with comprehensive logging and loop tracking"""

    def __init__(self, max_loops=3):
        """Initialize bot with loop tracking"""
        super().__init__()

        # Configuration
        self.max_loops = max_loops
        self.god_mode_enabled = True
        self.instant_kill_enabled = True

        # Tracking
        self.start_time = time.time()
        self.loops_completed = 0
        self.current_wave_on_entry = 0

        # Section tracking
        self.sections_reached = {
            "invaders": [],
            "sidescroll": [],
            "jrpg": [],
        }

        # State tracking
        self.state_history = []
        self.wave_history = []
        self.last_state = None
        self.last_wave = 0

        # Open log file
        self.log_filename = f"bot_run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        self.log_file = open(self.log_filename, "w", buffering=1)

        # Bot AI state
        self.bot_action_counter = 0
        self.shop_visit_count = 0

        # Start logging
        self.log("=" * 80)
        self.log("🤖 ENHANCED AUTOPLAY BOT - COMPREHENSIVE LOGGING")
        self.log("=" * 80)
        self.log(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"Max Loops: {max_loops}")
        self.log(f"God Mode: {self.god_mode_enabled}")
        self.log(f"Instant Kill: {self.instant_kill_enabled}")
        self.log(f"Log File: {self.log_filename}")
        self.log("=" * 80)
        self.log("")

        # Auto-start
        self.start_new_run()
        self.log(f"✅ Game started, initial wave: {self.waves}")
        self.log("")

    def log(self, message):
        """Log to both console and file"""
        print(message)
        self.log_file.write(message + "\n")

    def on_update(self, delta_time):
        """Update with tracking and logging"""

        # Track state changes
        if self.game_state != self.last_state:
            self.log(f"\n🔄 STATE CHANGE: {self.last_state} → {self.game_state}")
            self.state_history.append((time.time() - self.start_time, self.game_state))
            self.last_state = self.game_state

            # Log section entry
            if self.game_state == PLAYING:
                self.log(f"   📍 INVADERS MODE (Wave {self.waves})")
                self.sections_reached["invaders"].append(self.waves)

            elif self.game_state == SIDESCROLL:
                self.log(f"   📍 SIDESCROLL MODE (Wave {self.waves})")
                self.sections_reached["sidescroll"].append(self.waves)

            elif self.game_state == JRPG:
                self.log(f"   📍 JRPG MODE (Wave {self.waves})")
                self.sections_reached["jrpg"].append(self.waves)
                if self.jrpg_battle:
                    is_boss = "boss" in self.jrpg_battle
                    self.log(f"      Boss Battle: {is_boss}")

            elif self.game_state == VICTORY:
                self.loops_completed += 1
                self.log(f"   🏆 VICTORY! Loop {self.loops_completed} complete!")
                self.log(f"   Final Wave: {self.waves}")

                # Check if we should quit
                if self.loops_completed >= self.max_loops:
                    self.log("")
                    self.log("=" * 80)
                    self.log(f"✅ TARGET REACHED: {self.max_loops} loops completed!")
                    self.log("=" * 80)
                    self.print_final_summary()
                    self.close()
                    return

            elif self.game_state == SHOP:
                self.shop_visit_count += 1
                self.log(f"   🛍️ SHOP (Visit #{self.shop_visit_count})")

        # Track wave changes
        if self.waves != self.last_wave:
            self.log(f"\n📈 WAVE {self.last_wave} → {self.waves}")
            self.wave_history.append((time.time() - self.start_time, self.waves))
            self.last_wave = self.waves

        # Bot AI
        if self.game_state == START:
            self.start_new_run()

        elif self.game_state == PLAYING:
            self.bot_play_invaders()

        elif self.game_state == SIDESCROLL:
            self.bot_play_sidescroll()

        elif self.game_state == JRPG:
            self.bot_play_jrpg()

        elif self.game_state == SHOP:
            self.bot_handle_shop()

        elif self.game_state == VICTORY:
            # Auto-continue to next loop
            self.bot_action_counter += 1
            if self.bot_action_counter > 60:  # Wait 1 second
                self.log("   ⏭️ Continuing to next loop...")
                self.on_key_press(arcade.key.R, 0)
                self.bot_action_counter = 0

        elif self.game_state == GAME_OVER:
            self.log("\n💀 GAME OVER")
            self.print_final_summary()
            self.close()
            return

        # Call parent update
        super().on_update(delta_time)

    def bot_play_invaders(self):
        """Bot AI for invaders mode"""
        # God mode
        if self.god_mode_enabled:
            self.player["lives"] = 999

        # Instant kill
        if self.instant_kill_enabled:
            if self.aliens:
                self.aliens = []
            if self.boss:
                self.boss["health"] = 0

        # Shoot constantly
        if self.shoot_cooldown <= 0:
            self.shoot_pressed = True
        else:
            self.shoot_pressed = False

        # Simple movement (stay centered)
        target_x = 400
        if self.player["x"] < target_x - 10:
            self.right_pressed = True
            self.left_pressed = False
        elif self.player["x"] > target_x + 10:
            self.left_pressed = True
            self.right_pressed = False
        else:
            self.left_pressed = False
            self.right_pressed = False

    def bot_play_sidescroll(self):
        """Bot AI for sidescroll mode"""
        # God mode
        if self.god_mode_enabled:
            self.player["lives"] = 999

        # Instant kill
        if self.instant_kill_enabled and hasattr(self, "sidescroll_boss"):
            if self.sidescroll_boss:
                self.sidescroll_boss["health"] = 0

        # Shoot constantly
        if self.shoot_cooldown <= 0:
            self.shoot_pressed = True
        else:
            self.shoot_pressed = False

        # Simple movement (stay centered)
        self.up_pressed = False
        self.down_pressed = False
        self.left_pressed = False
        self.right_pressed = False

    def bot_play_jrpg(self):
        """Bot AI for JRPG mode"""
        # God mode
        if self.god_mode_enabled and self.jrpg_battle:
            self.jrpg_battle["player_hp"] = self.jrpg_battle["player_max_hp"]

        # Instant kill
        if self.instant_kill_enabled and self.jrpg_battle:
            if "boss" in self.jrpg_battle:
                self.jrpg_battle["boss"]["hp"] = 0
            else:
                self.jrpg_battle["enemies"] = []

        # Auto-attack logic handled by game on_key_press
        self.bot_action_counter += 1
        if self.bot_action_counter > 30:  # Every 0.5 seconds
            # Simulate ENTER key to attack
            if self.jrpg_battle and self.jrpg_battle.get("turn") == "player":
                self.on_key_press(arcade.key.ENTER, 0)
            self.bot_action_counter = 0

    def bot_handle_shop(self):
        """Bot AI for shop - just exit quickly"""
        self.bot_action_counter += 1
        if self.bot_action_counter > 60:  # Wait 1 second
            self.log("   ⏭️ Exiting shop...")
            self.on_key_press(arcade.key.R, 0)  # Press R to continue
            self.bot_action_counter = 0

    def print_final_summary(self):
        """Print comprehensive final summary"""
        runtime = time.time() - self.start_time

        self.log("")
        self.log("=" * 80)
        self.log("📊 FINAL SUMMARY")
        self.log("=" * 80)
        self.log("")

        self.log(f"⏱️ Runtime: {runtime:.1f} seconds ({runtime / 60:.1f} minutes)")
        self.log(f"🔄 Loops Completed: {self.loops_completed}/{self.max_loops}")
        self.log(f"📈 Final Wave: {self.waves}")
        self.log(f"🛍️ Shop Visits: {self.shop_visit_count}")
        self.log("")

        self.log("🎮 SECTIONS REACHED:")
        self.log(
            f"   INVADERS:   {len(self.sections_reached['invaders'])} times - Waves: {self.sections_reached['invaders']}"
        )
        self.log(
            f"   SIDESCROLL: {len(self.sections_reached['sidescroll'])} times - Waves: {self.sections_reached['sidescroll']}"
        )
        self.log(
            f"   JRPG:       {len(self.sections_reached['jrpg'])} times - Waves: {self.sections_reached['jrpg']}"
        )
        self.log("")

        # Check if all sections were reached
        invaders_ok = len(self.sections_reached["invaders"]) > 0
        sidescroll_ok = len(self.sections_reached["sidescroll"]) > 0
        jrpg_ok = len(self.sections_reached["jrpg"]) > 0

        self.log("✅ VERIFICATION:")
        self.log(f"   {'✅' if invaders_ok else '❌'} Invaders mode reached")
        self.log(f"   {'✅' if sidescroll_ok else '❌'} Sidescroll mode reached")
        self.log(f"   {'✅' if jrpg_ok else '❌'} JRPG mode reached")
        self.log("")

        if invaders_ok and sidescroll_ok and jrpg_ok:
            self.log("🎉 🎉 🎉 SUCCESS! ALL 3 GENRES VERIFIED! 🎉 🎉 🎉")
        else:
            self.log("❌ FAILURE: Not all genres were reached")

        self.log("")
        self.log("📝 State History:")
        for timestamp, state in self.state_history[:20]:  # First 20 states
            self.log(f"   {timestamp:6.1f}s: {state}")
        if len(self.state_history) > 20:
            self.log(f"   ... and {len(self.state_history) - 20} more state changes")

        self.log("")
        self.log("=" * 80)
        self.log(f"Log saved to: {self.log_filename}")
        self.log("=" * 80)

        # Close log file
        self.log_file.close()


def main():
    """Run the logged autoplay bot"""
    print("\n🎮 Starting Enhanced Autoplay Bot with Logging...")
    print("This will play through 3 complete loops and log everything.\n")

    # Create and run
    try:
        bot = LoggedAutoPlayBot(max_loops=3)
        arcade.run()
    except Exception as e:
        print(f"\n❌ Error running bot: {e}")
        import traceback

        traceback.print_exc()


if __name__ == "__main__":
    main()
