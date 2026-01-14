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

    def test_should_create_coin_at_position(self):
        from space_invaders import create_coin

        coin = create_coin(100, 200)
        assert coin["x"] == 100
        assert coin["y"] == 200
        assert coin["type"] == "coin"

    def test_should_move_coin_down(self):
        from space_invaders import move_coin

        coin = {"x": 100, "y": 200, "type": "coin"}
        moved = move_coin(coin)
        assert moved["y"] < 200

    def test_should_always_drop_coin(self):
        from space_invaders import should_drop_coin

        # Coins always drop (100% rate)
        result = should_drop_coin()
        assert result == True

    def test_should_collect_coin_and_increment_count(self):
        from space_invaders import collect_coin

        player = {"coins": 5}
        updated_player = collect_coin(player)
        assert updated_player["coins"] == 6

        # Collect another coin
        updated_player = collect_coin(updated_player)
        assert updated_player["coins"] == 7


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

        # New structure: bosses on waves 3, 6, 9
        assert is_boss_wave(3) is True
        assert is_boss_wave(6) is True
        assert is_boss_wave(9) is True
        assert is_boss_wave(1) is False
        assert is_boss_wave(2) is False
        assert is_boss_wave(4) is False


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

    def test_should_collect_multiple_coins(self):
        from space_invaders import collect_coin

        # Start with 0 coins
        player = {"coins": 0}

        # Collect 10 coins
        for _ in range(10):
            player = collect_coin(player)

        assert player["coins"] == 10

    def test_coins_from_new_player(self):
        from space_invaders import collect_coin

        # Player without coins key
        player = {}
        player = collect_coin(player)

        assert player["coins"] == 1


class TestAlienHealth:
    """Test suite for Alien health system"""

    def test_should_create_aliens_with_health_based_on_wave(self):
        from space_invaders import create_alien_grid

        # Wave 1: health = 1 for basic/shooter, 2 for bouncer, 3 for tank
        aliens_w1 = create_alien_grid(1)
        assert aliens_w1[0]["health"] in [1, 2, 3]

        # Wave 2: health = 2 for basic/shooter, 4 for bouncer, 6 for tank
        aliens_w2 = create_alien_grid(2)
        assert aliens_w2[0]["health"] in [2, 4, 6]

        # Wave 3: health = 4 for basic/shooter, 8 for bouncer, 12 for tank
        aliens_w3 = create_alien_grid(3)
        assert aliens_w3[0]["health"] in [4, 8, 12]

        # Check that health grows with wave
        aliens_w4 = create_alien_grid(4)
        assert aliens_w4[0]["health"] >= 8  # At least 8 for wave 4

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
        assert aliens[0]["type"] in ["basic", "shooter", "tank", "bouncer"]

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


class TestControlInversion:
    """Test suite for control inversion mechanic"""

    def test_should_create_inverted_bullet(self):
        from space_invaders import create_inverted_bullet

        bullet = create_inverted_bullet(100, 200)
        assert bullet["x"] == 100
        assert bullet["y"] == 200
        assert bullet["enemy"] is True
        assert bullet["inverts_controls"] is True

    def test_should_apply_control_inversion(self):
        from space_invaders import apply_control_inversion

        player = {"controls_inverted": False, "inversion_timer": 0}
        updated_player = apply_control_inversion(
            player, 300
        )  # 300 frames = 5 seconds at 60fps

        assert updated_player["controls_inverted"] is True
        assert updated_player["inversion_timer"] == 300

    def test_should_tick_inversion_timer(self):
        from space_invaders import tick_inversion_timer

        player = {"controls_inverted": True, "inversion_timer": 10}
        updated_player = tick_inversion_timer(player)

        assert updated_player["inversion_timer"] == 9
        assert updated_player["controls_inverted"] is True

    def test_should_remove_inversion_when_timer_expires(self):
        from space_invaders import tick_inversion_timer

        player = {"controls_inverted": True, "inversion_timer": 1}
        updated_player = tick_inversion_timer(player)

        assert updated_player["inversion_timer"] == 0
        assert updated_player["controls_inverted"] is False


