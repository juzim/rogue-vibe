"""Tests for player death and victory scenarios across all game modes"""

from game import SpaceInvadersGame, PLAYING, SIDESCROLL, JRPG, GAME_OVER, VICTORY, SHOP


def test_death_resets_player_position_and_rotation():
    """Test that death resets player Y position and sprite rotation"""
    print("\n" + "=" * 70)
    print("TEST: Death resets player position and rotation")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    # Move player to different position and rotate sprite
    game.player["y"] = 300
    game.player_sprite.angle = 45

    print(f"Before death: y={game.player['y']}, angle={game.player_sprite.angle}")
    assert game.player["y"] == 300
    assert game.player_sprite.angle == 45

    # Trigger death
    game.enter_game_over()

    print(f"After death: y={game.player['y']}, angle={game.player_sprite.angle}")
    assert game.player["y"] == 50, "Player Y should reset to 50"
    assert game.player_sprite.angle == 0, "Player sprite angle should reset to 0"
    assert game.game_state == GAME_OVER

    print("✓ Player position and rotation reset correctly on death")


def test_death_in_sidescroller_resets_rotation():
    """Test that dying in sidescroller mode resets ship rotation"""
    print("\n" + "=" * 70)
    print("TEST: Death in sidescroller resets ship rotation")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.waves = 4
    game.enter_sidescroll()

    # In sidescroller, ship rotates based on vertical movement
    game.player["y"] = 400
    game.player_sprite.angle = 30  # Simulate upward rotation

    print(f"In sidescroller: y={game.player['y']}, angle={game.player_sprite.angle}")
    assert game.game_state == SIDESCROLL

    # Die in sidescroller
    game.player["lives"] = 0
    game.enter_game_over()

    print(
        f"After sidescroller death: y={game.player['y']}, angle={game.player_sprite.angle}"
    )
    assert game.player["y"] == 50, "Player Y should reset to 50"
    assert game.player_sprite.angle == 0, "Ship should be level (0 degrees)"

    print("✓ Sidescroller death correctly resets rotation")


def test_death_in_invaders_mode():
    """Test death handling in Space Invaders mode"""
    print("\n" + "=" * 70)
    print("TEST: Death in Space Invaders mode")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    initial_lives = game.player["lives"]
    print(f"Starting lives: {initial_lives}")

    # Kill player
    game.player["lives"] = 0
    game.enter_game_over()

    assert game.game_state == GAME_OVER
    assert len(game.game_over_message) > 0, "Should have death message"

    print(f"Death message: '{game.game_over_message}'")
    print("✓ Invaders death handled correctly")


def test_death_in_jrpg_mode():
    """Test death handling in JRPG mode"""
    print("\n" + "=" * 70)
    print("TEST: Death in JRPG mode")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.waves = 7
    game.enter_jrpg()

    assert game.game_state == JRPG
    assert game.jrpg_battle is not None

    # Set player to last life
    game.player["lives"] = 1

    # Lose JRPG battle by setting player HP to 0
    game.jrpg_battle["player_hp"] = 0

    # Process battle loss
    from space_invaders import is_jrpg_battle_lost

    assert is_jrpg_battle_lost(game.jrpg_battle), "Battle should be lost"

    # Run update to trigger game over (player should lose last life)
    for _ in range(10):
        game.on_update(1 / 60)
        if game.game_state == GAME_OVER:
            break

    assert game.game_state == GAME_OVER, (
        "Should enter game over after losing last life in JRPG"
    )
    print("✓ JRPG death handled correctly")


def test_victory_after_wave_9():
    """Test that completing wave 9 leads to victory"""
    print("\n" + "=" * 70)
    print("TEST: Victory after completing wave 9")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()
    game.player["lives"] = 999  # God mode

    # Manually set to wave 9 and clear it through PLAYING mode
    # This simulates natural progression
    game.waves = 9
    game.aliens = []
    game.boss = None

    # Clear wave should trigger victory
    print(f"Wave {game.waves}, clearing wave...")
    game.on_update(1 / 60)

    assert game.game_state == VICTORY, (
        f"Should enter victory state after wave 9, got {game.game_state}"
    )
    print("✓ Victory triggered correctly after wave 9")


def test_wave_completion_increments_wave():
    """Test that completing a wave increments the wave counter"""
    print("\n" + "=" * 70)
    print("TEST: Wave completion increments wave counter")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    initial_wave = game.waves
    print(f"Initial wave: {initial_wave}")

    # Clear all aliens
    game.aliens = []
    game.boss = None

    # Run update to process wave completion
    game.on_update(1 / 60)

    print(f"After clearing: {game.waves}")
    assert game.waves == initial_wave + 1, (
        f"Wave should increment from {initial_wave} to {initial_wave + 1}"
    )

    print("✓ Wave counter increments on completion")


def test_shop_entered_after_death():
    """Test that shop is accessible after death"""
    print("\n" + "=" * 70)
    print("TEST: Shop accessible after death")
    print("=" * 70)

    game = SpaceInvadersGame()
    game.start_new_run()

    # Die
    game.player["lives"] = 0
    game.enter_game_over()
    assert game.game_state == GAME_OVER

    # Enter shop from game over screen
    game.enter_shop()

    assert game.game_state == SHOP
    assert len(game.shop_items_list) > 0, "Shop should have items"
    print(f"Shop has {len(game.shop_items_list)} items available")

    print("✓ Shop accessible after death")


if __name__ == "__main__":
    test_death_resets_player_position_and_rotation()
    test_death_in_sidescroller_resets_rotation()
    test_death_in_invaders_mode()
    test_death_in_jrpg_mode()
    test_victory_after_wave_9()
    test_wave_completion_increments_wave()
    test_shop_entered_after_death()

    print("\n" + "=" * 70)
    print("✅ ALL DEATH AND VICTORY TESTS PASSED!")
    print("=" * 70)
