"""
Test ESC Key Functionality

Verifies that ESC key works consistently across all game modes.
"""

import arcade
from game import SpaceInvadersGame, PLAYING, SIDESCROLL, JRPG, MATCH3, START, SHOP


def test_esc_quits_from_playing_mode():
    """Test that ESC quits from PLAYING mode"""
    game = SpaceInvadersGame()
    game.start_new_run()

    assert game.game_state == PLAYING, "Should be in PLAYING mode"

    # Mock the close method to check if it's called
    close_called = []
    original_close = game.close
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() in PLAYING mode"


def test_esc_quits_from_sidescroll_mode():
    """Test that ESC quits from SIDESCROLL mode"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter sidescroll
    game.on_key_press(arcade.key.S, 0)
    assert game.game_state == SIDESCROLL, "Should be in SIDESCROLL mode"

    # Mock close
    close_called = []
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() in SIDESCROLL mode"


def test_esc_quits_from_jrpg_mode():
    """Test that ESC quits from JRPG mode"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter JRPG
    game.on_key_press(arcade.key.J, 0)
    assert game.game_state == JRPG, "Should be in JRPG mode"

    # Mock close
    close_called = []
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() in JRPG mode"


def test_esc_quits_from_match3_mode():
    """Test that ESC quits from MATCH3 mode"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)
    assert game.game_state == MATCH3, "Should be in MATCH3 mode"

    # Mock close
    close_called = []
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() in MATCH3 mode"


def test_esc_cancels_match3_selection():
    """Test that ESC cancels gem selection in Match-3"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter Match-3
    game.on_key_press(arcade.key.M, 0)
    game.on_update(1 / 60)

    # Select first gem
    game.match3_selected = [0, 0]
    game.on_key_press(arcade.key.SPACE, 0)

    # Should have first selection
    assert hasattr(game, "match3_first_selected"), "Should have first selection"

    # Press ESC to cancel
    close_called = []
    game.close = lambda: close_called.append(True)
    game.on_key_press(arcade.key.ESCAPE, 0)

    # First selection should be cancelled (NOT quit game)
    assert not hasattr(game, "match3_first_selected"), "ESC should cancel selection"
    assert len(close_called) == 0, "ESC should NOT quit when canceling selection"


def test_esc_works_from_start_screen():
    """Test that ESC quits from START screen"""
    game = SpaceInvadersGame()
    # Don't call start_new_run - stay on START screen

    assert game.game_state == START, "Should be on START screen"

    # Mock close
    close_called = []
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() from START screen"


def test_esc_works_from_shop():
    """Test that ESC exits shop"""
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter shop
    game.enter_shop()
    assert game.game_state == SHOP, "Should be in SHOP"

    # Mock close
    close_called = []
    game.close = lambda: close_called.append(True)

    # Press ESC
    game.on_key_press(arcade.key.ESCAPE, 0)

    # Should have called close
    assert len(close_called) > 0, "ESC should call close() from SHOP"


def test_all_gameplay_modes_have_esc():
    """Integration test - verify ESC works in all gameplay modes"""
    game = SpaceInvadersGame()
    game.start_new_run()

    modes_to_test = [
        (PLAYING, "Start game", None),
        (SIDESCROLL, "Sidescroll", arcade.key.S),
        (JRPG, "JRPG", arcade.key.J),
        (MATCH3, "Match-3", arcade.key.M),
    ]

    for expected_state, mode_name, cheat_key in modes_to_test:
        # Reset game
        game = SpaceInvadersGame()
        game.start_new_run()

        # Enter mode if needed
        if cheat_key:
            game.on_key_press(cheat_key, 0)
            if expected_state == MATCH3:
                game.on_update(1 / 60)

        # Verify state
        assert game.game_state == expected_state, f"Should be in {mode_name} mode"

        # Mock close
        close_called = []
        game.close = lambda: close_called.append(True)

        # Press ESC
        game.on_key_press(arcade.key.ESCAPE, 0)

        # Should have called close
        assert len(close_called) > 0, f"ESC should work in {mode_name} mode"

        print(f"✅ ESC works in {mode_name} mode")

    print("✅✅ ESC key works consistently across ALL modes!")


if __name__ == "__main__":
    import pytest

    pytest.main([__file__, "-v", "-s"])