class TestPersistentStorage:
    """Test suite for save/load system"""

    def test_should_get_default_player_data(self):
        from space_invaders import get_default_player_data

        data = get_default_player_data()
        assert data["total_coins"] == 0
        assert data["lifetime_coins_spent"] == 0
        assert "permanent_upgrades" in data
        assert data["permanent_upgrades"]["extra_lives"] == 0
        assert data["permanent_upgrades"]["starting_spread"] == 0

    def test_should_save_player_data_to_file(self):
        import os
        from space_invaders import save_player_data

        test_data = {
            "total_coins": 50,
            "lifetime_coins_spent": 30,
            "permanent_upgrades": {"extra_lives": 2, "starting_spread": 1},
            "shopkeeper_relationships": {},
            "stats": {},
        }

        save_player_data(test_data, filepath="test_save.json")

        assert os.path.exists("test_save.json")

        # Cleanup
        if os.path.exists("test_save.json"):
            os.remove("test_save.json")

    def test_should_load_player_data_from_file(self):
        import os
        import json
        from space_invaders import load_player_data

        # Create test save file
        test_data = {
            "total_coins": 100,
            "lifetime_coins_spent": 75,
            "permanent_upgrades": {"extra_lives": 3},
            "shopkeeper_relationships": {},
            "stats": {},
        }
        with open("test_save.json", "w") as f:
            json.dump(test_data, f)

        # Load it
        loaded_data = load_player_data(filepath="test_save.json")

        assert loaded_data["total_coins"] == 100
        assert loaded_data["lifetime_coins_spent"] == 75
        assert loaded_data["permanent_upgrades"]["extra_lives"] == 3

        # Cleanup
        if os.path.exists("test_save.json"):
            os.remove("test_save.json")

    def test_should_return_default_data_when_file_missing(self):
        from space_invaders import load_player_data

        data = load_player_data(filepath="nonexistent_file.json")

        assert data["total_coins"] == 0
        assert data["lifetime_coins_spent"] == 0


class TestCoinRewards:
    """Test suite for coin reward system"""

    def test_should_award_coin_for_wave_completion(self):
        from space_invaders import award_wave_completion_coins

        player_data = {"total_coins": 10, "stats": {"deaths": 0}}
        updated_data = award_wave_completion_coins(player_data)

        assert updated_data["total_coins"] == 11

    def test_should_award_bonus_coins_for_boss_defeat(self):
        from space_invaders import award_boss_defeat_coins

        player_data = {"total_coins": 20, "stats": {"bosses_defeated": 5}}
        updated_data = award_boss_defeat_coins(player_data)

        assert updated_data["total_coins"] == 25
        assert updated_data["stats"]["bosses_defeated"] == 6

    def test_should_track_session_coins(self):
        from space_invaders import get_session_coins

        player_data = {"total_coins": 50}
        initial_coins = 30

        session_coins = get_session_coins(player_data, initial_coins)

        assert session_coins == 20


class TestLivesSystem:
    """Test suite for player lives/health system"""

    def test_should_create_player_with_lives(self):
        from space_invaders import create_player_with_lives

        player = create_player_with_lives(base_lives=3, extra_lives=2)

        assert player["lives"] == 5
        assert player["x"] == 400
        assert player["y"] == 50

    def test_should_lose_life_when_hit(self):
        from space_invaders import lose_life

        player = {"lives": 3, "x": 400, "y": 50}
        updated_player = lose_life(player)

        assert updated_player["lives"] == 2

    def test_should_check_if_player_alive(self):
        from space_invaders import is_player_alive

        alive_player = {"lives": 1}
        dead_player = {"lives": 0}

        assert is_player_alive(alive_player) is True
        assert is_player_alive(dead_player) is False

    def test_should_respawn_player_at_current_position(self):
        from space_invaders import respawn_player

        player = {
            "x": 200,
            "y": 100,
            "lives": 2,
            "controls_inverted": True,
            "inversion_timer": 100,
            "powerups": {"spread": 2},
        }

        respawned = respawn_player(player)

        # Player should keep their current position
        assert respawned["x"] == 200
        assert respawned["y"] == 100
        assert respawned["lives"] == 2
        assert respawned["controls_inverted"] is False
        assert respawned["inversion_timer"] == 0
        assert respawned["powerups"]["spread"] == 2

    def test_should_give_invincibility_frames_on_respawn(self):
        from space_invaders import respawn_player

        player = {"x": 200, "y": 100, "lives": 2}
        respawned = respawn_player(player)

        assert respawned["invincible_frames"] == 120

    def test_should_tick_down_invincibility_frames(self):
        from space_invaders import tick_invincibility

        player = {"invincible_frames": 10}
        updated = tick_invincibility(player)

        assert updated["invincible_frames"] == 9

    def test_should_check_if_player_invincible(self):
        from space_invaders import is_player_invincible

        invincible = {"invincible_frames": 60}
        vulnerable = {"invincible_frames": 0}

        assert is_player_invincible(invincible) is True
        assert is_player_invincible(vulnerable) is False


