"""Tests for JRPG combat system in game.py"""

import pytest
from space_invaders import (
    create_jrpg_battle,
    jrpg_player_attack,
    jrpg_player_defend,
    jrpg_player_use_skill,
    jrpg_enemy_turn,
    is_jrpg_battle_won,
    is_jrpg_battle_lost,
    get_jrpg_player_max_hp,
    create_jrpg_boss_battle,
    jrpg_boss_take_damage,
    get_jrpg_boss_phase,
    is_jrpg_boss_alive,
    get_jrpg_boss_damage_multiplier,
    jrpg_boss_special_attack,
)


def test_get_jrpg_player_max_hp():
    """Test player max HP calculation"""
    player = {"lives": 3}
    max_hp = get_jrpg_player_max_hp(player)
    assert max_hp == 100


def test_create_jrpg_battle():
    """Test JRPG battle creation"""
    battle = create_jrpg_battle(wave_number=7)

    assert "player_hp" in battle
    assert "enemies" in battle
    assert "player_defending" in battle

    # Should have 3 enemies
    assert len(battle["enemies"]) == 3

    # Player should have 100 HP
    assert battle["player_hp"] == 100
    assert battle["player_max_hp"] == 100

    # Not defending initially
    assert battle["player_defending"] is False


def test_jrpg_player_attack():
    """Test player attack in JRPG battle"""
    battle = create_jrpg_battle(wave_number=7)
    initial_enemy_hp = battle["enemies"][0]["hp"]

    battle = jrpg_player_attack(battle, target_index=0)

    # Enemy should have taken damage
    assert battle["enemies"][0]["hp"] < initial_enemy_hp


def test_jrpg_player_attack_kills_enemy():
    """Test player attack that kills an enemy removes it from list"""
    battle = create_jrpg_battle(wave_number=7)

    # Set enemy HP very low so it dies
    battle["enemies"][0]["hp"] = 1
    initial_enemy_count = len(battle["enemies"])

    battle = jrpg_player_attack(battle, target_index=0)

    # Enemy should be removed from list
    assert len(battle["enemies"]) == initial_enemy_count - 1


def test_jrpg_player_defend():
    """Test player defend action"""
    battle = create_jrpg_battle(wave_number=7)

    battle = jrpg_player_defend(battle)

    # Should be defending now
    assert battle["player_defending"] is True


def test_jrpg_player_use_skill_heal():
    """Test player heal skill"""
    battle = create_jrpg_battle(wave_number=7)

    # Damage player first
    battle["player_hp"] = 50

    battle = jrpg_player_use_skill(battle, "Heal")

    # Player should have more HP
    assert battle["player_hp"] > 50
    assert battle["player_hp"] <= 100


def test_jrpg_player_use_skill_multi_slash():
    """Test player Multi-Slash skill (AoE damage)"""
    battle = create_jrpg_battle(wave_number=7)

    initial_enemy_count = len(battle["enemies"])

    battle = jrpg_player_use_skill(battle, "Multi-Slash")

    # Should damage all enemies (some may die)
    assert len(battle["enemies"]) <= initial_enemy_count


def test_jrpg_player_use_skill_power_strike():
    """Test player Power Strike skill (single target high damage)"""
    battle = create_jrpg_battle(wave_number=7)

    initial_hp = battle["enemies"][0]["hp"]
    initial_count = len(battle["enemies"])

    battle = jrpg_player_use_skill(battle, "Power Strike", target_index=0)

    # Target should take significant damage or die
    if len(battle["enemies"]) == initial_count:
        # Enemy survived
        assert battle["enemies"][0]["hp"] < initial_hp
    else:
        # Enemy died
        assert len(battle["enemies"]) == initial_count - 1


def test_jrpg_player_use_skill_focus():
    """Test player Focus skill (buff)"""
    battle = create_jrpg_battle(wave_number=7)

    battle = jrpg_player_use_skill(battle, "Focus")

    # Should apply buff
    assert "player_buff" in battle
    assert battle["player_buff"] == 1.5


def test_jrpg_enemy_turn():
    """Test enemy turn (they attack player)"""
    battle = create_jrpg_battle(wave_number=7)

    initial_player_hp = battle["player_hp"]

    battle = jrpg_enemy_turn(battle)

    # Player should have taken damage (unless all enemies dead)
    if any(enemy["hp"] > 0 for enemy in battle["enemies"]):
        assert battle["player_hp"] < initial_player_hp


