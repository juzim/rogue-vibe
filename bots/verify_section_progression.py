#!/usr/bin/env python3
"""
Verification Script: Test Section Progression Through All 3 Genres

This script uses cheats to quickly verify that the game actually progresses
through all 3 sections: Invaders → Sidescroll → JRPG

It logs everything to confirm each mode is reached and functional.
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    import arcade
except ImportError:
    print("❌ ERROR: arcade not installed")
    print("Run: pip install arcade pillow")
    sys.exit(1)

from game import SpaceInvadersGame, PLAYING, SIDESCROLL, JRPG, SHOP, VICTORY, GAME_OVER
from space_invaders import get_next_wave_content


class SectionProgressionVerifier(SpaceInvadersGame):
    """Extended game class with detailed logging and fast progression"""

    def __init__(self):
        super().__init__()

        # Verification tracking
        self.sections_reached = set()
        self.waves_completed = []
        self.bosses_defeated = []
        self.game_states_visited = set()

        # Logging
        self.log_file = open("section_progression_log.txt", "w")
        self.log("=" * 80)
        self.log("SECTION PROGRESSION VERIFICATION TEST")
        self.log("=" * 80)
        self.log(f"Initial state: {self.game_state}")
        self.log(f"Initial wave: {self.waves}")
        self.log("")

        # Cheats enabled
        self.god_mode = True
        self.instant_kill = True
        self.auto_advance = True

        self.log("✅ Cheats enabled:")
        self.log("   - God mode: Player never dies")
        self.log("   - Instant kill: Enemies die in 1 hit")
        self.log("   - Auto advance: Waves complete instantly")
        self.log("")

    def log(self, message):
        """Log to both console and file"""
        print(message)
        self.log_file.write(message + "\n")
        self.log_file.flush()

    def setup(self):  # type: ignore
        """Override setup to start fresh"""
        super().setup()  # type: ignore
        self.log("🎮 Game setup complete, starting verification...")
        self.log("")

    def update(self, delta_time):  # type: ignore
        """Override update to track state changes and auto-progress"""
        old_state = self.game_state
        old_wave = self.waves

        # Track state
        self.game_states_visited.add(self.game_state)

        # Log state changes
        if self.game_state == PLAYING:
            self.sections_reached.add("invaders")
        elif self.game_state == SIDESCROLL:
            self.sections_reached.add("sidescroll")
        elif self.game_state == JRPG:
            self.sections_reached.add("jrpg")

        # Auto-kill enemies for fast progression
        if self.instant_kill:
            if self.game_state == PLAYING and self.aliens:
                # Kill all aliens instantly
                self.aliens = []
                self.log(f"   💥 Instant killed all aliens (wave {self.waves})")

            if self.game_state == PLAYING and self.boss:
                # Kill boss instantly
                self.boss["health"] = 0
                self.log(f"   💥 Instant killed invaders boss (wave {self.waves})")

            if (
                self.game_state == SIDESCROLL
                and hasattr(self, "sidescroll_boss")
                and self.sidescroll_boss
            ):
                # Kill sidescroll boss
                self.sidescroll_boss["health"] = 0
                self.log(f"   💥 Instant killed sidescroll boss (wave {self.waves})")

            if self.game_state == JRPG and self.jrpg_battle:
                # End JRPG battle
                if "boss" in self.jrpg_battle:
                    self.jrpg_battle["boss"]["hp"] = 0
                    self.log(f"   💥 Instant killed JRPG boss (wave {self.waves})")
                else:
                    self.jrpg_battle["enemies"] = []
                    self.log(f"   💥 Instant killed JRPG enemies (wave {self.waves})")

        # Call parent update
        super().update(delta_time)  # type: ignore

        # Log state transitions
        if self.game_state != old_state:
            self.log(f"\n🔄 STATE CHANGE: {old_state} → {self.game_state}")

            if self.game_state == SIDESCROLL:
                self.log("   ✅ SIDESCROLL MODE REACHED!")
                self.log(f"   Wave: {self.waves}")
                content = get_next_wave_content(self.waves)
                self.log(f"   Content: {content}")

            elif self.game_state == JRPG:
                self.log("   ✅ JRPG MODE REACHED!")
                self.log(f"   Wave: {self.waves}")
                content = get_next_wave_content(self.waves)
                self.log(f"   Content: {content}")
                if self.jrpg_battle:
                    is_boss = "boss" in self.jrpg_battle
                    self.log(f"   Is boss battle: {is_boss}")

            elif self.game_state == VICTORY:
                self.log("   ✅ VICTORY SCREEN REACHED!")
                self.log(f"   Final wave: {self.waves}")

            elif self.game_state == SHOP:
                self.log("   🛍️ SHOP ENTERED")
                # Auto-exit shop
                self.game_state = PLAYING
                self.log("   ⏭️ Auto-exited shop")

        # Log wave progression
        if self.waves != old_wave:
            self.log(f"\n📈 WAVE ADVANCED: {old_wave} → {self.waves}")
            content = get_next_wave_content(self.waves)
            self.log(f"   Next content: {content}")

            if self.waves not in self.waves_completed:
                self.waves_completed.append(self.waves)

        # Auto-stop when victory reached
        if self.game_state == VICTORY:
            self.log("")
            self.log("=" * 80)
            self.print_summary()
            arcade.close_window()

    def print_summary(self):
        """Print verification summary"""
        self.log("VERIFICATION SUMMARY")
        self.log("=" * 80)
        self.log("")

        self.log("📊 Sections Reached:")
        for section in ["invaders", "sidescroll", "jrpg"]:
            if section in self.sections_reached:
                self.log(f"   ✅ {section.upper()}")
            else:
                self.log(f"   ❌ {section.upper()} - NOT REACHED!")
        self.log("")

        self.log("🎮 Game States Visited:")
        for state in sorted(self.game_states_visited):
            self.log(f"   ✅ {state}")
        self.log("")

        self.log(f"📈 Waves Completed: {self.waves_completed}")
        self.log(f"   Total waves: {len(self.waves_completed)}")
        self.log("")

        self.log("🎯 VERIFICATION RESULT:")
        if len(self.sections_reached) == 3:
            self.log("   ✅ ✅ ✅ ALL 3 SECTIONS CONFIRMED WORKING!")
            self.log("   The game DOES progress through all genres.")
        else:
            self.log(
                f"   ❌ FAILURE: Only {len(self.sections_reached)}/3 sections reached"
            )
            self.log(
                f"   Missing: {set(['invaders', 'sidescroll', 'jrpg']) - self.sections_reached}"
            )

        self.log("")
        self.log("=" * 80)
        self.log_file.close()


def main():
    """Run the verification test"""
    print("\n🔍 Starting Section Progression Verification...")
    print(
        "This will play through all 9 waves with cheats to verify all sections work.\n"
    )

    # Create window
    game = SectionProgressionVerifier()
    game.setup()

    # Run
    arcade.run()


if __name__ == "__main__":
    main()