class TestShopSystem:
    """Test suite for shop purchase and pricing system"""

    def test_should_get_shop_items(self):
        from space_invaders import get_shop_items

        items = get_shop_items()

        assert "extra_lives" in items
        assert items["extra_lives"]["name"] == "Extra Life"
        assert items["extra_lives"]["base_price"] == 10
        assert items["extra_lives"]["max_level"] == 5

    def test_should_calculate_upgrade_price_with_exponential_scaling(self):
        from space_invaders import get_upgrade_price

        # extra_lives: base=10, value_mult=1.0
        price_lv0 = get_upgrade_price("extra_lives", 0)
        price_lv1 = get_upgrade_price("extra_lives", 1)
        price_lv2 = get_upgrade_price("extra_lives", 2)

        assert price_lv0 == 10  # 10 * 1.5^0 * 1.0 = 10
        assert price_lv1 == 15  # 10 * 1.5^1 * 1.0 = 15
        assert price_lv2 == 22  # 10 * 1.5^2 * 1.0 = 22.5 -> 22 (banker's rounding)

    def test_should_calculate_high_value_item_price(self):
        from space_invaders import get_upgrade_price

        # boss_slayer: base=200, value_mult=3.0
        price = get_upgrade_price("boss_slayer", 0)

        assert price == 600  # 200 * 1.5^0 * 3.0 = 600

    def test_should_check_if_can_purchase_upgrade(self):
        from space_invaders import can_purchase_upgrade

        player_data = {
            "total_coins": 50,
            "permanent_upgrades": {"extra_lives": 2},
        }

        # Can afford and not maxed
        assert can_purchase_upgrade(player_data, "extra_lives") is True

        # Cannot afford
        player_data["total_coins"] = 5
        assert can_purchase_upgrade(player_data, "extra_lives") is False

        # Maxed out
        player_data["total_coins"] = 100
        player_data["permanent_upgrades"]["extra_lives"] = 5
        assert can_purchase_upgrade(player_data, "extra_lives") is False

    def test_should_purchase_upgrade_and_deduct_coins(self):
        from space_invaders import purchase_upgrade

        player_data = {
            "total_coins": 50,
            "lifetime_coins_spent": 20,
            "permanent_upgrades": {"extra_lives": 1, "starting_spread": 0},
            "shopkeeper_relationships": {
                "zara": {"hearts": 0, "romanced": False, "coins_spent": 0}
            },
        }

        # Purchase extra_lives (current level 1, price should be 15)
        result = purchase_upgrade(player_data, "extra_lives", "zara")

        assert result["success"] is True
        assert result["player_data"]["total_coins"] == 35  # 50 - 15
        assert result["player_data"]["lifetime_coins_spent"] == 35  # 20 + 15
        assert result["player_data"]["permanent_upgrades"]["extra_lives"] == 2
        assert (
            result["player_data"]["shopkeeper_relationships"]["zara"]["coins_spent"]
            == 15
        )

    def test_should_fail_purchase_if_insufficient_coins(self):
        from space_invaders import purchase_upgrade

        player_data = {
            "total_coins": 5,
            "lifetime_coins_spent": 0,
            "permanent_upgrades": {"extra_lives": 0},
            "shopkeeper_relationships": {
                "zara": {"hearts": 0, "romanced": False, "coins_spent": 0}
            },
        }

        result = purchase_upgrade(player_data, "extra_lives", "zara")

        assert result["success"] is False
        assert "insufficient coins" in result["message"].lower()

    def test_should_fail_purchase_if_maxed(self):
        from space_invaders import purchase_upgrade

        player_data = {
            "total_coins": 1000,
            "lifetime_coins_spent": 0,
            "permanent_upgrades": {"extra_lives": 5},
            "shopkeeper_relationships": {
                "zara": {"hearts": 0, "romanced": False, "coins_spent": 0}
            },
        }

        result = purchase_upgrade(player_data, "extra_lives", "zara")

        assert result["success"] is False
        assert "max level" in result["message"].lower()

    def test_should_handle_boolean_upgrades(self):
        from space_invaders import purchase_upgrade

        player_data = {
            "total_coins": 1000,
            "lifetime_coins_spent": 0,
            "permanent_upgrades": {"second_chance": False},
            "shopkeeper_relationships": {
                "zara": {"hearts": 0, "romanced": False, "coins_spent": 0}
            },
        }

        # First purchase - should succeed
        result = purchase_upgrade(player_data, "second_chance", "zara")
        assert result["success"] is True
        assert result["player_data"]["permanent_upgrades"]["second_chance"] is True

        # Second purchase - should fail (already owned)
        result2 = purchase_upgrade(result["player_data"], "second_chance", "zara")
        assert result2["success"] is False


