"""Sidescroll Mode - Domain Logic

This module contains all sidescroll shooter mechanics including:
- Combo system for score multipliers
- Obstacle/enemy management
- Boss battles with phases
"""

import math
import random
from typing import Any, Dict


# Type aliases
Combo = Dict[str, Any]
Obstacle = Dict[str, Any]
Boss = Dict[str, Any]


# ============================================================================
# COMBO SYSTEM
# ============================================================================


def create_combo_state() -> Combo:
    """Create initial combo state"""
    return {"streak": 0, "timer": 0, "multiplier": 1.0}


def increment_combo_streak(combo: Combo, frames: int = 120) -> Combo:
    """Increment streak and reset timer"""
    new_streak = combo["streak"] + 1
    new_multiplier = calculate_combo_multiplier(new_streak)
    return {"streak": new_streak, "timer": frames, "multiplier": new_multiplier}


def calculate_combo_multiplier(streak: int) -> float:
    """Calculate score multiplier based on streak"""
    thresholds = [(50, 5.0), (20, 3.0), (10, 2.0), (5, 1.5), (3, 1.25)]
    for threshold, multiplier in thresholds:
        if streak >= threshold:
            return multiplier
    return 1.0


def apply_combo_to_score(base_points: int, combo: Combo) -> int:
    """Apply combo multiplier to base points"""
    return int(base_points * combo["multiplier"])


def tick_combo_timer(combo: Combo) -> Combo:
    """Tick down combo timer, reset streak if expired"""
    if combo["timer"] <= 0:
        return {"streak": 0, "timer": 0, "multiplier": 1.0}

    new_timer = combo["timer"] - 1
    if new_timer == 0:
        return {"streak": 0, "timer": 0, "multiplier": 1.0}

    return {**combo, "timer": new_timer}


def get_combo_display_text(combo: Combo) -> str:
    """Get display text for current combo"""
    streak = combo["streak"]
    if streak < 3:
        return ""
    elif streak < 10:
        return f"{streak}x COMBO!"
    else:
        return f"{streak}x MEGA COMBO!!"


def reset_combo(combo: Combo) -> Combo:
    """Reset combo to initial state (used when player gets hit)"""
    return {"streak": 0, "timer": 0, "multiplier": 1.0}


def get_combo_hud_text(combo: Combo) -> str:
    """Get HUD text for combo counter (always visible)"""
    streak = combo["streak"]
    if streak == 0:
        return "Combo: 0x"
    else:
        multiplier = combo["multiplier"]
        return f"Combo: {streak}x ({multiplier}x)"


def get_combo_timer_percentage(combo: Combo) -> float:
    """Get combo timer as percentage (0.0 to 1.0) for progress bar"""
    if combo["timer"] == 0:
        return 0.0
    return combo["timer"] / 120.0


def get_combo_timer_color(combo: Combo) -> tuple:
    """Get color for combo timer based on remaining time"""
    if combo["streak"] == 0:
        return (128, 128, 128)  # Gray when no combo

    percentage = get_combo_timer_percentage(combo)
    color_thresholds = [
        (0.66, (0, 255, 0)),  # Green when high
        (0.33, (255, 255, 0)),  # Yellow when medium
        (0.0, (255, 0, 0)),  # Red when low
    ]

    for threshold, color in color_thresholds:
        if percentage > threshold:
            return color
    return (255, 0, 0)  # Default red


# ============================================================================
# SIDESCROLL OBSTACLES & ENEMIES
# ============================================================================


def create_sidescroll_obstacle(
    x: float, y: float, obstacle_type: str = "asteroid"
) -> Obstacle:
    """Create an environmental hazard for sidescroll mode"""
    return {
        "x": x,
        "y": y,
        "type": obstacle_type,
        "speed": random.randint(2, 4),
    }


def move_sidescroll_obstacle(obstacle: Obstacle) -> Obstacle:
    """Move obstacle left (same direction as enemies)"""
    return {**obstacle, "x": obstacle["x"] - obstacle["speed"]}


# ============================================================================
# SIDESCROLL BOSS SYSTEM
# ============================================================================


def create_sidescroll_boss(wave: int = 6) -> Boss:
    """Create a sidescroll boss with phases"""
    base_health = 150 + (wave - 6) * 50  # Scales with wave
    return {
        "x": 700,
        "y": 300,
        "health": base_health,
        "max_health": base_health,
        "phase": 1,
        "movement_timer": 0,
        "attack_cooldown": 0,
    }


def damage_sidescroll_boss(boss: Boss, damage: int) -> Boss:
    """Damage the sidescroll boss"""
    return {**boss, "health": max(0, boss["health"] - damage)}


def is_sidescroll_boss_alive(boss: Boss) -> bool:
    """Check if sidescroll boss is still alive"""
    return boss["health"] > 0


def get_sidescroll_boss_phase(boss: Boss) -> int:
    """Get current boss phase based on health percentage"""
    health_percent = boss["health"] / boss["max_health"]
    if health_percent > 0.66:
        return 1
    elif health_percent > 0.33:
        return 2
    else:
        return 3


def update_sidescroll_boss_position(boss: Boss, frames_elapsed: int = 1) -> Boss:
    """Update boss position with wave movement pattern"""
    # Sine wave movement (use frames_elapsed for time-based movement)
    new_timer = boss["movement_timer"] + frames_elapsed
    y_offset = math.sin(new_timer * 0.05) * 100
    new_y = 300 + y_offset  # Center at 300, wave up/down

    # Slowly move toward player
    phase = get_sidescroll_boss_phase(boss)
    x_movement = -0.5 * frames_elapsed if phase >= 2 else 0  # Moves forward in phase 2+

    return {
        **boss,
        "x": boss["x"] + x_movement,
        "y": new_y,
        "movement_timer": new_timer,
    }
