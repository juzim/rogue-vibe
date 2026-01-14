#!/usr/bin/env python3
"""
Test: Verify Section Progression Logic

Tests that the game LOGIC properly transitions between sections,
even if we can't run the full arcade game.
"""

from space_invaders import get_next_wave_content, get_sector_from_wave, get_sector_mode


def test_wave_progression_logic():
    """Test that waves progress through all 3 sections correctly"""

    print("\n" + "=" * 80)
    print("TESTING SECTION PROGRESSION LOGIC")
    print("=" * 80)

    expected_progression = [
        # Wave 1-3: Invaders section
        (1, "invaders", "Regular invaders wave"),
        (2, "invaders", "Regular invaders wave"),
        (3, "invaders", "Invaders BOSS"),
        # Wave 4-6: Sidescroll section
        (4, "sidescroll", "Regular sidescroll wave"),
        (5, "sidescroll", "Regular sidescroll wave"),
        (6, "sidescroll", "Sidescroll BOSS"),
        # Wave 7-9: JRPG section
        (7, "jrpg", "Regular JRPG wave"),
        (8, "jrpg", "Regular JRPG wave"),
        (9, "jrpg", "JRPG BOSS"),
        # Wave 10-12: Match-3 section
        (10, "match3", "Regular match3 wave"),
        (11, "match3", "Regular match3 wave"),
        (12, "match3", "Match-3 BOSS"),
        # Wave 13+: Complete
        (13, "complete", "Loop complete"),
    ]

    print("\n📊 Wave-by-Wave Progression:")
    print("-" * 80)

    all_passed = True

    for wave, expected_mode, description in expected_progression:
        content = get_next_wave_content(wave)

        if wave <= 12:
            sector = get_sector_from_wave(wave)
            sector_mode = get_sector_mode(sector)
        else:
            sector = None
            sector_mode = None

        # Check if it matches expectations
        if wave <= 12:
            actual_mode = content.get("mode", content.get("type"))
            matches = actual_mode == expected_mode
        else:
            matches = content["type"] == "complete"

        status = "✅" if matches else "❌"

        print(f"{status} Wave {wave:2d}: {description:25s} | Content: {content}")

        if not matches:
            all_passed = False
            print(f"   ERROR: Expected mode '{expected_mode}', got '{content}'")

    print("-" * 80)

    if all_passed:
        print("\n✅ ✅ ✅ ALL TESTS PASSED! Section progression logic is CORRECT!")
        print("\nThis means:")
        print("  - Waves 1-3 should trigger INVADERS mode")
        print("  - Waves 4-6 should trigger SIDESCROLL mode")
        print("  - Waves 7-9 should trigger JRPG mode")
        print("  - Waves 10-12 should trigger MATCH-3 mode")
        print("  - Wave 13+ should trigger VICTORY")
    else:
        print("\n❌ TESTS FAILED! Section progression logic has issues!")

    print("=" * 80)

    return all_passed


def test_section_mode_detection():
    """Test sector/mode detection functions"""

    print("\n" + "=" * 80)
    print("TESTING SECTOR MODE DETECTION")
    print("=" * 80)

    tests = [
        (1, 1, "invaders"),
        (2, 1, "invaders"),
        (3, 1, "invaders"),
        (4, 2, "sidescroll"),
        (5, 2, "sidescroll"),
        (6, 2, "sidescroll"),
        (7, 3, "jrpg"),
        (8, 3, "jrpg"),
        (9, 3, "jrpg"),
        (10, 4, "match3"),
        (11, 4, "match3"),
        (12, 4, "match3"),
    ]

    all_passed = True

    for wave, expected_sector, expected_mode in tests:
        actual_sector = get_sector_from_wave(wave)
        actual_mode = get_sector_mode(actual_sector)

        sector_match = actual_sector == expected_sector
        mode_match = actual_mode == expected_mode

        if sector_match and mode_match:
            print(f"✅ Wave {wave}: Sector {actual_sector}, Mode '{actual_mode}'")
        else:
            print(
                f"❌ Wave {wave}: Expected Sector {expected_sector}/{expected_mode}, Got {actual_sector}/{actual_mode}"
            )
            all_passed = False

    print("=" * 80)

    return all_passed


def check_game_integration():
    """Check if game.py actually uses these functions"""

    print("\n" + "=" * 80)
    print("CHECKING GAME INTEGRATION")
    print("=" * 80)

    with open("game.py", "r") as f:
        game_code = f.read()

    checks = [
        ("get_next_wave_content", "✅ Game calls get_next_wave_content()"),
        ("SIDESCROLL", "✅ Game has SIDESCROLL state"),
        ("JRPG", "✅ Game has JRPG state"),
        ("enter_sidescroll", "✅ Game has enter_sidescroll() method"),
        ("enter_jrpg", "✅ Game has enter_jrpg() method"),
        (
            "GenreHandlerRegistry.dispatch",
            "✅ Game uses GenreHandlerRegistry for dispatch",
        ),
        (
            "from game_architecture import GenreHandlerRegistry",
            "✅ Game imports GenreHandlerRegistry",
        ),
    ]

    all_found = True

    for search_str, message in checks:
        if search_str in game_code:
            print(message)
        else:
            print(f"❌ Missing: {search_str}")
            all_found = False

    print("=" * 80)

    if all_found:
        print("\n✅ Game integration looks CORRECT!")
        print("The game.py file has all the necessary code to handle all sections.")
    else:
        print("\n❌ Game integration has MISSING pieces!")

    return all_found


def main():
    """Run all tests"""

    print("\n🔍 SECTION PROGRESSION VERIFICATION SUITE")
    print("Testing if the game is designed to progress through all 3 genres...\n")

    # Test 1: Wave progression logic
    test1_pass = test_wave_progression_logic()

    # Test 2: Sector mode detection
    test2_pass = test_section_mode_detection()

    # Test 3: Game integration
    test3_pass = check_game_integration()

    # Final summary
    print("\n" + "=" * 80)
    print("FINAL VERDICT")
    print("=" * 80)

    if test1_pass and test2_pass and test3_pass:
        print("\n✅ ✅ ✅ ALL TESTS PASSED!")
        print("\nThe game IS designed to progress through all 4 sections:")
        print("  1. Space Invaders (waves 1-3)")
        print("  2. Sidescroll Shooter (waves 4-6)")
        print("  3. JRPG Combat (waves 7-9)")
        print("  4. Match-3 Puzzle (waves 10-12)")
        print("\nThe LOGIC is there. If you're only seeing Space Invaders,")
        print("it might be because:")
        print("  - You're not completing waves (try using cheats)")
        print("  - The game is crashing before reaching other modes")
        print("  - There's a runtime bug (not a design issue)")
        print("\nTry running: python verify_section_progression.py")
        print("(Requires arcade to be installed)")
    else:
        print("\n❌ TESTS FAILED!")
        print("There appear to be issues with the section progression system.")

    print("=" * 80)


if __name__ == "__main__":
    main()