class TestRomanceSystem:
    """Test suite for shopkeeper romance mechanics"""

    def test_should_calculate_hearts_from_coins_spent(self):
        from space_invaders import calculate_hearts

        # 0-19 coins = 0 hearts
        assert calculate_hearts(0) == 0
        assert calculate_hearts(19) == 0

        # 20-39 coins = 1 heart
        assert calculate_hearts(20) == 1
        assert calculate_hearts(39) == 1

        # 40-59 coins = 2 hearts
        assert calculate_hearts(40) == 2

        # 100+ coins = 5 hearts (max)
        assert calculate_hearts(100) == 5
        assert calculate_hearts(500) == 5

    def test_should_update_heart_level_after_purchase(self):
        from space_invaders import update_shopkeeper_hearts

        relationship = {"hearts": 0, "romanced": False, "coins_spent": 0}

        # Spend 25 coins -> 1 heart
        updated = update_shopkeeper_hearts(relationship, 25)
        assert updated["hearts"] == 1
        assert updated["coins_spent"] == 25

    def test_should_check_if_romance_unlocked(self):
        from space_invaders import is_romance_unlocked

        unlocked = {"hearts": 5, "romanced": False, "coins_spent": 100}
        locked = {"hearts": 3, "romanced": False, "coins_spent": 60}

        assert is_romance_unlocked(unlocked) is True
        assert is_romance_unlocked(locked) is False

    def test_should_unlock_romance_at_5_hearts(self):
        from space_invaders import unlock_romance

        relationship = {"hearts": 5, "romanced": False, "coins_spent": 100}
        updated = unlock_romance(relationship)

        assert updated["romanced"] is True

    def test_should_get_shopkeeper_bonus_when_romanced(self):
        from space_invaders import get_romance_bonus

        # Zara: 10% discount
        zara_bonus = get_romance_bonus("zara")
        assert zara_bonus["type"] == "discount"
        assert zara_bonus["value"] == 0.10

        # Blorp: Free revive
        blorp_bonus = get_romance_bonus("blorp")
        assert blorp_bonus["type"] == "free_revive"

        # Gleep: Random powerup
        gleep_bonus = get_romance_bonus("gleep")
        assert gleep_bonus["type"] == "starting_powerup"

    def test_should_apply_discount_for_romanced_zara(self):
        from space_invaders import apply_romance_discount

        price = 100
        shopkeeper_name = "zara"
        romanced = True

        discounted_price = apply_romance_discount(price, shopkeeper_name, romanced)

        assert discounted_price == 90  # 10% off

    def test_should_not_apply_discount_if_not_romanced(self):
        from space_invaders import apply_romance_discount

        price = 100
        shopkeeper_name = "zara"
        romanced = False

        discounted_price = apply_romance_discount(price, shopkeeper_name, romanced)

        assert discounted_price == 100  # No discount

    def test_should_get_dating_choices(self):
        from space_invaders import get_dating_choices

        choices = get_dating_choices("zara")

        assert len(choices) == 4
        assert all("text" in choice for choice in choices)
        assert all("hearts_gained" in choice for choice in choices)


class TestSectorSystem:
    """Test suite for 3-sector game progression"""

    def test_should_calculate_sector_from_wave(self):
        from space_invaders import get_sector_from_wave

        # Sector 1: Waves 1-3 (including boss)
        assert get_sector_from_wave(1) == 1
        assert get_sector_from_wave(2) == 1
        assert get_sector_from_wave(3) == 1

        # Sector 2: Waves 4-6 (including boss)
        assert get_sector_from_wave(4) == 2
        assert get_sector_from_wave(5) == 2
        assert get_sector_from_wave(6) == 2

        # Sector 3: Waves 7-9 (including boss)
        assert get_sector_from_wave(7) == 3
        assert get_sector_from_wave(8) == 3
        assert get_sector_from_wave(9) == 3

    def test_should_identify_sector_boss_waves(self):
        from space_invaders import is_sector_boss

        assert is_sector_boss(3) is True  # Sector 1 boss
        assert is_sector_boss(6) is True  # Sector 2 boss
        assert is_sector_boss(9) is True  # Sector 3 boss
        assert is_sector_boss(1) is False
        assert is_sector_boss(2) is False
        assert is_sector_boss(4) is False

    def test_should_get_sector_mode(self):
        from space_invaders import get_sector_mode

        assert get_sector_mode(1) == "invaders"
        assert get_sector_mode(2) == "sidescroll"
        assert get_sector_mode(3) == "jrpg"

    def test_should_detect_game_completion(self):
        from space_invaders import is_game_complete, get_total_waves

        total_waves = get_total_waves()
        assert is_game_complete(total_waves + 1) is True
        assert is_game_complete(total_waves) is False
        assert is_game_complete(1) is False


