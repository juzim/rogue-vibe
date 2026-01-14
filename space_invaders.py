import random

# Import JRPG functions from domain module
from domain.jrpg import (  # type: ignore
    get_jrpg_player_max_hp,
    create_jrpg_battle,
    jrpg_player_attack,
    jrpg_player_defend,
    jrpg_player_use_skill,
    jrpg_enemy_turn,
    is_jrpg_battle_won,
    is_jrpg_battle_lost,
    create_jrpg_boss_battle,
    jrpg_boss_take_damage,
    get_jrpg_boss_phase,
    is_jrpg_boss_alive,
    get_jrpg_boss_damage_multiplier,
    jrpg_boss_special_attack,
)

# Import Sidescroll functions from domain module
from domain.sidescroll import (  # type: ignore
    create_combo_state,
    increment_combo_streak,
    calculate_combo_multiplier,  # Used internally and in tests
    apply_combo_to_score,
    tick_combo_timer,
    get_combo_display_text,
    reset_combo,
    get_combo_hud_text,
    get_combo_timer_percentage,
    get_combo_timer_color,
    create_sidescroll_obstacle,
    move_sidescroll_obstacle,
    create_sidescroll_boss,
    damage_sidescroll_boss,
    is_sidescroll_boss_alive,
    get_sidescroll_boss_phase,
    update_sidescroll_boss_position,
)

# Import Shop functions from domain module
from domain.shop import (  # type: ignore
    get_shopkeeper_inventory,
    get_shop_items,
    get_upgrade_price,
    can_purchase_upgrade,
    purchase_upgrade,
    get_shopkeeper_names,
    select_random_shopkeeper,
    get_shopkeeper_dialogue,
    get_shopkeeper_info,
    calculate_hearts,
    update_shopkeeper_hearts,
    is_romance_unlocked,
    unlock_romance,
    get_romance_bonus,
    apply_romance_discount,
    get_dating_choices,
)

# Import Match-3 functions from domain module
from domain.match3 import (  # type: ignore
    create_board,
    swap_gems,
    can_swap,
    find_matches,
    remove_gems,
    apply_gravity,
    refill_board,
    calculate_match_score,
    add_score,
    create_match3_boss,
    damage_boss_with_match,
    is_match3_boss_alive,
    is_board_complete,
    process_cascade,
    process_all_cascades,
)

PLAYER_SPEED = 5
BULLET_SPEED = 10
ALIEN_SPEED = 5
ALIEN_DROP = 20
COLLISION_DISTANCE = 30
COIN_DROP_CHANCE = 1.0  # 100% drop rate - enemies always drop coins
COIN_SPEED = 2
BOSS_HEALTH = 30  # Reduced for better gameplay balance


def create_player_ship():
    return {"x": 400, "y": 50}


def move_player_left(player):
    return {**player, "x": player["x"] - PLAYER_SPEED}


def move_player_right(player):
    return {**player, "x": player["x"] + PLAYER_SPEED}


def create_bullet(player):
    return {"x": player["x"], "y": player["y"]}


def move_bullet(bullet):
    return {"x": bullet["x"], "y": bullet["y"] + BULLET_SPEED}


def get_alien_base_health(alien_type):
    """Get base health multiplier for alien type"""
    health_map = {"basic": 1, "shooter": 1, "tank": 3, "bouncer": 2}
    return health_map.get(alien_type, 1)


def get_alien_shoot_chance(alien, wave):
    """Get shooting chance for alien based on type and wave"""
    alien_type = alien.get("type", "basic")

    # Base chances per type (much lower than before!)
    base_chances = {
        "basic": 0.001,  # 0.1% per frame
        "shooter": 0.005,  # 0.5% per frame
        "tank": 0.0005,  # 0.05% per frame (rarely shoots)
        "bouncer": 0.003,  # 0.3% per frame
    }

    base_chance = base_chances.get(alien_type, 0.001)
    # Increase slightly with wave, but cap it
    return min(base_chance * (1 + wave * 0.2), base_chance * 3)