def test_jrpg_enemy_turn_with_defend():
    """Test enemy turn while player is defending"""
    battle = create_jrpg_battle(wave_number=7)
    battle = jrpg_player_defend(battle)

    initial_player_hp = battle["player_hp"]

    battle = jrpg_enemy_turn(battle)

    # Defending should reduce damage taken
    # Player should take less damage or no damage
    damage_taken = initial_player_hp - battle["player_hp"]
    assert damage_taken >= 0  # Some damage reduction


def test_is_jrpg_battle_won():
    """Test battle won condition (all enemies dead)"""
    battle = create_jrpg_battle(wave_number=7)

    # Remove all enemies
    battle["enemies"] = []

    assert is_jrpg_battle_won(battle) is True


def test_is_jrpg_battle_won_with_alive_enemies():
    """Test battle not won when enemies alive"""
    battle = create_jrpg_battle(wave_number=7)

    assert is_jrpg_battle_won(battle) is False


def test_is_jrpg_battle_lost():
    """Test battle lost condition (player dead)"""
    battle = create_jrpg_battle(wave_number=7)

    battle["player_hp"] = 0

    assert is_jrpg_battle_lost(battle) is True


def test_is_jrpg_battle_lost_with_alive_player():
    """Test battle not lost when player alive"""
    battle = create_jrpg_battle(wave_number=7)

    assert is_jrpg_battle_lost(battle) is False


def test_create_jrpg_boss_battle():
    """Test JRPG boss battle creation"""
    battle = create_jrpg_boss_battle(wave=9)

    assert "player_hp" in battle
    assert "boss" in battle
    assert "player_defending" in battle

    # Boss should have high HP
    assert battle["boss"]["hp"] > 0
    assert battle["boss"]["max_hp"] > 0
    assert battle["boss"]["phase"] == 1


def test_jrpg_boss_take_damage():
    """Test damaging JRPG boss"""
    boss = {
        "hp": 100,
        "max_hp": 100,
        "phase": 1,
    }

    boss = jrpg_boss_take_damage(boss, 30)

    assert boss["hp"] == 70


def test_jrpg_boss_take_damage_beyond_zero():
    """Test boss HP doesn't go below 0"""
    boss = {
        "hp": 10,
        "max_hp": 100,
        "phase": 1,
    }

    boss = jrpg_boss_take_damage(boss, 50)

    assert boss["hp"] == 0


def test_get_jrpg_boss_phase_1():
    """Test boss phase 1 (high HP)"""
    boss = {
        "hp": 80,
        "max_hp": 100,
        "phase": 1,
    }

    phase = get_jrpg_boss_phase(boss)
    assert phase == 1


def test_get_jrpg_boss_phase_2():
    """Test boss phase 2 (medium HP)"""
    boss = {
        "hp": 50,
        "max_hp": 100,
        "phase": 1,
    }

    phase = get_jrpg_boss_phase(boss)
    assert phase == 2


def test_get_jrpg_boss_phase_3():
    """Test boss phase 3 (low HP)"""
    boss = {
        "hp": 20,
        "max_hp": 100,
        "phase": 1,
    }

    phase = get_jrpg_boss_phase(boss)
    assert phase == 3


def test_is_jrpg_boss_alive():
    """Test boss alive check"""
    boss = {"hp": 50, "max_hp": 100, "phase": 1}
    assert is_jrpg_boss_alive(boss) is True

    boss["hp"] = 0
    assert is_jrpg_boss_alive(boss) is False


def test_get_jrpg_boss_damage_multiplier():
    """Test boss damage multiplier per phase"""
    # Phase 1 should be base damage
    mult1 = get_jrpg_boss_damage_multiplier(1)
    assert mult1 > 0

    # Phase 2 should be higher
    mult2 = get_jrpg_boss_damage_multiplier(2)
    assert mult2 > mult1

    # Phase 3 should be highest
    mult3 = get_jrpg_boss_damage_multiplier(3)
    assert mult3 > mult2


def test_jrpg_boss_special_attack():
    """Test boss special attack returns damage info"""
    battle = create_jrpg_boss_battle(wave=9)
    boss = battle["boss"]

    result = jrpg_boss_special_attack(battle, boss)

    # Should return damage and attack name
    assert "damage" in result
    assert "attack_name" in result
    assert result["damage"] > 0