class TestJRPGCombat:
    """Test suite for turn-based JRPG combat system"""

    def test_should_create_jrpg_battle(self):
        from space_invaders import create_jrpg_battle

        battle = create_jrpg_battle(wave_number=5)

        # Should have 3 enemies
        assert len(battle["enemies"]) == 3
        assert battle["player_hp"] == 100
        assert battle["player_max_hp"] == 100
        assert battle["turn"] == "player"
        assert battle["player_defending"] is False

    def test_should_create_enemies_with_health_based_on_wave(self):
        from space_invaders import create_jrpg_battle

        battle = create_jrpg_battle(wave_number=5)

        # Each enemy should have health
        for enemy in battle["enemies"]:
            assert "hp" in enemy
            assert "max_hp" in enemy
            assert enemy["hp"] > 0
            assert "type" in enemy

    def test_should_player_attack_deal_damage(self):
        from space_invaders import jrpg_player_attack

        battle = {
            "enemies": [
                {"hp": 30, "max_hp": 30, "type": "basic"},
                {"hp": 30, "max_hp": 30, "type": "basic"},
                {"hp": 30, "max_hp": 30, "type": "basic"},
            ],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "player",
            "player_defending": False,
        }

        # Attack first enemy (index 0)
        result = jrpg_player_attack(battle, target_index=0)

        # Enemy should take damage (10-20 damage)
        assert result["enemies"][0]["hp"] < 30
        assert result["enemies"][0]["hp"] >= 10  # At least some HP left
        # Turn should switch to enemy
        assert result["turn"] == "enemy"

    def test_should_player_attack_kill_enemy(self):
        from space_invaders import jrpg_player_attack

        battle = {
            "enemies": [
                {"hp": 5, "max_hp": 30, "type": "basic"},
                {"hp": 30, "max_hp": 30, "type": "basic"},
            ],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "player",
            "player_defending": False,
        }

        result = jrpg_player_attack(battle, target_index=0)

        # Enemy should be removed when HP <= 0
        assert len(result["enemies"]) == 1
        assert result["enemies"][0]["hp"] == 30

    def test_should_player_defend_reduce_damage(self):
        from space_invaders import jrpg_player_defend

        battle = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "player",
            "player_defending": False,
        }

        result = jrpg_player_defend(battle)

        # Player should be defending
        assert result["player_defending"] is True
        # Turn should switch to enemy
        assert result["turn"] == "enemy"

    def test_should_enemy_attack_deal_damage(self):
        from space_invaders import jrpg_enemy_turn

        battle = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "enemy",
            "player_defending": False,
        }

        result = jrpg_enemy_turn(battle)

        # Player should take damage (5-15 damage normally)
        assert result["player_hp"] < 100
        # Turn should switch back to player
        assert result["turn"] == "player"
        # Defending flag should reset
        assert result["player_defending"] is False

    def test_should_defending_reduce_damage_taken(self):
        from space_invaders import jrpg_enemy_turn

        # Test with defending
        battle_defending = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "enemy",
            "player_defending": True,
        }

        # Test without defending
        battle_normal = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 100,
            "player_max_hp": 100,
            "turn": "enemy",
            "player_defending": False,
        }

        # Run multiple times to account for randomness
        total_damage_defending = 0
        total_damage_normal = 0

        for _ in range(10):
            result_def = jrpg_enemy_turn(battle_defending.copy())
            result_norm = jrpg_enemy_turn(battle_normal.copy())

            total_damage_defending += 100 - result_def["player_hp"]
            total_damage_normal += 100 - result_norm["player_hp"]

        # Defending should reduce total damage
        assert total_damage_defending < total_damage_normal

    def test_should_check_if_battle_won(self):
        from space_invaders import is_jrpg_battle_won

        # Battle won - no enemies
        battle_won = {
            "enemies": [],
            "player_hp": 50,
        }
        assert is_jrpg_battle_won(battle_won) is True

        # Battle not won - enemies remain
        battle_ongoing = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 50,
        }
        assert is_jrpg_battle_won(battle_ongoing) is False

    def test_should_check_if_battle_lost(self):
        from space_invaders import is_jrpg_battle_lost

        # Battle lost - player HP <= 0
        battle_lost = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 0,
        }
        assert is_jrpg_battle_lost(battle_lost) is True

        # Battle not lost - player HP > 0
        battle_ongoing = {
            "enemies": [{"hp": 30, "max_hp": 30, "type": "basic"}],
            "player_hp": 10,
        }
        assert is_jrpg_battle_lost(battle_ongoing) is False

    def test_should_get_player_max_hp_from_lives(self):
        from space_invaders import get_jrpg_player_max_hp

        player_3_lives = {"lives": 3}
        assert get_jrpg_player_max_hp(player_3_lives) == 100

        player_5_lives = {"lives": 5}
        assert get_jrpg_player_max_hp(player_5_lives) == 100  # Base HP always 100