def create_alien_grid(wave=1):
    """Create alien grid with health based on wave number and different types"""
    aliens = []
    import random

    alien_types = ["basic", "shooter", "tank"]

    for row in range(3):
        for col in range(8):
            # Mix of alien types
            if row == 0:
                # Front row: mix of shooters, bouncers, and basic
                alien_type = random.choice(["basic", "shooter", "bouncer"])
            elif row == 1:
                # Middle row: mostly basic with some bouncers
                alien_type = random.choice(["basic", "basic", "shooter", "bouncer"])
            else:
                # Back row: tanks and basic
                alien_type = random.choice(["basic", "tank", "bouncer"])

            # Health grows exponentially with wave and type
            base_health = 2 ** (wave - 1)
            type_multiplier = get_alien_base_health(alien_type)
            health = base_health * type_multiplier

            alien = {
                "x": 100 + col * 80,
                "y": 500 - row * 50,
                "health": health,
                "type": alien_type,
            }
            aliens.append(alien)
    return aliens


def _move_aliens(aliens, dx, dy):
    """Helper function to move aliens by delta x and delta y"""
    return [{**alien, "x": alien["x"] + dx, "y": alien["y"] + dy} for alien in aliens]


def move_aliens_right(aliens):
    return _move_aliens(aliens, ALIEN_SPEED, 0)


def move_aliens_left(aliens):
    return _move_aliens(aliens, -ALIEN_SPEED, 0)


def move_aliens_down(aliens):
    return _move_aliens(aliens, 0, -ALIEN_DROP)


def check_collision(obj1, obj2):
    dx = obj1["x"] - obj2["x"]
    dy = obj1["y"] - obj2["y"]
    distance = (dx * dx + dy * dy) ** 0.5
    return distance < COLLISION_DISTANCE


def create_score():
    return 0


def increase_score(score, points):
    return score + points


# Boss functionality
BOSS_TRAIT_POOL = [
    "laser_beam",  # Long continuous laser
    "homing_missiles",  # Slow homing missiles
    "rush_attack",  # Fast dash toward player
    "spread_shot",  # Shoots bullets in spread pattern
    "shield",  # Temporary invulnerability
    "teleport",  # Randomly teleports
    "minion_spawn",  # Spawns small aliens
    "rapid_fire",  # Shoots many bullets quickly
    "emp_blast",  # Disables player shooting temporarily
    "gravity_well",  # Pulls player bullets toward it
]


def create_boss():
    return {"x": 400, "y": 500, "health": BOSS_HEALTH}


def damage_boss(boss, damage):
    return {**boss, "health": boss["health"] - damage}


def is_boss_alive(boss):
    return boss["health"] > 0


def get_boss_trait_pool():
    return BOSS_TRAIT_POOL


def assign_boss_traits(boss):
    traits = random.sample(BOSS_TRAIT_POOL, 3)
    return {**boss, "traits": traits}


# Coin drop functionality (replaces powerups)
def should_drop_coin():
    """Coins always drop from enemies (100% rate)"""
    return random.random() < COIN_DROP_CHANCE


def move_coin(coin):
    """Move coin down the screen"""
    return {**coin, "y": coin["y"] - COIN_SPEED}


def create_coin(x, y):
    """Create a coin powerup"""
    return {"x": x, "y": y, "type": "coin"}


def collect_coin(player):
    """Add coin to player's coin count"""
    coins = player.get("coins", 0)
    return {**player, "coins": coins + 1}


# Wave system
def create_wave_counter():
    return 0


def increment_wave(waves):
    return waves + 1


def should_alien_shoot(alien, wave):
    """Aliens shoot based on their type and wave"""
    import random

    chance = get_alien_shoot_chance(alien, wave)
    return random.random() < chance


# Combo system - Now imported from domain.sidescroll
# All combo functions have been moved to domain/sidescroll.py


def create_inverted_bullet(x, y):
    """Create a bullet that inverts player controls when it hits"""
    return {"x": x, "y": y, "enemy": True, "inverts_controls": True}


def apply_control_inversion(player, duration):
    """Apply control inversion to player for specified duration (frames)"""
    return {**player, "controls_inverted": True, "inversion_timer": duration}


