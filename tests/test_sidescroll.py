#!/usr/bin/env python
"""
Test script to analyze sidescroll mode gameplay
Press [S] after starting to jump to sidescroll
"""

import arcade
from game import SpaceInvadersGame


class SidescrollTestGame(SpaceInvadersGame):
    def __init__(self):
        super().__init__()
        self.sidescroll_analysis = {
            "enemies_spawned": 0,
            "enemies_killed": 0,
            "bullets_fired": 0,
            "player_movements": {"left": 0, "right": 0, "up": 0, "down": 0},
            "time_in_mode": 0,
        }

    def enter_sidescroll(self):
        super().enter_sidescroll()
        print("\n" + "=" * 60)
        print("🎮 SIDESCROLL MODE STARTED")
        print("=" * 60)
        print("Controls:")
        print("  Arrow Keys: Move in all directions")
        print("  Space: Shoot")
        print("  ESC: Quit")
        print("=" * 60 + "\n")

    def update_sidescroll(self):
        # Track stats
        old_enemies = len(self.sidescroll_enemies)
        old_bullets = len(self.bullets)

        super().update_sidescroll()

        # Count spawns
        new_enemies = len(self.sidescroll_enemies)
        if new_enemies > old_enemies:
            self.sidescroll_analysis["enemies_spawned"] += new_enemies - old_enemies

        # Count kills
        if new_enemies < old_enemies:
            self.sidescroll_analysis["enemies_killed"] += old_enemies - new_enemies

        # Count bullets
        new_bullets = len(self.bullets)
        if new_bullets > old_bullets:
            self.sidescroll_analysis["bullets_fired"] += new_bullets - old_bullets

        self.sidescroll_analysis["time_in_mode"] = self.sidescroll_duration

        # Print analysis every 2 seconds
        if self.sidescroll_duration % 120 == 0 and self.sidescroll_duration > 0:
            self.print_analysis()

    def on_key_press(self, symbol, modifiers):
        # Track movement keys for analysis
        if self.game_state == "sidescroll":
            if symbol == arcade.key.LEFT:
                self.sidescroll_analysis["player_movements"]["left"] += 1
            elif symbol == arcade.key.RIGHT:
                self.sidescroll_analysis["player_movements"]["right"] += 1
            elif symbol == arcade.key.UP:
                self.sidescroll_analysis["player_movements"]["up"] += 1
            elif symbol == arcade.key.DOWN:
                self.sidescroll_analysis["player_movements"]["down"] += 1

        super().on_key_press(symbol, modifiers)

    def print_analysis(self):
        print(f"\n📊 SIDESCROLL ANALYSIS (at {self.sidescroll_duration // 60}s):")
        print(f"  Enemies Spawned: {self.sidescroll_analysis['enemies_spawned']}")
        print(f"  Enemies Killed: {self.sidescroll_analysis['enemies_killed']}")
        print(f"  Bullets Fired: {self.sidescroll_analysis['bullets_fired']}")
        print(f"  Current Enemies: {len(self.sidescroll_enemies)}")
        print(f"  Score: {self.score}")

    def on_update(self, delta_time):
        super().on_update(delta_time)

        # Print final analysis when exiting sidescroll
        if (
            hasattr(self, "_was_sidescroll")
            and self._was_sidescroll
            and self.game_state != "sidescroll"
        ):
            print("\n" + "=" * 60)
            print("🏁 SIDESCROLL MODE ENDED - FINAL ANALYSIS")
            print("=" * 60)
            print(
                f"Total Time: {self.sidescroll_analysis['time_in_mode'] // 60} seconds"
            )
            print(f"Enemies Spawned: {self.sidescroll_analysis['enemies_spawned']}")
            print(f"Enemies Killed: {self.sidescroll_analysis['enemies_killed']}")
            print(
                f"Kill Rate: {self.sidescroll_analysis['enemies_killed']}/{self.sidescroll_analysis['enemies_spawned']} ({100 * self.sidescroll_analysis['enemies_killed'] // max(1, self.sidescroll_analysis['enemies_spawned'])}%)"
            )
            print(f"Bullets Fired: {self.sidescroll_analysis['bullets_fired']}")
            print(
                f"Accuracy: {100 * self.sidescroll_analysis['enemies_killed'] // max(1, self.sidescroll_analysis['bullets_fired'])}%"
            )
            print(f"Player Movements: {self.sidescroll_analysis['player_movements']}")
            print("=" * 60 + "\n")

            # Analysis
            print("🔍 GAMEPLAY ANALYSIS:")
            if self.sidescroll_analysis["bullets_fired"] < 50:
                print("  ⚠️  LOW ENGAGEMENT: Very few bullets fired")
            if self.sidescroll_analysis["enemies_killed"] < 5:
                print("  ⚠️  LOW CHALLENGE: Very few enemies killed")
            if len(self.sidescroll_enemies) > 15:
                print("  ⚠️  DIFFICULTY SPIKE: Too many enemies on screen")

            movements = self.sidescroll_analysis["player_movements"]
            if movements["up"] + movements["down"] < 10:
                print("  ⚠️  NO VERTICAL MOVEMENT: Player not using full movement range")

            print()
            self._was_sidescroll = False

        # Track when in sidescroll
        if self.game_state == "sidescroll":
            self._was_sidescroll = True


if __name__ == "__main__":
    window = SidescrollTestGame()
    print("\n🎮 SIDESCROLL TEST MODE")
    print("Press ENTER to start, then press [S] to jump to sidescroll")
    print("Or start a new run and play until wave 3\n")
    arcade.run()