class TestWaveProgression:
    """Test suite for new wave progression: 2 regular + mode boss per sector"""

    def test_should_identify_correct_boss_waves_only(self):
        from space_invaders import is_boss_wave

        # Boss waves: every 3rd wave is a mode-specific boss
        assert is_boss_wave(3) is True  # Sector 1 boss (invaders)
        assert is_boss_wave(6) is True  # Sector 2 boss (sidescroll)
        assert is_boss_wave(9) is True  # Sector 3 boss (JRPG)

        # Regular waves
        assert is_boss_wave(1) is False  # Sector 1 wave 1
        assert is_boss_wave(2) is False  # Sector 1 wave 2
        assert is_boss_wave(4) is False  # Sector 2 wave 1
        assert is_boss_wave(5) is False  # Sector 2 wave 2
        assert is_boss_wave(7) is False  # Sector 3 wave 1
        assert is_boss_wave(8) is False  # Sector 3 wave 2

        # After game complete
        assert is_boss_wave(10) is False

    def test_should_get_sector_from_wave_number(self):
        from space_invaders import get_sector_from_wave

        # Sector 1: waves 1-3 (invaders)
        assert get_sector_from_wave(1) == 1
        assert get_sector_from_wave(2) == 1
        assert get_sector_from_wave(3) == 1

        # Sector 2: waves 4-6 (sidescroll)
        assert get_sector_from_wave(4) == 2
        assert get_sector_from_wave(5) == 2
        assert get_sector_from_wave(6) == 2

        # Sector 3: waves 7-9 (JRPG)
        assert get_sector_from_wave(7) == 3
        assert get_sector_from_wave(8) == 3
        assert get_sector_from_wave(9) == 3

    def test_should_get_mode_for_sector(self):
        from space_invaders import get_sector_mode

        assert get_sector_mode(1) == "invaders"
        assert get_sector_mode(2) == "sidescroll"
        assert get_sector_mode(3) == "jrpg"

    def test_should_determine_wave_0_is_invaders(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=0)
        assert content["type"] == "invaders", (
            "Wave 0 should be regular invaders, not boss"
        )
        assert content["mode"] == "invaders"

    def test_should_determine_wave_1_is_invaders(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=1)
        assert content["type"] == "invaders"
        assert content["mode"] == "invaders"

    def test_should_determine_wave_3_is_invaders_boss(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=3)
        assert content["type"] == "boss"
        assert content["mode"] == "invaders"

    def test_should_determine_wave_4_is_sidescroll(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=4)
        assert content["type"] == "sidescroll"
        assert content["mode"] == "sidescroll"

    def test_should_determine_wave_6_is_sidescroll_boss(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=6)
        assert content["type"] == "boss"
        assert content["mode"] == "sidescroll"

    def test_should_determine_wave_7_is_jrpg(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=7)
        assert content["type"] == "jrpg"
        assert content["mode"] == "jrpg"

    def test_should_determine_wave_9_is_jrpg_boss(self):
        from space_invaders import get_next_wave_content

        content = get_next_wave_content(wave_number=9)
        assert content["type"] == "boss"
        assert content["mode"] == "jrpg"

    def test_should_determine_game_complete_after_all_sectors(self):
        from space_invaders import get_next_wave_content, get_total_waves

        total_waves = get_total_waves()
        # Should not be complete before last wave
        content = get_next_wave_content(wave_number=total_waves)
        assert content["type"] in ["boss", "match3"]  # Last wave content

        # Should be complete after all waves
        content = get_next_wave_content(wave_number=total_waves + 1)
        assert content["type"] == "complete"

    def test_should_check_game_complete(self):
        from space_invaders import is_game_complete, get_total_waves

        total_waves = get_total_waves()
        assert is_game_complete(total_waves) is False
        assert is_game_complete(total_waves + 1) is True
        assert is_game_complete(total_waves + 5) is True


class TestSidescrollEnhancements:
    """Test suite for sidescroll environmental hazards and boss"""

    def test_should_create_asteroid(self):
        from space_invaders import create_sidescroll_obstacle

        obstacle = create_sidescroll_obstacle(x=500, y=300, obstacle_type="asteroid")
        assert obstacle["x"] == 500
        assert obstacle["y"] == 300
        assert obstacle["type"] == "asteroid"
        assert obstacle["speed"] > 0

    def test_should_move_obstacle_left(self):
        from space_invaders import move_sidescroll_obstacle

        obstacle = {"x": 500, "y": 300, "type": "asteroid", "speed": 3}
        moved = move_sidescroll_obstacle(obstacle)
        assert moved["x"] == 497  # Moved left by speed

    def test_should_check_obstacle_collision(self):
        from space_invaders import check_collision

        obstacle = {"x": 100, "y": 100}
        player = {"x": 100, "y": 100}
        assert check_collision(obstacle, player) is True

    def test_should_create_sidescroll_boss(self):
        from space_invaders import create_sidescroll_boss

        boss = create_sidescroll_boss(wave=6)
        assert boss["x"] > 0
        assert boss["y"] > 0
        assert boss["health"] > 0
        assert boss["max_health"] > 0
        assert "phase" in boss

    def test_should_damage_sidescroll_boss(self):
        from space_invaders import damage_sidescroll_boss

        boss = {"health": 100, "max_health": 100}
        damaged_boss = damage_sidescroll_boss(boss, 10)
        assert damaged_boss["health"] == 90

    def test_should_check_sidescroll_boss_alive(self):
        from space_invaders import is_sidescroll_boss_alive

        boss_alive = {"health": 50, "max_health": 100}
        boss_dead = {"health": 0, "max_health": 100}

        assert is_sidescroll_boss_alive(boss_alive) is True
        assert is_sidescroll_boss_alive(boss_dead) is False

    def test_should_get_boss_phase(self):
        from space_invaders import get_sidescroll_boss_phase

        boss_phase1 = {"health": 80, "max_health": 100}
        boss_phase2 = {"health": 40, "max_health": 100}
        boss_phase3 = {"health": 10, "max_health": 100}

        assert get_sidescroll_boss_phase(boss_phase1) == 1
        assert get_sidescroll_boss_phase(boss_phase2) == 2
        assert get_sidescroll_boss_phase(boss_phase3) == 3

    def test_should_update_sidescroll_boss_movement(self):
        from space_invaders import update_sidescroll_boss_position

        boss = {
            "x": 600,
            "y": 300,
            "health": 100,
            "max_health": 100,
            "phase": 1,
            "movement_timer": 0,
        }
        updated = update_sidescroll_boss_position(boss, 60)  # 1 second elapsed

        # Boss should have moved
        assert updated["x"] != boss["x"] or updated["y"] != boss["y"]
        assert updated["movement_timer"] == 60


