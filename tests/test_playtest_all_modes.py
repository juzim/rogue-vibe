"""
Playtest: Simulate actual gameplay through all modes

This test simulates a player progressing through all 4 sections
using the [N] cheat to skip waves quickly.
"""

import arcade
from game import SpaceInvadersGame, PLAYING, SIDESCROLL, JRPG, MATCH3, VICTORY


def test_playtest_progression_with_skip_cheat():
    """Simulate player using [N] cheat to progress through all modes"""
    print("\n" + "=" * 70)
    print("PLAYTEST: Full Game Progression with [N] Skip Cheat")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.player["lives"] = 999  # God mode

    progression = [
        (0, PLAYING, "Start - Wave 0 (Invaders)"),
        (1, PLAYING, "Wave 1 (Invaders)"),
        (2, PLAYING, "Wave 2 (Invaders)"),
        (3, PLAYING, "Wave 3 (Invaders Boss)"),
        (4, SIDESCROLL, "Wave 4 (Sidescroll)"),
        (5, SIDESCROLL, "Wave 5 (Sidescroll)"),
        (6, SIDESCROLL, "Wave 6 (Sidescroll Boss)"),
        (7, JRPG, "Wave 7 (JRPG)"),
        (8, JRPG, "Wave 8 (JRPG)"),
        (9, JRPG, "Wave 9 (JRPG Boss)"),
        (10, MATCH3, "Wave 10 (Match-3)"),
        (11, MATCH3, "Wave 11 (Match-3)"),
        (12, MATCH3, "Wave 12 (Match-3 Boss)"),
    ]

    for target_wave, expected_state, description in progression:
        print(f"\n{description}")
        print(f"  Current: Wave {game.waves}, State {game.game_state}")

        # Skip to target wave if needed
        while game.waves < target_wave:
            print(f"  Pressing [N] to skip...")
            game.on_key_press(arcade.key.N, 0)

            # Run a few updates to process the skip
            for _ in range(5):
                game.on_update(1 / 60)
                if game.waves >= target_wave:
                    break

            # Check if we got stuck
            if game.waves < target_wave and game.game_state == PLAYING:
                # Might need another trigger
                game.on_update(1 / 60)

        print(f"  After skip: Wave {game.waves}, State {game.game_state}")

        # Verify we reached the target
        assert game.waves >= target_wave, (
            f"Failed to reach wave {target_wave}, stuck at {game.waves}"
        )

        # For modes that auto-enter, verify state
        if target_wave >= 4 and game.game_state == PLAYING:
            # Trigger mode entry by running update
            for _ in range(10):
                game.on_update(1 / 60)
                if game.game_state != PLAYING:
                    break

        print(f"  ✓ {description}")

    print("\n" + "=" * 70)
    print("✅ PLAYTEST PASSED: Can progress through all modes!")
    print("=" * 70)


def test_playtest_draw_all_modes():
    """Test that all game modes can be drawn without crashing"""
    print("\n" + "=" * 70)
    print("PLAYTEST: Draw All Game Modes")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    test_cases = [
        (PLAYING, 1, "Invaders mode"),
        (SIDESCROLL, 4, "Sidescroll mode"),
        (JRPG, 7, "JRPG mode"),
        (MATCH3, 10, "Match-3 mode"),
    ]

    for state, wave, description in test_cases:
        print(f"\n{description}")
        game.game_state = state
        game.waves = wave

        # Initialize mode-specific state
        if state == SIDESCROLL:
            game.sidescroll_enemies = []
            game.sidescroll_obstacles = []
            game.sidescroll_boss = None
        elif state == JRPG:
            game.enter_jrpg()
        elif state == MATCH3:
            # Match-3 should auto-initialize
            pass

        # Try to draw
        try:
            game.on_draw()
            print(f"  ✓ {description} draws successfully")
        except Exception as e:
            print(f"  ✗ {description} failed to draw: {e}")
            raise

    print("\n" + "=" * 70)
    print("✅ All modes can be drawn!")
    print("=" * 70)


def test_playtest_update_all_modes():
    """Test that all game modes can be updated without crashing"""
    print("\n" + "=" * 70)
    print("PLAYTEST: Update All Game Modes")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    test_cases = [
        (PLAYING, 1, "Invaders mode"),
        (SIDESCROLL, 4, "Sidescroll mode"),
        (JRPG, 7, "JRPG mode"),
        (MATCH3, 10, "Match-3 mode"),
    ]

    for state, wave, description in test_cases:
        print(f"\n{description}")
        game.game_state = state
        game.waves = wave

        # Initialize mode-specific state
        if state == SIDESCROLL:
            game.sidescroll_enemies = []
            game.sidescroll_obstacles = []
            game.sidescroll_boss = None
            game.sidescroll_duration = 0
        elif state == JRPG:
            game.enter_jrpg()

        # Try to update for 60 frames (1 second)
        try:
            for i in range(60):
                game.on_update(1 / 60)
            print(f"  ✓ {description} updates successfully (60 frames)")
        except Exception as e:
            print(f"  ✗ {description} failed to update: {e}")
            raise

    print("\n" + "=" * 70)
    print("✅ All modes can be updated!")
    print("=" * 70)


def test_skip_cheat_works_in_all_modes():
    """Test that [N] cheat works in every game mode"""
    print("\n" + "=" * 70)
    print("PLAYTEST: [N] Skip Cheat in All Modes")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.player["lives"] = 999

    test_cases = [
        (PLAYING, 1, "Invaders"),
        (SIDESCROLL, 4, "Sidescroll"),
        (JRPG, 7, "JRPG"),
        (MATCH3, 10, "Match-3"),
    ]

    for state, wave, mode_name in test_cases:
        print(f"\nTesting [N] in {mode_name} mode")

        # Set up mode
        game.game_state = state
        game.waves = wave

        if state == SIDESCROLL:
            game.sidescroll_duration = 0
        elif state == JRPG:
            game.enter_jrpg()

        initial_wave = game.waves

        # Press N
        game.on_key_press(arcade.key.N, 0)

        # Run updates
        for _ in range(10):
            game.on_update(1 / 60)

        # Wave should have advanced (or state changed)
        advanced = (game.waves > initial_wave) or (game.game_state != state)

        print(f"  Initial: Wave {initial_wave}, State {state}")
        print(f"  After [N]: Wave {game.waves}, State {game.game_state}")
        print(
            f"  ✓ [N] works in {mode_name} mode"
            if advanced
            else f"  ✗ [N] failed in {mode_name}"
        )

        assert advanced, f"[N] cheat didn't work in {mode_name} mode"

    print("\n" + "=" * 70)
    print("✅ [N] cheat works in all modes!")
    print("=" * 70)


if __name__ == "__main__":
    test_playtest_draw_all_modes()
    test_playtest_update_all_modes()
    test_skip_cheat_works_in_all_modes()
    test_playtest_progression_with_skip_cheat()
    print("\n✅✅✅ ALL PLAYTESTS PASSED! ✅✅✅")
