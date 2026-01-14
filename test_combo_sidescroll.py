"""Tests for combo and sidescroll systems in space_invaders.py"""

import pytest
from space_invaders import (
    # Combo system
    create_combo_state,
    increment_combo_streak,
    apply_combo_to_score,
    tick_combo_timer,
    get_combo_display_text,
    reset_combo,
    get_combo_hud_text,
    get_combo_timer_percentage,
    get_combo_timer_color,
    # Sidescroll system
    create_sidescroll_obstacle,
    move_sidescroll_obstacle,
    create_sidescroll_boss,
    damage_sidescroll_boss,
    is_sidescroll_boss_alive,
    get_sidescroll_boss_phase,
    update_sidescroll_boss_position,
)


# ============================================================================
# COMBO SYSTEM TESTS
# ============================================================================


def test_create_combo_state():
    """Test creating initial combo state"""
    combo = create_combo_state()

    assert "streak" in combo
    assert "timer" in combo
    assert "multiplier" in combo

    # Initial values
    assert combo["streak"] == 0
    assert combo["timer"] == 0
    assert combo["multiplier"] == 1.0


def test_increment_combo_streak():
    """Test incrementing combo streak"""
    combo = create_combo_state()

    combo = increment_combo_streak(combo)

    assert combo["streak"] == 1
    assert combo["timer"] > 0
    # Multiplier stays 1.0 until streak reaches threshold
    assert combo["multiplier"] == 1.0


def test_increment_combo_streak_multiple_times():
    """Test combo streak grows with each increment and multiplier kicks in at threshold"""
    combo = create_combo_state()

    # Build up to 3 streak (threshold for 1.25x multiplier)
    combo = increment_combo_streak(combo)
    combo = increment_combo_streak(combo)
    combo = increment_combo_streak(combo)

    assert combo["streak"] == 3
    assert combo["multiplier"] == 1.25  # First multiplier threshold


def test_apply_combo_to_score():
    """Test applying combo multiplier to score"""
    combo = create_combo_state()
    # Build up combo to get multiplier
    for _ in range(3):
        combo = increment_combo_streak(combo)

    base_points = 100
    result = apply_combo_to_score(base_points, combo)

    # Should return more than base points (1.25x multiplier at 3 streak)
    assert result > base_points
    assert result == 125  # 100 * 1.25


def test_tick_combo_timer():
    """Test combo timer decreases"""
    combo = create_combo_state()
    combo = increment_combo_streak(combo)

    initial_timer = combo["timer"]
    combo = tick_combo_timer(combo)

    assert combo["timer"] < initial_timer


def test_tick_combo_timer_expires():
    """Test combo resets when timer expires"""
    combo = create_combo_state()
    combo = increment_combo_streak(combo)

    # Tick many times to expire
    for _ in range(200):
        combo = tick_combo_timer(combo)

    # Should reset to 0
    assert combo["streak"] == 0
    assert combo["multiplier"] == 1.0


def test_get_combo_display_text_no_combo():
    """Test combo display text with no combo"""
    combo = create_combo_state()

    text = get_combo_display_text(combo)

    assert text == ""


def test_get_combo_display_text_with_combo():
    """Test combo display text with active combo"""
    combo = create_combo_state()
    combo = increment_combo_streak(combo)
    combo = increment_combo_streak(combo)
    combo = increment_combo_streak(combo)

    text = get_combo_display_text(combo)

    assert "COMBO" in text
    assert "3" in text


def test_reset_combo():
    """Test resetting combo"""
    combo = create_combo_state()
    combo = increment_combo_streak(combo)
    combo = increment_combo_streak(combo)

    combo = reset_combo(combo)

    assert combo["streak"] == 0
    assert combo["timer"] == 0
    assert combo["multiplier"] == 1.0


def test_get_combo_hud_text():
    """Test getting HUD text for combo"""
    combo = create_combo_state()

    # No combo
    text = get_combo_hud_text(combo)
    assert "Combo: 0x" in text

    # With combo
    combo = increment_combo_streak(combo)
    text = get_combo_hud_text(combo)
    assert "Combo:" in text
    assert "1x" in text