class TestJRPGBoss:
    """Test suite for JRPG boss mechanics"""

    def test_should_create_jrpg_boss_battle(self):
        from space_invaders import create_jrpg_boss_battle

        boss_battle = create_jrpg_boss_battle(wave=9)
        assert "boss" in boss_battle
        assert boss_battle["boss"]["hp"] > 0
        assert boss_battle["boss"]["max_hp"] > 0
        assert "phase" in boss_battle["boss"]
        assert boss_battle["player_hp"] == 100

    def test_should_create_boss_with_special_attacks(self):
        from space_invaders import create_jrpg_boss_battle

        boss_battle = create_jrpg_boss_battle(wave=9)
        boss = boss_battle["boss"]
        assert "special_attacks" in boss
        assert len(boss["special_attacks"]) > 0

    def test_should_damage_jrpg_boss(self):
        from space_invaders import jrpg_boss_take_damage

        boss = {"hp": 200, "max_hp": 200, "phase": 1}
        damaged = jrpg_boss_take_damage(boss, 50)
        assert damaged["hp"] == 150

    def test_should_get_jrpg_boss_phase(self):
        from space_invaders import get_jrpg_boss_phase

        boss_phase1 = {"hp": 200, "max_hp": 200}
        boss_phase2 = {"hp": 100, "max_hp": 200}
        boss_phase3 = {"hp": 40, "max_hp": 200}

        assert get_jrpg_boss_phase(boss_phase1) == 1
        assert get_jrpg_boss_phase(boss_phase2) == 2
        assert get_jrpg_boss_phase(boss_phase3) == 3

    def test_should_check_jrpg_boss_alive(self):
        from space_invaders import is_jrpg_boss_alive

        boss_alive = {"hp": 50, "max_hp": 200}
        boss_dead = {"hp": 0, "max_hp": 200}

        assert is_jrpg_boss_alive(boss_alive) is True
        assert is_jrpg_boss_alive(boss_dead) is False

    def test_should_jrpg_boss_use_special_attack(self):
        from space_invaders import jrpg_boss_special_attack

        boss = {
            "hp": 200,
            "max_hp": 200,
            "phase": 2,
            "special_attacks": ["Meteor Strike", "Dark Pulse"],
        }
        battle = {"player_hp": 100, "player_defending": False}

        result = jrpg_boss_special_attack(battle, boss)

        # Should deal damage and return attack name
        assert "damage" in result
        assert "attack_name" in result
        assert result["damage"] > 0

    def test_should_increase_boss_power_in_phase_3(self):
        from space_invaders import get_jrpg_boss_damage_multiplier

        # Phase 1: normal damage (1x)
        assert get_jrpg_boss_damage_multiplier(1) == 1.0

        # Phase 2: increased damage (1.5x)
        assert get_jrpg_boss_damage_multiplier(2) == 1.5

        # Phase 3: maximum damage (2.0x)
        assert get_jrpg_boss_damage_multiplier(3) == 2.0


