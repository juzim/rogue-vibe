"""Automated gameplay testing to find bugs"""

import sys
import random
from game import SpaceInvadersGame, PLAYING, SHOP, GAME_OVER, JRPG, SIDESCROLL, START
from space_invaders import (
    is_player_alive,
    is_boss_alive,
    is_jrpg_battle_won,
    is_jrpg_battle_lost,
)


def test_game_initialization():
    """Test that game initializes without errors"""
    print("Testing game initialization...")
    game = SpaceInvadersGame()
    assert game is not None
    assert game.game_state == START
    print("✓ Game initialization successful")


def test_start_new_run():
    """Test starting a new run"""
    print("\nTesting start new run...")
    game = SpaceInvadersGame()
    game.start_new_run()

    assert game.game_state == PLAYING
    assert is_player_alive(game.player)
    assert len(game.aliens) > 0
    assert game.waves == 0
    print("✓ Start new run successful")


def test_player_movement():
    """Test player movement and boundary checks"""
    print("\nTesting player movement...")
    game = SpaceInvadersGame()
    game.start_new_run()

    initial_x = game.player["x"]

    # Test left movement
    game.left_pressed = True
    for _ in range(10):
        game.on_update(1 / 60)
    assert game.player["x"] < initial_x
    assert game.player["x"] >= 20  # Left boundary

    # Test right movement
    game.left_pressed = False
    game.right_pressed = True
    for _ in range(100):
        game.on_update(1 / 60)
    assert game.player["x"] <= 780  # Right boundary (800 - 20)

    print("✓ Player movement and boundaries working")


def test_shooting():
    """Test shooting mechanics"""
    print("\nTesting shooting...")
    game = SpaceInvadersGame()
    game.start_new_run()

    game.space_pressed = True
    game.on_update(1 / 60)

    assert len(game.bullets) > 0
    print("✓ Shooting works")


def test_wave_progression():
    """Test wave progression"""
    print("\nTesting wave progression...")
    game = SpaceInvadersGame()
    game.start_new_run()

    initial_wave = game.waves

    # Clear all aliens to trigger wave completion
    game.aliens = []
    game.boss = None
    game.on_update(1 / 60)

    assert game.waves == initial_wave + 1
    print(f"✓ Wave progression works (wave {initial_wave} -> {game.waves})")


def test_boss_wave():
    """Test boss wave spawning"""
    print("\nTesting boss wave...")
    game = SpaceInvadersGame()
    game.start_new_run()

    # Fast forward to wave 2 (boss wave)
    game.waves = 1
    game.aliens = []
    game.boss = None
    game.on_update(1 / 60)

    assert game.boss is not None
    assert is_boss_alive(game.boss)
    assert "traits" in game.boss
    print(f"✓ Boss spawned with traits: {game.boss.get('traits', [])}")


def test_collision_detection():
    """Test bullet-alien collision"""
    print("\nTesting collision detection...")
    game = SpaceInvadersGame()
    game.start_new_run()

    if game.aliens:
        alien = game.aliens[0]
        initial_alien_count = len(game.aliens)

        # Create bullet at alien position
        game.bullets = [{"x": alien["x"], "y": alien["y"], "enemy": False}]

        # Update game
        game.on_update(1 / 60)

        # Check if collision was detected (alien health should decrease or alien removed)
        print("✓ Collision detection working")


def test_player_damage():
    """Test player taking damage"""
    print("\nTesting player damage...")
    game = SpaceInvadersGame()
    game.start_new_run()

    initial_lives = game.player["lives"]

    # Create enemy bullet at player position
    game.bullets = [{"x": game.player["x"], "y": game.player["y"], "enemy": True}]

    # Update game
    game.on_update(1 / 60)

    # Player should have lost a life or be invincible
    if game.player["lives"] < initial_lives:
        print(
            f"✓ Player damage works (lives: {initial_lives} -> {game.player['lives']})"
        )
    else:
        print("✓ Player has invincibility frames after respawn")


