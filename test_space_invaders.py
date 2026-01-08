import pytest
from space_invaders import create_player_ship, move_player_left


class TestPlayerShip:
    """Test suite for Player Ship functionality"""

    def test_should_create_player_ship_at_starting_position(self):
        player = create_player_ship()
        assert player is not None
        assert player["x"] == 400
        assert player["y"] == 50

    def test_should_move_player_ship_left(self):
        from space_invaders import move_player_left

        player = create_player_ship()
        moved_player = move_player_left(player)
        assert moved_player["x"] == 395
        assert moved_player["y"] == 50

    def test_should_move_player_ship_right(self):
        from space_invaders import move_player_right

        player = create_player_ship()
        moved_player = move_player_right(player)
        assert moved_player["x"] == 405
        assert moved_player["y"] == 50


class TestBullet:
    """Test suite for Bullet functionality"""

    def test_should_create_bullet_at_player_position(self):
        from space_invaders import create_bullet

        player = create_player_ship()
        bullet = create_bullet(player)
        assert bullet["x"] == 400
        assert bullet["y"] == 50

    def test_should_move_bullet_up(self):
        from space_invaders import move_bullet

        bullet = {"x": 400, "y": 100}
        moved_bullet = move_bullet(bullet)
        assert moved_bullet["x"] == 400
        assert moved_bullet["y"] == 110


class TestAlien:
    """Test suite for Alien functionality"""

    def test_should_create_alien_grid(self):
        from space_invaders import create_alien_grid

        aliens = create_alien_grid()
        assert len(aliens) > 0
        assert aliens[0]["x"] is not None
        assert aliens[0]["y"] is not None

    def test_should_move_aliens_right(self):
        from space_invaders import move_aliens_right

        aliens = [{"x": 100, "y": 500}]
        moved_aliens = move_aliens_right(aliens)
        assert moved_aliens[0]["x"] == 105
        assert moved_aliens[0]["y"] == 500

    def test_should_move_aliens_left(self):
        from space_invaders import move_aliens_left

        aliens = [{"x": 100, "y": 500}]
        moved_aliens = move_aliens_left(aliens)
        assert moved_aliens[0]["x"] == 95
        assert moved_aliens[0]["y"] == 500

    def test_should_move_aliens_down(self):
        from space_invaders import move_aliens_down

        aliens = [{"x": 100, "y": 500}]
        moved_aliens = move_aliens_down(aliens)
        assert moved_aliens[0]["x"] == 100
        assert moved_aliens[0]["y"] == 480


class TestCollision:
    """Test suite for Collision detection"""

    def test_should_detect_bullet_hit_alien(self):
        from space_invaders import check_collision

        bullet = {"x": 100, "y": 500}
        alien = {"x": 100, "y": 500}
        assert check_collision(bullet, alien) is True

    def test_should_not_detect_collision_when_far_apart(self):
        from space_invaders import check_collision

        bullet = {"x": 100, "y": 100}
        alien = {"x": 200, "y": 200}
        assert check_collision(bullet, alien) is False


class TestScore:
    """Test suite for Scoring system"""

    def test_should_create_initial_score(self):
        from space_invaders import create_score

        score = create_score()
        assert score == 0

    def test_should_increase_score(self):
        from space_invaders import increase_score

        score = 0
        new_score = increase_score(score, 10)
        assert new_score == 10


class TestBoss:
    """Test suite for Boss functionality"""

    def test_should_create_boss(self):
        from space_invaders import create_boss

        boss = create_boss()
        assert boss["x"] is not None
        assert boss["y"] is not None
        assert boss["health"] > 0

    def test_should_damage_boss(self):
        from space_invaders import damage_boss

        boss = {"x": 400, "y": 500, "health": 10}
        damaged_boss = damage_boss(boss, 3)
        assert damaged_boss["health"] == 7

    def test_should_know_if_boss_is_alive(self):
        from space_invaders import is_boss_alive

        alive_boss = {"health": 5}
        dead_boss = {"health": 0}
        assert is_boss_alive(alive_boss) is True
        assert is_boss_alive(dead_boss) is False

    def test_should_assign_random_traits_to_boss(self):
        from space_invaders import assign_boss_traits, create_boss

        boss = create_boss()
        boss_with_traits = assign_boss_traits(boss)
        assert "traits" in boss_with_traits
        assert len(boss_with_traits["traits"]) == 3

    def test_should_get_available_boss_traits(self):
        from space_invaders import get_boss_trait_pool

        traits = get_boss_trait_pool()
        assert len(traits) >= 10