def tick_inversion_timer(player):
    """Tick down the inversion timer and remove inversion when it expires"""
    if player["inversion_timer"] <= 0:
        return player

    new_timer = player["inversion_timer"] - 1
    return {**player, "inversion_timer": new_timer, "controls_inverted": new_timer > 0}


def get_default_player_data():
    """Return default player data structure for new saves"""
    return {
        "total_coins": 0,
        "lifetime_coins_spent": 0,
        "permanent_upgrades": {
            "extra_lives": 0,
            "starting_spread": 0,
            "starting_speed": 0,
            "starting_count": 0,
            "coin_magnet": 0,
            "shield_generator": 0,
            "second_chance": False,
            "bullet_time": False,
            "piercing_rounds": 0,
            "boss_slayer": False,
            "lucky_clover": 0,
            "regeneration": False,
            "invincibility_start": 0,
            "revenge_shot": False,
            "rainbow_powerup": False,
            "phoenix_rebirth": 0,
            "time_lord": 0,
            "ultimate_weapon": False,
            "cosmic_armor": False,
            "shopkeeper_blessing": None,
        },
        "shopkeeper_relationships": {
            "zara": {"hearts": 0, "romanced": False, "coins_spent": 0},
            "blorp": {"hearts": 0, "romanced": False, "coins_spent": 0},
            "gleep": {"hearts": 0, "romanced": False, "coins_spent": 0},
            "xylara": {"hearts": 0, "romanced": False, "coins_spent": 0},
            "boltz": {"hearts": 0, "romanced": False, "coins_spent": 0},
        },
        "stats": {
            "total_runs": 0,
            "highest_wave": 0,
            "total_kills": 0,
            "bosses_defeated": 0,
            "deaths": 0,
        },
    }


def save_player_data(data, filepath="save_data.json"):
    """Save player data to JSON file"""
    import json

    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)


def load_player_data(filepath="save_data.json"):
    """Load player data from JSON file, return default if not found"""
    import json
    import os

    if not os.path.exists(filepath):
        return get_default_player_data()

    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return get_default_player_data()


def award_wave_completion_coins(player_data):
    """Award 1 coin for completing a wave"""
    return {**player_data, "total_coins": player_data["total_coins"] + 1}


def award_boss_defeat_coins(player_data):
    """Award 5 coins for defeating a boss and increment boss counter"""
    stats = player_data.get("stats", {})
    updated_stats = {**stats, "bosses_defeated": stats.get("bosses_defeated", 0) + 1}
    return {
        **player_data,
        "total_coins": player_data["total_coins"] + 5,
        "stats": updated_stats,
    }


def get_session_coins(player_data, initial_coins):
    """Calculate coins earned this session"""
    return player_data["total_coins"] - initial_coins


def create_player_with_lives(base_lives=3, extra_lives=0):
    """Create player with lives based on upgrades"""
    return {
        "x": 400,
        "y": 50,
        "lives": base_lives + extra_lives,
        "invincible_frames": 0,
        "controls_inverted": False,
        "inversion_timer": 0,
        "powerups": {},
        "coins": 0,
    }


def lose_life(player):
    """Decrease player lives by 1"""
    return {**player, "lives": player["lives"] - 1}


def is_player_alive(player):
    """Check if player has lives remaining"""
    return player["lives"] > 0


def respawn_player(player):
    """Respawn player at current position with invincibility frames"""
    return {
        **player,
        "controls_inverted": False,
        "inversion_timer": 0,
        "invincible_frames": 120,  # 2 seconds at 60fps
    }


def tick_invincibility(player):
    """Tick down invincibility frames"""
    frames = player.get("invincible_frames", 0)
    if frames > 0:
        return {**player, "invincible_frames": frames - 1}
    return player


def is_player_invincible(player):
    """Check if player is currently invincible"""
    return player.get("invincible_frames", 0) > 0


# Shop functions - Now imported from domain.shop
# All shop-related functions have been moved to domain/shop.py


# ============================================================================
# SECTOR SYSTEM - Dynamically based on game architecture
# ============================================================================

# Import section registry to make system extensible
from game_architecture import SectionRegistry  # type: ignore

# Cache the sections for performance
_SECTIONS_CACHE = None


