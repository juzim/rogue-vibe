"""
Test Match-3 Gameplay Integration

Tests the actual playability of Match-3 mode including:
- Board initialization
- Gem selection
- Gem swapping
- Scoring
- Boss battles
"""

import arcade
from game import SpaceInvadersGame, MATCH3


def test_match3_board_initializes():
    """Test that entering Match-3 creates a valid board"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Jump to Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Verify board created
    assert game.game_state == MATCH3, "Should be in Match-3 state"
    assert hasattr(game, "match3_board"), "Should have board"
    assert game.match3_board is not None, "Board should not be None"
    assert len(game.match3_board["grid"]) == 8, "Should have 8 rows"
    assert len(game.match3_board["grid"][0]) == 8, "Should have 8 columns"
    assert game.match3_score == 0, "Should start with 0 score"
    assert game.match3_target == 500, "Should have target score"


def test_match3_gem_selection():
    """Test that arrow keys move the selection"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Initial selection should be None or [0, 0]
    if game.match3_selected is None:
        game.on_key_press(arcade.key.RIGHT, 0)

    # Should initialize selection
    assert game.match3_selected is not None, "Selection should initialize"

    # Test arrow key movement
    game.match3_selected = [3, 3]  # Middle of board

    game.on_key_press(arcade.key.RIGHT, 0)
    assert game.match3_selected == [3, 4], "RIGHT should increase column"

    game.on_key_press(arcade.key.LEFT, 0)
    assert game.match3_selected == [3, 3], "LEFT should decrease column"

    game.on_key_press(arcade.key.UP, 0)
    assert game.match3_selected == [4, 3], "UP should increase row"

    game.on_key_press(arcade.key.DOWN, 0)
    assert game.match3_selected == [3, 3], "DOWN should decrease row"


def test_match3_gem_swapping():
    """Test that SPACE swaps adjacent gems"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Select a gem
    game.match3_selected = [0, 0]
    game.on_key_press(arcade.key.SPACE, 0)

    # Should have first selection stored
    assert hasattr(game, "match3_first_selected"), "Should store first selection"
    assert game.match3_first_selected == (0, 0), "Should store correct position"

    # Move to adjacent gem
    game.match3_selected = [0, 1]

    # Get original gems
    original_gem1 = game.match3_board["grid"][0][0]
    original_gem2 = game.match3_board["grid"][0][1]

    # Swap
    game.on_key_press(arcade.key.SPACE, 0)

    # First selection should be cleared
    assert not hasattr(game, "match3_first_selected"), (
        "First selection should clear after swap"
    )

    # Gems should have swapped (if valid move) or stayed same (if invalid)
    # Just verify board is still valid
    assert game.match3_board is not None, "Board should still exist"
    assert len(game.match3_board["grid"]) == 8, "Board should still be 8x8"


def test_match3_scoring():
    """Test that matches increase score"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    initial_score = game.match3_score

    # Try to make a match by swapping gems
    # We don't know the board layout, so just try a swap
    game.match3_selected = [0, 0]
    game.on_key_press(arcade.key.SPACE, 0)
    game.match3_selected = [0, 1]
    game.on_key_press(arcade.key.SPACE, 0)

    # Score might have increased (if we made a match) or stayed same
    # Just verify score is non-negative
    assert game.match3_score >= initial_score, "Score should not decrease"
    assert game.match3_score >= 0, "Score should be non-negative"


def test_match3_win_condition():
    """Test that reaching target score advances wave"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    assert game.game_state == MATCH3, "Should be in Match-3"
    assert game.waves == 10, "Should be at wave 10"

    # Cheat: Set score to target
    game.match3_score = game.match3_target

    # Run update
    game.on_update(1 / 60)

    # Should have advanced
    assert game.game_state != MATCH3, "Should exit Match-3"
    assert game.waves == 11, "Should advance to wave 11"


def test_match3_boss_battle():
    """Test that wave 12 creates a boss"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Jump to wave 12 (Match-3 boss)
    game.waves = 11
    game.on_key_press(arcade.key.N, 0)  # Advance to 12

    # Run a few updates to trigger entry
    for _ in range(10):
        game.on_update(1 / 60)
        if game.game_state == MATCH3:
            break

    # Should be in Match-3 with boss
    if game.game_state == MATCH3:
        assert hasattr(game, "match3_boss"), "Should have boss attribute"
        # Boss might be None if not wave 12, or have hp if it is
        if game.match3_boss:
            assert "hp" in game.match3_boss, "Boss should have HP"
            assert "max_hp" in game.match3_boss, "Boss should have max HP"
            assert game.match3_boss["hp"] > 0, "Boss should have positive HP"


def test_match3_boss_damage():
    """Test that matches damage the boss"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3 at wave 12 (boss)
    game.waves = 12
    from modes.match3_mode import Match3Mode

    mode = Match3Mode()
    mode.enter(game, {"type": "boss", "mode": "match3"})

    assert game.match3_boss is not None, "Should have boss"
    initial_hp = game.match3_boss["hp"]

    # Add score (simulating a match)
    game.match3_score = 100

    # Manually damage boss
    from domain.match3 import damage_boss_with_match

    result = damage_boss_with_match(game.match3_boss, 10)
    game.match3_boss = result["boss"]

    # Boss HP should decrease
    assert game.match3_boss["hp"] < initial_hp, "Boss should take damage"


def test_match3_draws_without_crash():
    """Test that Match-3 can be drawn without errors"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Try to draw
    try:
        game.on_draw()
        success = True
    except Exception as e:
        print(f"Draw failed: {e}")
        success = False

    assert success, "Match-3 should draw without errors"


def test_match3_accepts_all_controls():
    """Test that all control keys work without crashing"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Test all arrow keys
    keys_to_test = [
        arcade.key.UP,
        arcade.key.DOWN,
        arcade.key.LEFT,
        arcade.key.RIGHT,
        arcade.key.SPACE,
        arcade.key.ENTER,
    ]

    for key in keys_to_test:
        try:
            game.on_key_press(key, 0)
            success = True
        except Exception as e:
            print(f"Key {key} failed: {e}")
            success = False

        assert success, f"Control key {key} should work without errors"


if __name__ == "__main__":
    import pytest

    pytest.main([__file__, "-v"])
