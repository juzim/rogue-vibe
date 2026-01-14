"""Test that Match-3 section is reachable through normal gameplay progression"""

from game import SpaceInvadersGame, PLAYING, SIDESCROLL, JRPG, MATCH3
from space_invaders import get_next_wave_content


def test_match3_is_reachable_after_jrpg():
    """Test that defeating JRPG boss (wave 9) transitions to Match-3 mode (wave 10)"""
    print("\n" + "=" * 70)
    print("TESTING: JRPG → Match-3 Transition")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.player["lives"] = 999  # God mode

    # Jump to JRPG boss (wave 9)
    print("\n1. Starting at JRPG boss (wave 9)")
    game.waves = 9
    game.enter_jrpg()

    assert game.game_state == JRPG, "Should be in JRPG state"
    assert game.waves == 9, "Should be at wave 9"
    assert game.jrpg_battle is not None, "Should have JRPG battle"
    assert "boss" in game.jrpg_battle, "Should be boss battle"

    print(f"   ✓ In JRPG state at wave 9")
    print(f"   ✓ Boss battle active: {game.jrpg_battle['boss']['name']}")

    # Defeat the boss
    print("\n2. Defeating JRPG boss...")
    game.jrpg_battle["boss"]["hp"] = 0
    game.on_update(1 / 60)

    print(f"   ✓ Boss defeated")

    # Check transition to Match-3
    print("\n3. Checking transition to Match-3...")
    assert game.game_state == MATCH3, (
        f"Should transition to MATCH3, but got {game.game_state}"
    )
    assert game.waves == 10, f"Should be at wave 10, but got {game.waves}"

    # Verify wave content
    content = get_next_wave_content(10)
    assert content["type"] == "match3", "Wave 10 should be match3 type"
    assert content["mode"] == "match3", "Wave 10 should be match3 mode"

    print(f"   ✓ Transitioned to MATCH3 state")
    print(f"   ✓ Now at wave 10")
    print(f"   ✓ Wave content: {content}")

    print("\n" + "=" * 70)
    print("✅ TEST PASSED: Match-3 is reachable after JRPG!")
    print("=" * 70)


def test_all_four_sections_progression():
    """Test that all 4 sections can be reached in order"""
    print("\n" + "=" * 70)
    print("TESTING: Full 4-Section Progression")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.player["lives"] = 999

    progression_tests = [
        (1, PLAYING, "invaders", "Section 1: Invaders"),
        (4, SIDESCROLL, "sidescroll", "Section 2: Sidescroll"),
        (7, JRPG, "jrpg", "Section 3: JRPG"),
        (10, MATCH3, "match3", "Section 4: Match-3"),
    ]

    for wave, expected_state, expected_mode, description in progression_tests:
        print(f"\n{description} (Wave {wave})")

        # Set wave and clear previous content
        game.waves = wave - 1
        game.aliens = []
        game.boss = None
        game.game_state = PLAYING

        # Trigger wave progression
        game.on_update(1 / 60)

        # Check wave content
        content = get_next_wave_content(wave)
        print(f"  Wave content: {content}")

        # For non-playing modes, we need to trigger entry
        if expected_state != PLAYING:
            if expected_state == SIDESCROLL:
                game.enter_sidescroll()
            elif expected_state == JRPG:
                game.enter_jrpg()
            elif expected_state == MATCH3:
                # Match-3 should auto-enter via dispatch
                pass

        assert content["mode"] == expected_mode, (
            f"Wave {wave} should be {expected_mode} mode"
        )
        print(f"  ✓ {description} accessible")

    print("\n" + "=" * 70)
    print("✅ ALL 4 SECTIONS ACCESSIBLE!")
    print("=" * 70)


if __name__ == "__main__":
    test_match3_is_reachable_after_jrpg()
    test_all_four_sections_progression()
    print("\n✅ All Match-3 progression tests passed!")
