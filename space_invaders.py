import random

PLAYER_SPEED = 5
BULLET_SPEED = 10
ALIEN_SPEED = 5
ALIEN_DROP = 20
COLLISION_DISTANCE = 30
POWERUP_DROP_CHANCE = 0.05
POWERUP_SPEED = 2
BOSS_HEALTH = 50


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
    health_map = {"basic": 1, "shooter": 1, "tank": 3}
    return health_map.get(alien_type, 1)


def get_alien_shoot_chance(alien, wave):
    """Get shooting chance for alien based on type and wave"""
    alien_type = alien.get("type", "basic")

    # Base chances per type (much lower than before!)
    base_chances = {
        "basic": 0.001,  # 0.1% per frame
        "shooter": 0.005,  # 0.5% per frame
        "tank": 0.0005,  # 0.05% per frame (rarely shoots)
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
                # Front row: mix of shooters and basic
                alien_type = random.choice(["basic", "shooter"])
            elif row == 1:
                # Middle row: mostly basic
                alien_type = random.choice(["basic", "basic", "shooter"])
            else:
                # Back row: tanks and basic
                alien_type = random.choice(["basic", "tank"])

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
    return [{"x": alien["x"] + dx, "y": alien["y"] + dy} for alien in aliens]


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


# Powerup functionality
def create_powerup(x, y, powerup_type):
    return {"x": x, "y": y, "type": powerup_type}


def move_powerup(powerup):
    return {**powerup, "y": powerup["y"] - POWERUP_SPEED}


def should_drop_powerup():
    return random.random() < POWERUP_DROP_CHANCE


def apply_powerup(player, powerup):
    powerups = player.get("powerups", {})
    powerup_type = powerup["type"]
    current_level = powerups.get(powerup_type, 0)
    # Cap at level 3
    new_level = min(current_level + 1, 3)
    new_powerups = {**powerups, powerup_type: new_level}
    return {**player, "powerups": new_powerups}


def are_all_powerups_maxed(player):
    """Check if all 3 powerup types are at level 3"""
    powerups = player.get("powerups", {})
    return (
        powerups.get("count", 0) >= 3
        and powerups.get("spread", 0) >= 3
        and powerups.get("speed", 0) >= 3
    )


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


def is_boss_wave(wave_number):
    return wave_number > 0 and wave_number % 2 == 0


def should_alien_shoot(alien, wave):
    """Aliens shoot based on their type and wave"""
    import random

    chance = get_alien_shoot_chance(alien, wave)
    return random.random() < chance
