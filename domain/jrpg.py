"""JRPG Combat System - Domain Logic

This module contains all JRPG battle mechanics including:
- Battle creation and management
- Player actions (attack, defend, skills)
- Enemy AI
- Boss battles
"""

import random
from typing import Any, Dict, List


# Type aliases for clarity (using Dict instead of TypedDict for flexibility)
Enemy = Dict[str, Any]
Battle = Dict[str, Any]
Boss = Dict[str, Any]
BossBattle = Dict[str, Any]


# ============================================================================
# PLAYER STATS
# ============================================================================


def get_jrpg_player_max_hp(player) -> int:
    """Get player's max HP for JRPG battles (base 100)"""
    return 100


# ============================================================================
# REGULAR BATTLE SYSTEM
# ============================================================================


def create_jrpg_battle(wave_number: int) -> Battle:
    """Create a JRPG battle with 3 enemies"""
    enemy_types = ["basic", "tank", "shooter"]
    enemies = []

    for i in range(3):
        enemy_type = random.choice(enemy_types)
        # Base HP increases with wave
        base_hp = 20 + (wave_number * 5)

        if enemy_type == "tank":
            hp = base_hp * 1.5
        else:
            hp = base_hp

        enemies.append(
            {
                "hp": int(hp),
                "max_hp": int(hp),
                "type": enemy_type,
            }
        )

    return {
        "enemies": enemies,
        "player_hp": 100,
        "player_max_hp": 100,
        "turn": "player",
        "player_defending": False,
    }


def jrpg_player_attack(battle: Battle, target_index: int) -> Battle:
    """Player attacks a specific enemy with critical hit chance"""
    # Base damage 15-25
    base_damage = random.randint(15, 25)

    # 20% critical hit chance for 2x damage
    is_critical = random.random() < 0.20
    damage = base_damage * 2 if is_critical else base_damage

    enemies = battle["enemies"].copy()
    target = enemies[target_index].copy()

    target["hp"] = target["hp"] - damage

    # Remove enemy if dead
    if target["hp"] <= 0:
        enemies.pop(target_index)
    else:
        enemies[target_index] = target

    return {
        **battle,
        "enemies": enemies,
        "turn": "enemy",
        "last_damage": damage,
        "last_critical": is_critical,
        "last_action": "attack",
    }


def jrpg_player_defend(battle: Battle) -> Battle:
    """Player defends (reduces incoming damage)"""
    return {
        **battle,
        "player_defending": True,
        "turn": "enemy",
        "last_action": "defend",
    }


def jrpg_player_use_skill(
    battle: Battle, skill_name: str, target_index: int = 0
) -> Battle:
    """Player uses a special skill"""
    skills = {
        "Power Strike": {
            "damage": random.randint(30, 50),
            "target": "single",
            "type": "attack",
        },
        "Multi-Slash": {
            "damage": random.randint(15, 25),
            "target": "all",
            "type": "attack",
        },
        "Heal": {
            "healing": 30,
            "target": "self",
            "type": "heal",
        },
        "Focus": {
            "buff": "damage",
            "amount": 1.5,
            "target": "self",
            "type": "buff",
        },
    }

    skill = skills.get(skill_name)
    if not skill:
        return battle

    new_battle = {
        **battle,
        "turn": "enemy",
        "last_action": "skill",
        "last_skill": skill_name,
    }

    if skill["type"] == "attack":
        if skill["target"] == "all":
            # Attack all enemies
            new_enemies = []
            total_damage = 0
            for enemy in battle["enemies"]:
                enemy_copy = enemy.copy()
                enemy_copy["hp"] -= skill["damage"]
                total_damage += skill["damage"]
                if enemy_copy["hp"] > 0:
                    new_enemies.append(enemy_copy)
            new_battle["enemies"] = new_enemies
            new_battle["last_damage"] = total_damage
        else:
            # Single target
            enemies = battle["enemies"].copy()
            if target_index < len(enemies):
                target = enemies[target_index].copy()
                target["hp"] -= skill["damage"]
                if target["hp"] <= 0:
                    enemies.pop(target_index)
                else:
                    enemies[target_index] = target
                new_battle["enemies"] = enemies
                new_battle["last_damage"] = skill["damage"]

    elif skill["type"] == "heal":
        healed = min(battle["player_max_hp"], battle["player_hp"] + skill["healing"])
        new_battle["player_hp"] = healed
        new_battle["last_healing"] = skill["healing"]

    elif skill["type"] == "buff":
        new_battle["player_buff"] = skill["amount"]
        new_battle["buff_duration"] = 2  # Lasts 2 turns

    return new_battle