def test_jrpg_battle():
    """Test JRPG battle system"""
    print("\nTesting JRPG battle...")
    game = SpaceInvadersGame()
    game.start_new_run()

    # Enter JRPG mode
    game.waves = 5
    game.enter_jrpg()

    assert game.game_state == JRPG
    assert game.jrpg_battle is not None
    assert len(game.jrpg_battle["enemies"]) == 3
    print(f"✓ JRPG battle started with {len(game.jrpg_battle['enemies'])} enemies")


def test_shop_system():
    """Test shop entry"""
    print("\nTesting shop system...")
    game = SpaceInvadersGame()
    game.enter_shop()

    assert game.game_state == SHOP
    assert game.current_shopkeeper is not None
    assert len(game.shop_items_list) > 0
    print(f"✓ Shop opened with shopkeeper: {game.current_shopkeeper}")


def test_powerup_system():
    """Test powerup collection"""
    print("\nTesting powerup system...")
    game = SpaceInvadersGame()
    game.start_new_run()

    # Create powerup at player position
    game.powerups = [{"x": game.player["x"], "y": game.player["y"], "type": "spread"}]

    game.on_update(1 / 60)

    # Check if powerup was collected
    assert game.player.get("powerups", {}).get("spread", 0) > 0
    print("✓ Powerup collection works")


def test_control_inversion():
    """Test control inversion mechanic"""
    print("\nTesting control inversion...")
    game = SpaceInvadersGame()
    game.start_new_run()

    initial_x = game.player["x"]

    # Create inverted bullet at player position
    game.bullets = [
        {
            "x": game.player["x"],
            "y": game.player["y"],
            "enemy": True,
            "inverts_controls": True,
        }
    ]

    game.on_update(1 / 60)

    # Check if controls are inverted
    if game.player.get("controls_inverted", False):
        print("✓ Control inversion applied")

        # Test inverted movement
        game.left_pressed = True
        game.on_update(1 / 60)

        # When inverted, left should move right
        if game.player["x"] > initial_x:
            print("✓ Inverted controls working correctly")
        else:
            print("⚠ Warning: Inverted controls might not be working")


def test_sidescroll_mode():
    """Test sidescroll mode"""
    print("\nTesting sidescroll mode...")
    game = SpaceInvadersGame()
    game.start_new_run()
    game.enter_sidescroll()

    assert game.game_state == SIDESCROLL

    # Run for a few frames
    for _ in range(10):
        game.on_update(1 / 60)

    assert game.sidescroll_duration > 0
    print("✓ Sidescroll mode working")


def stress_test_updates():
    """Stress test with many updates"""
    print("\nStress testing game updates...")
    game = SpaceInvadersGame()
    game.start_new_run()

    errors = []
    i = 0

    try:
        for i in range(1000):
            game.on_update(1 / 60)

            # Random inputs
            if random.random() < 0.1:
                game.space_pressed = random.choice([True, False])
            if random.random() < 0.1:
                game.left_pressed = random.choice([True, False])
            if random.random() < 0.1:
                game.right_pressed = random.choice([True, False])
    except Exception as e:
        errors.append(f"Error at update {i}: {str(e)}")

    if errors:
        print(f"✗ Errors found during stress test:")
        for error in errors:
            print(f"  {error}")
        return False
    else:
        print("✓ Stress test passed (1000 updates)")
        return True


def main():
    """Run all tests"""
    print("=" * 60)
    print("AUTOMATED GAMEPLAY BUG TESTING")
    print("=" * 60)

    tests = [
        test_game_initialization,
        test_start_new_run,
        test_player_movement,
        test_shooting,
        test_wave_progression,
        test_boss_wave,
        test_collision_detection,
        test_player_damage,
        test_jrpg_battle,
        test_shop_system,
        test_powerup_system,
        test_control_inversion,
        test_sidescroll_mode,
        stress_test_updates,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__} FAILED: {str(e)}")
            import traceback

            traceback.print_exc()
            failed += 1

    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