class TestPowerup:
    """Test suite for Powerup system"""

    def test_should_create_powerup_at_position(self):
        from space_invaders import create_powerup

        powerup = create_powerup(100, 200, "speed")
        assert powerup["x"] == 100
        assert powerup["y"] == 200
        assert powerup["type"] == "speed"

    def test_should_move_powerup_down(self):
        from space_invaders import move_powerup

        powerup = {"x": 100, "y": 200, "type": "speed"}
        moved = move_powerup(powerup)
        assert moved["y"] < 200

    def test_should_randomly_drop_powerup(self):
        from space_invaders import should_drop_powerup

        # Test that it returns boolean
        result = should_drop_powerup()
        assert isinstance(result, bool)

    def test_should_apply_powerup_to_player(self):
        from space_invaders import apply_powerup

        player = {"powerups": {}}
        powerup = {"type": "spread"}
        updated_player = apply_powerup(player, powerup)
        assert "spread" in updated_player["powerups"]
        assert updated_player["powerups"]["spread"] == 1

        # Apply same powerup again - should stack
        updated_player = apply_powerup(updated_player, powerup)
        assert updated_player["powerups"]["spread"] == 2


class TestWaveSystem:
    """Test suite for Wave system"""

    def test_should_create_wave_counter(self):
        from space_invaders import create_wave_counter

        waves = create_wave_counter()
        assert waves == 0

    def test_should_increment_wave(self):
        from space_invaders import increment_wave

        waves = 2
        new_waves = increment_wave(waves)
        assert new_waves == 3

    def test_should_know_if_boss_wave(self):
        from space_invaders import is_boss_wave

        assert is_boss_wave(2) is True
        assert is_boss_wave(4) is True
        assert is_boss_wave(1) is False
        assert is_boss_wave(3) is False


class TestCoins:
    """Test suite for Coin system"""

    def test_should_create_coin(self):
        from space_invaders import create_coin

        coin = create_coin(100, 200)
        assert coin["x"] == 100
        assert coin["y"] == 200
        assert coin["type"] == "coin"

    def test_should_collect_coin(self):
        from space_invaders import collect_coin

        player = {"coins": 0}
        updated_player = collect_coin(player)
        assert updated_player["coins"] == 1

        # Collect another
        updated_player = collect_coin(updated_player)
        assert updated_player["coins"] == 2

    def test_should_know_when_all_powerups_maxed(self):
        from space_invaders import are_all_powerups_maxed

        # Not maxed
        player = {"powerups": {"count": 3, "spread": 2, "speed": 3}}
        assert are_all_powerups_maxed(player) is False

        # All maxed
        player_maxed = {"powerups": {"count": 3, "spread": 3, "speed": 3}}
        assert are_all_powerups_maxed(player_maxed) is True

    def test_should_cap_powerups_at_level_3(self):
        from space_invaders import apply_powerup

        player = {"powerups": {"spread": 2}}
        powerup = {"type": "spread"}

        # Level 2 -> 3
        player = apply_powerup(player, powerup)
        assert player["powerups"]["spread"] == 3

        # Level 3 -> still 3 (capped)
        player = apply_powerup(player, powerup)
        assert player["powerups"]["spread"] == 3


class TestAlienHealth:
    """Test suite for Alien health system"""

    def test_should_create_aliens_with_health_based_on_wave(self):
        from space_invaders import create_alien_grid

        # Wave 1: health = 1
        aliens_w1 = create_alien_grid(1)
        assert aliens_w1[0]["health"] == 1

        # Wave 2: health = 2
        aliens_w2 = create_alien_grid(2)
        assert aliens_w2[0]["health"] == 2

        # Wave 3: health = 4 (exponential)
        aliens_w3 = create_alien_grid(3)
        assert aliens_w3[0]["health"] == 4

        # Wave 4: health = 8
        aliens_w4 = create_alien_grid(4)
        assert aliens_w4[0]["health"] == 8

    def test_should_alien_shoot_returns_boolean(self):
        from space_invaders import should_alien_shoot

        # Test that it returns a boolean
        alien = {"type": "basic"}
        result = should_alien_shoot(alien, 1)
        assert isinstance(result, bool)

    def test_should_create_aliens_with_types(self):
        from space_invaders import create_alien_grid

        # Aliens should have different types
        aliens = create_alien_grid(1)
        assert "type" in aliens[0]
        assert aliens[0]["type"] in ["basic", "shooter", "tank"]

    def test_should_get_alien_shooting_chance_by_type(self):
        from space_invaders import get_alien_shoot_chance

        # Different types have different shooting chances
        basic_alien = {"type": "basic"}
        shooter_alien = {"type": "shooter"}
        tank_alien = {"type": "tank"}

        # Shooter should have higher chance than basic
        assert get_alien_shoot_chance(shooter_alien, 1) > get_alien_shoot_chance(
            basic_alien, 1
        )

        # Tank should have lower chance than basic
        assert get_alien_shoot_chance(tank_alien, 1) < get_alien_shoot_chance(
            basic_alien, 1
        )

    def test_should_get_alien_health_by_type(self):
        from space_invaders import get_alien_base_health

        # Tank has more health
        assert get_alien_base_health("tank") > get_alien_base_health("basic")
        assert get_alien_base_health("tank") > get_alien_base_health("shooter")