def jrpg_enemy_turn(battle: Battle) -> Battle:
    """Enemy AI takes its turn (random attack or defend)"""
    # Random enemy action (for now just attack)
    # Deal 5-15 damage
    damage = random.randint(5, 15)

    # If player defending, reduce damage by 50%
    if battle["player_defending"]:
        damage = damage // 2

    new_hp = battle["player_hp"] - damage

    return {
        **battle,
        "player_hp": new_hp,
        "turn": "player",
        "player_defending": False,  # Reset defending flag
    }


def is_jrpg_battle_won(battle: Battle) -> bool:
    """Check if battle is won (all enemies defeated)"""
    return len(battle["enemies"]) == 0


def is_jrpg_battle_lost(battle: Battle) -> bool:
    """Check if player lost the battle (HP <= 0)"""
    return battle["player_hp"] <= 0


# ============================================================================
# JRPG BOSS SYSTEM (Wave 9)
# ============================================================================


def create_jrpg_boss_battle(wave: int = 9) -> BossBattle:
    """Create a JRPG boss battle instead of regular enemies"""
    boss_hp = 250 + (wave - 9) * 50  # Scales with wave

    return {
        "boss": {
            "hp": boss_hp,
            "max_hp": boss_hp,
            "phase": 1,
            "name": "The Cosmic Tyrant",
            "special_attacks": [
                "Meteor Strike",
                "Dark Pulse",
                "Void Drain",
                "Cosmic Beam",
            ],
        },
        "player_hp": 100,
        "player_max_hp": 100,
        "turn": "player",
        "player_defending": False,
    }


def jrpg_boss_take_damage(boss: Boss, damage: int) -> Boss:
    """Deal damage to JRPG boss"""
    new_hp = max(0, boss["hp"] - damage)
    boss_for_phase = {
        "hp": new_hp,
        "max_hp": boss["max_hp"],
        "phase": 1,
        "name": boss.get("name", ""),
        "special_attacks": boss.get("special_attacks", []),
    }
    new_phase = get_jrpg_boss_phase(boss_for_phase)
    return {
        **boss,
        "hp": new_hp,
        "phase": new_phase,
    }


def get_jrpg_boss_phase(boss: Boss) -> int:
    """Get current JRPG boss phase based on HP"""
    health_percent = boss["hp"] / boss["max_hp"]
    if health_percent > 0.66:
        return 1
    elif health_percent > 0.33:
        return 2
    else:
        return 3


def is_jrpg_boss_alive(boss: Boss) -> bool:
    """Check if JRPG boss is still alive"""
    return boss["hp"] > 0


def get_jrpg_boss_damage_multiplier(phase: int) -> float:
    """Get damage multiplier based on boss phase"""
    multipliers = {1: 1.0, 2: 1.5, 3: 2.0}
    return multipliers.get(phase, 1.0)


def jrpg_boss_special_attack(battle: BossBattle, boss: Boss) -> dict:
    """Boss uses a special attack"""
    # Select random special attack
    attack_name = random.choice(boss["special_attacks"])

    # Base damage 15-30
    base_damage = random.randint(15, 30)

    # Apply phase multiplier
    phase = boss.get("phase", 1)
    multiplier = get_jrpg_boss_damage_multiplier(phase)
    damage = int(base_damage * multiplier)

    # Reduce if player defending
    if battle.get("player_defending", False):
        damage = damage // 2

    return {
        "damage": damage,
        "attack_name": attack_name,
    }