def _get_sections():
    """Get all sections from registry (cached)"""
    global _SECTIONS_CACHE
    if _SECTIONS_CACHE is None:
        _SECTIONS_CACHE = SectionRegistry.get_all_sections()
    return _SECTIONS_CACHE


def get_total_sectors():
    """Get total number of sectors from architecture"""
    return len(_get_sections())


def get_waves_per_sector():
    """Get waves per sector (2 regular + 1 boss = 3)"""
    return 3  # Standard: 2 levels + 1 boss


def get_total_waves():
    """Get total waves in a complete loop"""
    return get_total_sectors() * get_waves_per_sector()


def get_sector_from_wave(wave_number):
    """Calculate which sector based on wave number (dynamically)

    Automatically adapts to number of sections in game architecture
    """
    waves_per_sector = get_waves_per_sector()
    sector = ((wave_number - 1) // waves_per_sector) + 1
    total_sectors = get_total_sectors()

    # Cap at max sectors
    return min(sector, total_sectors)


def is_sector_boss(wave_number):
    """Check if this wave is a sector-ending boss (every 3rd wave)"""
    waves_per_sector = get_waves_per_sector()
    return wave_number > 0 and wave_number % waves_per_sector == 0


def is_boss_wave(wave_number):
    """Alias for is_sector_boss for backwards compatibility"""
    return is_sector_boss(wave_number)


def get_sector_mode(sector_number):
    """Get gameplay mode for sector (from architecture)"""
    sections = _get_sections()
    if 1 <= sector_number <= len(sections):
        return sections[sector_number - 1].genre
    return "invaders"  # Default fallback


def is_game_complete(wave_number):
    """Check if player has completed all sectors"""
    return wave_number > get_total_waves()


def get_next_wave_content(wave_number):
    """Determine what content to spawn for a given wave number

    Dynamically adapts to number of sections in architecture
    """
    total_waves = get_total_waves()

    if wave_number > total_waves:
        return {"type": "complete"}

    sector = get_sector_from_wave(wave_number)
    mode = get_sector_mode(sector)

    # Every 3rd wave is a boss
    if is_sector_boss(wave_number):
        return {"type": "boss", "mode": mode}
    else:
        return {"type": mode, "mode": mode}


# ============================================================================
# SIDESCROLL ENHANCEMENTS - Now imported from domain.sidescroll
# ============================================================================
# All sidescroll functions have been moved to domain/sidescroll.py


def move_sidescroll_obstacle(obstacle):
    """Move obstacle left (same direction as enemies)"""
    return {**obstacle, "x": obstacle["x"] - obstacle["speed"]}


def create_sidescroll_boss(wave=6):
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


def damage_sidescroll_boss(boss, damage):
    """Damage the sidescroll boss"""
    return {**boss, "health": max(0, boss["health"] - damage)}


def is_sidescroll_boss_alive(boss):
    """Check if sidescroll boss is still alive"""
    return boss["health"] > 0


def get_sidescroll_boss_phase(boss):
    """Get current boss phase based on health percentage"""
    health_percent = boss["health"] / boss["max_health"]
    if health_percent > 0.66:
        return 1
    elif health_percent > 0.33:
        return 2
    else:
        return 3


def update_sidescroll_boss_position(boss, frames_elapsed=1):
    """Update boss position with wave movement pattern"""
    import math

    # Sine wave movement (use frames_elapsed for time-based movement)
    new_timer = boss["movement_timer"] + frames_elapsed
    y_offset = math.sin(new_timer * 0.05) * 100
    new_y = 300 + y_offset  # Center at 300, wave up/down

    # Slowly move toward player
    phase = get_sidescroll_boss_phase(boss)
    x_movement = -0.5 * frames_elapsed if phase >= 2 else 0  # Moves forward in phase 2+

    return {
        **boss,
        "y": new_y,
        "x": boss["x"] + x_movement,
        "movement_timer": new_timer,
        "phase": phase,
    }


# ============================================================================
# JRPG COMBAT SYSTEM - Now imported from domain.jrpg
# ============================================================================
# All JRPG functions have been moved to domain/jrpg.py for better organization
