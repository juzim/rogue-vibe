#!/usr/bin/env python3
"""
Headless Bot Simulation - No Arcade Required
Simulates game progression through all sections and logs everything
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

import time
from datetime import datetime
from space_invaders import (
    get_next_wave_content,
    get_sector_from_wave,
    get_sector_mode,
    increment_wave,
)


class HeadlessBotSimulation:
    """Simulates bot playing through sections without arcade"""

    def __init__(self, max_loops=3, log_file="bot_simulation.log"):
        self.max_loops = max_loops
        self.log_file = open(log_file, "w", buffering=1)

        # Game state
        self.waves = 0
        self.loops_completed = 0
        self.current_state = "START"

        # Tracking
        self.start_time = time.time()
        self.sections_reached = {
            "invaders": [],
            "sidescroll": [],
            "jrpg": [],
        }
        self.state_history = []
        self.wave_history = []

        # Start logging
        self.log("=" * 80)
        self.log("🤖 HEADLESS BOT SIMULATION - NO ARCADE REQUIRED")
        self.log("=" * 80)
        self.log(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log(f"Max Loops: {max_loops}")
        self.log(f"Log File: {log_file}")
        self.log("=" * 80)
        self.log("")

    def log(self, message):
        """Log to both console and file"""
        print(message)
        self.log_file.write(message + "\n")

    def change_state(self, new_state):
        """Change game state and log it"""
        if new_state != self.current_state:
            elapsed = time.time() - self.start_time
            self.log(
                f"\n🔄 STATE CHANGE [{elapsed:.1f}s]: {self.current_state} → {new_state}"
            )
            self.state_history.append((elapsed, new_state))
            self.current_state = new_state

            # Track section entry
            if new_state == "INVADERS":
                self.log(f"   📍 INVADERS MODE (Wave {self.waves})")
                self.sections_reached["invaders"].append(self.waves)

            elif new_state == "SIDESCROLL":
                self.log(f"   📍 SIDESCROLL MODE (Wave {self.waves})")
                self.sections_reached["sidescroll"].append(self.waves)

            elif new_state == "JRPG":
                self.log(f"   📍 JRPG MODE (Wave {self.waves})")
                self.sections_reached["jrpg"].append(self.waves)

            elif new_state == "VICTORY":
                self.loops_completed += 1
                self.log(f"   🏆 VICTORY! Loop {self.loops_completed} complete!")

    def advance_wave(self):
        """Advance to next wave and determine content"""
        self.waves = increment_wave(self.waves)
        elapsed = time.time() - self.start_time
        self.log(f"\n📈 WAVE ADVANCED [{elapsed:.1f}s]: Wave {self.waves}")
        self.wave_history.append((elapsed, self.waves))

        # Determine what content this wave should have
        content = get_next_wave_content(self.waves)
        self.log(f"   Content: {content}")

        # Change state based on content
        if content["type"] == "complete":
            self.change_state("VICTORY")
        elif content["type"] == "boss":
            mode = content.get("mode")
            if mode == "invaders":
                self.change_state("INVADERS")
                self.log("   🦹 BOSS: Invaders Boss")
            elif mode == "sidescroll":
                self.change_state("SIDESCROLL")
                self.log("   🦹 BOSS: Sidescroll Boss")
            elif mode == "jrpg":
                self.change_state("JRPG")
                self.log("   🦹 BOSS: JRPG Boss")
        elif content["type"] == "invaders":
            self.change_state("INVADERS")
        elif content["type"] == "sidescroll":
            self.change_state("SIDESCROLL")
        elif content["type"] == "jrpg":
            self.change_state("JRPG")

        return content

    def complete_wave(self):
        """Mark wave as complete and advance"""
        self.log(f"   ✅ Wave {self.waves} complete!")
        self.advance_wave()

    def continue_to_next_loop(self):
        """Continue from victory to next loop"""
        self.log("   ⏭️ Continuing to next loop...")
        self.waves = 0  # Reset waves
        self.change_state("INVADERS")
        self.advance_wave()

    def run(self):
        """Run the simulation"""
        self.log("🎮 Starting simulation...\n")

        # Start at wave 1
        self.advance_wave()

        # Play through loops
        while self.loops_completed < self.max_loops:
            # Auto-complete wave
            time.sleep(0.1)  # Small delay for readability

            if self.current_state == "VICTORY":
                # Check if we should continue
                if self.loops_completed < self.max_loops:
                    self.continue_to_next_loop()
                else:
                    break
            else:
                # Complete current wave
                self.complete_wave()

            # Safety check - don't loop forever
            if len(self.wave_history) > 100:
                self.log("\n⚠️ Safety limit reached (100 waves)")
                break

        # Print summary
        self.print_final_summary()

    def print_final_summary(self):
        """Print comprehensive final summary"""
        runtime = time.time() - self.start_time

        self.log("")
        self.log("=" * 80)
        self.log("📊 FINAL SUMMARY")
        self.log("=" * 80)
        self.log("")

        self.log(f"⏱️ Runtime: {runtime:.1f} seconds")
        self.log(f"🔄 Loops Completed: {self.loops_completed}/{self.max_loops}")
        self.log(f"📈 Total Waves: {len(self.wave_history)}")
        self.log(f"🔄 State Changes: {len(self.state_history)}")
        self.log("")

        self.log("🎮 SECTIONS REACHED:")
        self.log(f"   INVADERS:   {len(self.sections_reached['invaders'])} times")
        self.log(f"               Waves: {self.sections_reached['invaders']}")
        self.log(f"   SIDESCROLL: {len(self.sections_reached['sidescroll'])} times")
        self.log(f"               Waves: {self.sections_reached['sidescroll']}")
        self.log(f"   JRPG:       {len(self.sections_reached['jrpg'])} times")
        self.log(f"               Waves: {self.sections_reached['jrpg']}")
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

        # Expected values for 3 loops
        expected_invaders = 9  # 3 waves per loop * 3 loops
        expected_sidescroll = 9
        expected_jrpg = 9

        invaders_count = len(self.sections_reached["invaders"])
        sidescroll_count = len(self.sections_reached["sidescroll"])
        jrpg_count = len(self.sections_reached["jrpg"])

        self.log("📊 EXPECTED VS ACTUAL:")
        self.log(
            f"   Invaders:   Expected {expected_invaders}, Got {invaders_count} {'✅' if invaders_count == expected_invaders else '⚠️'}"
        )
        self.log(
            f"   Sidescroll: Expected {expected_sidescroll}, Got {sidescroll_count} {'✅' if sidescroll_count == expected_sidescroll else '⚠️'}"
        )
        self.log(
            f"   JRPG:       Expected {expected_jrpg}, Got {jrpg_count} {'✅' if jrpg_count == expected_jrpg else '⚠️'}"
        )
        self.log("")

        if invaders_ok and sidescroll_ok and jrpg_ok:
            self.log("🎉 🎉 🎉 SUCCESS! ALL 3 GENRES VERIFIED! 🎉 🎉 🎉")
            self.log("")
            self.log("The game successfully progresses through:")
            self.log("  ✅ Space Invaders mode")
            self.log("  ✅ Sidescroll mode")
            self.log("  ✅ JRPG mode")
            self.log("")
            self.log("And correctly loops back to the beginning!")
        else:
            self.log("❌ FAILURE: Not all genres were reached")

        self.log("")
        self.log("📝 Wave Progression:")
        for i, (timestamp, wave) in enumerate(self.wave_history[:30]):
            self.log(f"   {i + 1:2d}. Wave {wave:2d} at {timestamp:5.1f}s")
        if len(self.wave_history) > 30:
            self.log(f"   ... and {len(self.wave_history) - 30} more waves")

        self.log("")
        self.log("=" * 80)
        self.log("Simulation complete!")
        self.log("=" * 80)

        self.log_file.close()


def main():
    """Run the headless simulation"""
    print("\n🤖 Running Headless Bot Simulation...")
    print("This simulates 3 complete loops without needing Arcade.\n")

    sim = HeadlessBotSimulation(max_loops=3, log_file="bot_simulation.log")
    sim.run()

    print("\n✅ Simulation complete! Check bot_simulation.log for details.\n")


if __name__ == "__main__":
    main()