def test_get_combo_timer_percentage():
    """Test getting combo timer as percentage"""
    combo = create_combo_state()

    # No combo
    percentage = get_combo_timer_percentage(combo)
    assert percentage == 0.0

    # With combo
    combo = increment_combo_streak(combo)
    percentage = get_combo_timer_percentage(combo)
    assert 0.0 <= percentage <= 1.0


def test_get_combo_timer_color():
    """Test getting combo timer color"""
    combo = create_combo_state()
    combo = increment_combo_streak(combo)

    color = get_combo_timer_color(combo)

    assert isinstance(color, tuple)
    assert len(color) == 3  # RGB


# ============================================================================
# SIDESCROLL SYSTEM TESTS
# ============================================================================


def test_create_sidescroll_obstacle():
    """Test creating sidescroll obstacle"""
    obstacle = create_sidescroll_obstacle(x=500, y=200)

    assert "x" in obstacle
    assert "y" in obstacle
    assert "type" in obstacle
    assert "speed" in obstacle

    assert obstacle["x"] == 500
    assert obstacle["y"] == 200


def test_move_sidescroll_obstacle():
    """Test moving sidescroll obstacle"""
    obstacle = create_sidescroll_obstacle(x=500, y=200)
    initial_x = obstacle["x"]

    obstacle = move_sidescroll_obstacle(obstacle)

    # Should move left
    assert obstacle["x"] < initial_x


def test_create_sidescroll_boss():
    """Test creating sidescroll boss"""
    boss = create_sidescroll_boss(wave=6)

    assert "x" in boss
    assert "y" in boss
    assert "health" in boss
    assert "max_health" in boss
    assert "phase" in boss

    assert boss["health"] > 0
    assert boss["max_health"] > 0
    assert boss["phase"] == 1


def test_damage_sidescroll_boss():
    """Test damaging sidescroll boss"""
    boss = create_sidescroll_boss(wave=6)
    initial_health = boss["health"]

    boss = damage_sidescroll_boss(boss, damage=50)

    assert boss["health"] < initial_health


def test_damage_sidescroll_boss_doesnt_go_negative():
    """Test boss health doesn't go below 0"""
    boss = create_sidescroll_boss(wave=6)

    boss = damage_sidescroll_boss(boss, damage=99999)

    assert boss["health"] == 0


def test_is_sidescroll_boss_alive():
    """Test checking if sidescroll boss is alive"""
    boss = create_sidescroll_boss(wave=6)

    assert is_sidescroll_boss_alive(boss) is True

    boss = damage_sidescroll_boss(boss, damage=99999)

    assert is_sidescroll_boss_alive(boss) is False


def test_get_sidescroll_boss_phase():
    """Test getting boss phase based on health"""
    boss = create_sidescroll_boss(wave=6)

    # Phase 1 (>66% HP)
    phase = get_sidescroll_boss_phase(boss)
    assert phase == 1

    # Phase 2 (33-66% HP)
    boss["health"] = int(boss["max_health"] * 0.5)
    phase = get_sidescroll_boss_phase(boss)
    assert phase == 2

    # Phase 3 (<33% HP)
    boss["health"] = int(boss["max_health"] * 0.2)
    phase = get_sidescroll_boss_phase(boss)
    assert phase == 3


def test_update_sidescroll_boss_position():
    """Test updating boss position with movement"""
    boss = create_sidescroll_boss(wave=6)
    initial_y = boss["y"]
    initial_timer = boss["movement_timer"]

    boss = update_sidescroll_boss_position(boss, frames_elapsed=1)

    # Y should change (sine wave movement)
    assert boss["y"] != initial_y

    # Timer should increment
    assert boss["movement_timer"] > initial_timer


def test_update_sidescroll_boss_position_phase_2_moves_forward():
    """Test boss moves forward in phase 2+"""
    boss = create_sidescroll_boss(wave=6)

    # Damage to phase 2
    boss["health"] = int(boss["max_health"] * 0.5)
    initial_x = boss["x"]

    boss = update_sidescroll_boss_position(boss, frames_elapsed=10)

    # Should move forward (left) in phase 2
    assert boss["x"] < initial_x