class TestComboSystem:
    """Test suite for combo/streak system that rewards consecutive kills"""

    def test_should_create_combo_state(self):
        from space_invaders import create_combo_state

        combo = create_combo_state()
        assert combo["streak"] == 0
        assert combo["timer"] == 0
        assert combo["multiplier"] == 1.0

    def test_should_increment_streak_on_kill(self):
        from space_invaders import increment_combo_streak

        combo = {"streak": 0, "timer": 0, "multiplier": 1.0}
        new_combo = increment_combo_streak(combo, frames=120)

        assert new_combo["streak"] == 1
        assert new_combo["timer"] == 120
        assert new_combo["multiplier"] == 1.0

    def test_should_calculate_multiplier_from_streak(self):
        from space_invaders import calculate_combo_multiplier

        assert calculate_combo_multiplier(0) == 1.0
        assert calculate_combo_multiplier(1) == 1.0
        assert calculate_combo_multiplier(2) == 1.0
        assert calculate_combo_multiplier(3) == 1.25
        assert calculate_combo_multiplier(5) == 1.5
        assert calculate_combo_multiplier(10) == 2.0
        assert calculate_combo_multiplier(20) == 3.0
        assert calculate_combo_multiplier(50) == 5.0

    def test_should_apply_combo_to_score(self):
        from space_invaders import apply_combo_to_score

        combo = {"streak": 5, "timer": 60, "multiplier": 1.5}
        base_points = 10
        score = apply_combo_to_score(base_points, combo)

        assert score == 15

    def test_should_tick_down_combo_timer(self):
        from space_invaders import tick_combo_timer

        combo = {"streak": 5, "timer": 60, "multiplier": 1.5}
        new_combo = tick_combo_timer(combo)

        assert new_combo["timer"] == 59
        assert new_combo["streak"] == 5

    def test_should_reset_streak_when_timer_expires(self):
        from space_invaders import tick_combo_timer

        combo = {"streak": 10, "timer": 1, "multiplier": 2.0}
        new_combo = tick_combo_timer(combo)

        assert new_combo["timer"] == 0
        assert new_combo["streak"] == 0
        assert new_combo["multiplier"] == 1.0

    def test_should_not_reset_streak_if_timer_active(self):
        from space_invaders import tick_combo_timer

        combo = {"streak": 5, "timer": 30, "multiplier": 1.5}
        new_combo = tick_combo_timer(combo)

        assert new_combo["streak"] == 5
        assert new_combo["timer"] == 29

    def test_should_get_combo_display_text(self):
        from space_invaders import get_combo_display_text

        combo_low = {"streak": 2, "timer": 60, "multiplier": 1.0}
        assert get_combo_display_text(combo_low) == ""

        combo_mid = {"streak": 5, "timer": 60, "multiplier": 1.5}
        assert get_combo_display_text(combo_mid) == "5x COMBO!"

        combo_high = {"streak": 20, "timer": 60, "multiplier": 3.0}
        assert get_combo_display_text(combo_high) == "20x MEGA COMBO!!"

    def test_should_update_multiplier_when_streak_changes(self):
        from space_invaders import increment_combo_streak

        combo = {"streak": 2, "timer": 0, "multiplier": 1.0}
        new_combo = increment_combo_streak(combo, frames=120)

        assert new_combo["streak"] == 3
        assert new_combo["multiplier"] == 1.25

    def test_should_reset_combo_on_player_hit(self):
        from space_invaders import reset_combo

        combo = {"streak": 15, "timer": 60, "multiplier": 2.0}
        new_combo = reset_combo(combo)

        assert new_combo["streak"] == 0
        assert new_combo["timer"] == 0
        assert new_combo["multiplier"] == 1.0

    def test_should_get_combo_hud_text(self):
        from space_invaders import get_combo_hud_text

        combo_none = {"streak": 0, "timer": 0, "multiplier": 1.0}
        assert get_combo_hud_text(combo_none) == "Combo: 0x"

        combo_active = {"streak": 5, "timer": 60, "multiplier": 1.5}
        assert get_combo_hud_text(combo_active) == "Combo: 5x (1.5x)"

        combo_high = {"streak": 25, "timer": 30, "multiplier": 3.0}
        assert get_combo_hud_text(combo_high) == "Combo: 25x (3.0x)"

    def test_should_calculate_combo_timer_percentage(self):
        from space_invaders import get_combo_timer_percentage

        combo_full = {"streak": 5, "timer": 120, "multiplier": 1.5}
        assert get_combo_timer_percentage(combo_full) == 1.0

        combo_half = {"streak": 5, "timer": 60, "multiplier": 1.5}
        assert get_combo_timer_percentage(combo_half) == 0.5

        combo_quarter = {"streak": 5, "timer": 30, "multiplier": 1.5}
        assert get_combo_timer_percentage(combo_quarter) == 0.25

        combo_expired = {"streak": 0, "timer": 0, "multiplier": 1.0}
        assert get_combo_timer_percentage(combo_expired) == 0.0

    def test_should_get_combo_timer_color(self):
        from space_invaders import get_combo_timer_color

        combo_high = {"streak": 5, "timer": 100, "multiplier": 1.5}
        color = get_combo_timer_color(combo_high)
        assert color == (0, 255, 0)  # Green when timer high

        combo_medium = {"streak": 5, "timer": 60, "multiplier": 1.5}
        color = get_combo_timer_color(combo_medium)
        assert color == (255, 255, 0)  # Yellow when timer medium

        combo_low = {"streak": 5, "timer": 20, "multiplier": 1.5}
        color = get_combo_timer_color(combo_low)
        assert color == (255, 0, 0)  # Red when timer low

        combo_none = {"streak": 0, "timer": 0, "multiplier": 1.0}
        color = get_combo_timer_color(combo_none)
        assert color == (128, 128, 128)  # Gray when no combo
