import random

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


# Combo system
def create_combo_state():
    """Create initial combo state"""
    return {"streak": 0, "timer": 0, "multiplier": 1.0}


def increment_combo_streak(combo, frames=120):
    """Increment streak and reset timer"""
    new_streak = combo["streak"] + 1
    new_multiplier = calculate_combo_multiplier(new_streak)
    return {"streak": new_streak, "timer": frames, "multiplier": new_multiplier}


def calculate_combo_multiplier(streak):
    """Calculate score multiplier based on streak"""
    thresholds = [(50, 5.0), (20, 3.0), (10, 2.0), (5, 1.5), (3, 1.25)]
    for threshold, multiplier in thresholds:
        if streak >= threshold:
            return multiplier
    return 1.0


def apply_combo_to_score(base_points, combo):
    """Apply combo multiplier to base points"""
    return int(base_points * combo["multiplier"])


def tick_combo_timer(combo):
    """Tick down combo timer, reset streak if expired"""
    if combo["timer"] <= 0:
        return {"streak": 0, "timer": 0, "multiplier": 1.0}

    new_timer = combo["timer"] - 1
    if new_timer == 0:
        return {"streak": 0, "timer": 0, "multiplier": 1.0}

    return {**combo, "timer": new_timer}


def get_combo_display_text(combo):
    """Get display text for current combo"""
    streak = combo["streak"]
    if streak < 3:
        return ""
    elif streak < 10:
        return f"{streak}x COMBO!"
    else:
        return f"{streak}x MEGA COMBO!!"


def reset_combo(combo):
    """Reset combo to initial state (used when player gets hit)"""
    return {"streak": 0, "timer": 0, "multiplier": 1.0}


def get_combo_hud_text(combo):
    """Get HUD text for combo counter (always visible)"""
    streak = combo["streak"]
    if streak == 0:
        return "Combo: 0x"
    else:
        multiplier = combo["multiplier"]
        return f"Combo: {streak}x ({multiplier}x)"


def get_combo_timer_percentage(combo):
    """Get combo timer as percentage (0.0 to 1.0) for progress bar"""
    if combo["timer"] == 0:
        return 0.0
    return combo["timer"] / 120.0


def get_combo_timer_color(combo):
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


def get_shopkeeper_inventory(shopkeeper_name):
    """Return which items each shopkeeper sells (shopkeeper-specific inventory)"""
    inventories = {
        "zara": [
            "extra_lives",
            "coin_magnet",
            "lucky_clover",
            "second_chance",
            "tip_jar",
        ],
        "blorp": [
            "shield_generator",
            "phoenix_rebirth",
            "regeneration",
            "invincibility_start",
            "tip_jar",
        ],
        "gleep": [
            "starting_spread",
            "starting_speed",
            "starting_count",
            "piercing_rounds",
            "boss_slayer",
            "tip_jar",
        ],
        "xylara": [
            "bullet_time",
            "rainbow_powerup",
            "ultimate_weapon",
            "time_lord",
            "tip_jar",
        ],
        "boltz": ["revenge_shot", "cosmic_armor", "tip_jar"],
    }
    return inventories.get(shopkeeper_name, [])


def get_shop_items(shopkeeper_name=None):
    """Return dictionary of all shop items with metadata

    Args:
        shopkeeper_name: If provided, only return items this shopkeeper sells
    """
    all_items = {
        "extra_lives": {
            "name": "Extra Life",
            "description": "+1 starting life",
            "base_price": 10,
            "value_multiplier": 1.0,
            "max_level": 5,
            "type": "numeric",
        },
        "starting_spread": {
            "name": "Starting Spread",
            "description": "Start with Spread powerup",
            "base_price": 15,
            "value_multiplier": 1.0,
            "max_level": 3,
            "type": "numeric",
        },
        "starting_speed": {
            "name": "Starting Speed",
            "description": "Start with Speed powerup",
            "base_price": 15,
            "value_multiplier": 1.0,
            "max_level": 3,
            "type": "numeric",
        },
        "starting_count": {
            "name": "Starting Count",
            "description": "Start with Count powerup",
            "base_price": 15,
            "value_multiplier": 1.0,
            "max_level": 3,
            "type": "numeric",
        },
        "coin_magnet": {
            "name": "Coin Magnet",
            "description": "Attract powerups from farther away",
            "base_price": 50,
            "value_multiplier": 1.5,
            "max_level": 3,
            "type": "numeric",
        },
        "shield_generator": {
            "name": "Shield Generator",
            "description": "Start each wave with shield",
            "base_price": 60,
            "value_multiplier": 1.5,
            "max_level": 3,
            "type": "numeric",
        },
        "second_chance": {
            "name": "Second Chance",
            "description": "Survive one lethal hit per run",
            "base_price": 100,
            "value_multiplier": 2.0,
            "max_level": 1,
            "type": "boolean",
        },
        "bullet_time": {
            "name": "Bullet Time",
            "description": "Slow game with SHIFT key",
            "base_price": 80,
            "value_multiplier": 2.0,
            "max_level": 1,
            "type": "boolean",
        },
        "piercing_rounds": {
            "name": "Piercing Rounds",
            "description": "Bullets go through enemies",
            "base_price": 70,
            "value_multiplier": 2.0,
            "max_level": 3,
            "type": "numeric",
        },
        "boss_slayer": {
            "name": "Boss Slayer",
            "description": "Deal 2x damage to bosses",
            "base_price": 200,
            "value_multiplier": 3.0,
            "max_level": 1,
            "type": "boolean",
        },
        "lucky_clover": {
            "name": "Lucky Clover",
            "description": "More coin drops",
            "base_price": 150,
            "value_multiplier": 3.0,
            "max_level": 3,
            "type": "numeric",
        },
        "regeneration": {
            "name": "Regeneration",
            "description": "Gain +1 life every 5 waves",
            "base_price": 300,
            "value_multiplier": 3.0,
            "max_level": 1,
            "type": "boolean",
        },
        "invincibility_start": {
            "name": "Invincibility Start",
            "description": "Invincible at wave start",
            "base_price": 180,
            "value_multiplier": 3.0,
            "max_level": 3,
            "type": "numeric",
        },
        "revenge_shot": {
            "name": "Revenge Shot",
            "description": "Auto-fire when hit",
            "base_price": 250,
            "value_multiplier": 3.0,
            "max_level": 1,
            "type": "boolean",
        },
        "rainbow_powerup": {
            "name": "Rainbow Powerup",
            "description": "Get all powerup types at once",
            "base_price": 800,
            "value_multiplier": 5.0,
            "max_level": 1,
            "type": "boolean",
        },
        "phoenix_rebirth": {
            "name": "Phoenix Rebirth",
            "description": "Auto-revive once per run",
            "base_price": 500,
            "value_multiplier": 5.0,
            "max_level": 3,
            "type": "numeric",
        },
        "time_lord": {
            "name": "Time Lord",
            "description": "Start with higher wave rewards",
            "base_price": 1000,
            "value_multiplier": 5.0,
            "max_level": 3,
            "type": "numeric",
        },
        "ultimate_weapon": {
            "name": "Ultimate Weapon",
            "description": "Bullets explode on impact",
            "base_price": 1500,
            "value_multiplier": 5.0,
            "max_level": 1,
            "type": "boolean",
        },
        "cosmic_armor": {
            "name": "Cosmic Armor",
            "description": "Immune to control inversion",
            "base_price": 600,
            "value_multiplier": 5.0,
            "max_level": 1,
            "type": "boolean",
        },
        "tip_jar": {
            "name": "Tip Jar",
            "description": "Leave a tip! (Builds relationship)",
            "base_price": 20,
            "value_multiplier": 1.0,
            "max_level": 999,  # Infinite purchases!
            "type": "numeric",
        },
    }

    # If shopkeeper specified, filter to only their items
    if shopkeeper_name:
        inventory = get_shopkeeper_inventory(shopkeeper_name)
        return {key: all_items[key] for key in inventory if key in all_items}

    return all_items


def get_upgrade_price(upgrade_key, current_level):
    """Calculate price for upgrade using exponential scaling formula"""
    import math

    items = get_shop_items()
    if upgrade_key not in items:
        return 0

    item = items[upgrade_key]
    base_price = item["base_price"]
    value_mult = item["value_multiplier"]

    # Formula: base_price * (1.5 ^ current_level) * value_multiplier
    price = base_price * math.pow(1.5, current_level) * value_mult
    return int(round(price))


def can_purchase_upgrade(player_data, upgrade_key):
    """Check if player can afford and hasn't maxed upgrade"""
    items = get_shop_items()
    if upgrade_key not in items:
        return False

    item = items[upgrade_key]
    upgrades = player_data.get("permanent_upgrades", {})
    current_level = upgrades.get(upgrade_key, 0 if item["type"] == "numeric" else False)

    # Check if maxed
    if item["type"] == "boolean" and current_level is True:
        return False
    if item["type"] == "numeric" and current_level >= item["max_level"]:
        return False

    # Check if can afford
    price = get_upgrade_price(upgrade_key, current_level)
    return player_data.get("total_coins", 0) >= price


def purchase_upgrade(player_data, upgrade_key, shopkeeper_name):
    """Purchase an upgrade, deduct coins, update shopkeeper relationship"""
    items = get_shop_items()
    if upgrade_key not in items:
        return {"success": False, "message": "Unknown upgrade"}

    item = items[upgrade_key]
    upgrades = player_data.get("permanent_upgrades", {})
    current_level = upgrades.get(upgrade_key, 0 if item["type"] == "numeric" else False)

    # Check if maxed
    if item["type"] == "boolean" and current_level is True:
        return {"success": False, "message": "Already owned (max level)"}
    if item["type"] == "numeric" and current_level >= item["max_level"]:
        return {"success": False, "message": "Already at max level"}

    # Check if can afford
    price = get_upgrade_price(upgrade_key, current_level)
    if player_data.get("total_coins", 0) < price:
        return {"success": False, "message": "Insufficient coins"}

    # Perform purchase
    new_level = True if item["type"] == "boolean" else current_level + 1
    new_upgrades = {**upgrades, upgrade_key: new_level}

    # Update shopkeeper relationship
    relationships = player_data.get("shopkeeper_relationships", {})
    shopkeeper_data = relationships.get(
        shopkeeper_name, {"hearts": 0, "romanced": False, "coins_spent": 0}
    )
    new_coins_spent = shopkeeper_data.get("coins_spent", 0) + price
    new_shopkeeper_data = {**shopkeeper_data, "coins_spent": new_coins_spent}
    new_relationships = {**relationships, shopkeeper_name: new_shopkeeper_data}

    # Create updated player data
    updated_data = {
        **player_data,
        "total_coins": player_data["total_coins"] - price,
        "lifetime_coins_spent": player_data.get("lifetime_coins_spent", 0) + price,
        "permanent_upgrades": new_upgrades,
        "shopkeeper_relationships": new_relationships,
    }

    return {"success": True, "player_data": updated_data, "price": price}


def get_shopkeeper_names():
    """Return list of all shopkeeper names"""
    return ["zara", "blorp", "gleep", "xylara", "boltz"]


def select_random_shopkeeper():
    """Randomly select a shopkeeper for this shop visit"""
    import random

    return random.choice(get_shopkeeper_names())


def get_shopkeeper_dialogue(shopkeeper_name, hearts=0):
    """Get dialogue based on shopkeeper and relationship level"""
    dialogues = {
        "zara": {
            0: "Back so soon? The void doesn't forgive, but I do! 💙",
            1: "Hey, you're becoming a regular around here!",
            2: "I look forward to seeing you... I mean, your coins! 😊",
            3: "You know, you're pretty skilled out there...",
            4: "I've been thinking about you between runs... 💕",
            5: "Every time you leave, I count the seconds until you return! 💖",
        },
        "blorp": {
            0: "Ah, another valiant attempt! Care for an upgrade, dear warrior?",
            1: "Splendid to see you again, my good fellow!",
            2: "Your persistence is quite admirable, I must say!",
            3: "I do believe you're becoming my favorite customer!",
            4: "Between you and me, I wait eagerly for your visits! 💕",
            5: "My dear friend, you've stolen this old octopus's heart! 💖",
        },
        "gleep": {
            0: "Oh great, you again. How'd you die THIS time? 🙄",
            1: "Well well, look who's back for more punishment.",
            2: "I guess you're not completely terrible...",
            3: "Okay fine, maybe you're actually kind of good at this.",
            4: "Don't tell anyone, but... I might actually like you. 💕",
            5: "Ugh, why do I care so much when you don't come back?! 💖",
        },
        "xylara": {
            0: "The stars foretold your return... and your need for upgrades.",
            1: "The cosmic threads bind us together, traveler.",
            2: "I have seen your future... it involves more shopping.",
            3: "Destiny brings you to me again and again...",
            4: "The universe whispers your name to me in dreams... 💕",
            5: "We are bound by fate itself, my starlit love! 💖",
        },
        "boltz": {
            0: "BEEP BOOP! Welcome back, pilot! *COIN DETECTED* 🤖",
            1: "SYSTEM ALERT: Favorite customer detected! BEEP!",
            2: "CALCULATING... You are 47% more awesome than average!",
            3: "FRIENDSHIP PROTOCOLS: ENGAGED! You're my best friend! BEEP!",
            4: "ERROR: Heart.exe has started running... Is this love? 💕",
            5: "CRITICAL: I love you! *SYSTEM OVERLOAD* BEEP BOOP! 💖",
        },
    }

    # Get dialogue for current heart level
    shopkeeper_dialogues = dialogues.get(shopkeeper_name, dialogues["zara"])
    # Cap at max dialogue level
    dialogue_level = min(hearts, 5)
    return shopkeeper_dialogues.get(dialogue_level, shopkeeper_dialogues[0])


def get_shopkeeper_info(shopkeeper_name):
    """Get full name and description for shopkeeper"""
    info = {
        "zara": {
            "full_name": "Zara the Cosmic Merchant",
            "personality": "Enthusiastic, loves haggling",
            "species": "Cyan alien with 4 arms",
        },
        "blorp": {
            "full_name": "Blorp the Tentacled Trader",
            "personality": "Sophisticated, British vibes",
            "species": "Purple octopus with monocle",
        },
        "gleep": {
            "full_name": "Gleep the Tiny Tyrant",
            "personality": "Sassy, sarcastic",
            "species": "Small green alien on tall stool",
        },
        "xylara": {
            "full_name": "Xylara the Mysterious",
            "personality": "Mystical, cryptic",
            "species": "Hooded figure with glowing eyes",
        },
        "boltz": {
            "full_name": "Boltz the RoboMerchant",
            "personality": "Cheerful, overly helpful",
            "species": "Friendly robot with antenna",
        },
    }
    return info.get(shopkeeper_name, info["zara"])


def calculate_hearts(coins_spent):
    """Calculate heart level based on coins spent (20 coins = 1 heart, max 5)"""
    hearts = coins_spent // 20
    return min(hearts, 5)


def update_shopkeeper_hearts(relationship, coins_spent):
    """Update shopkeeper relationship with new coins spent total"""
    new_hearts = calculate_hearts(coins_spent)
    return {**relationship, "hearts": new_hearts, "coins_spent": coins_spent}


def is_romance_unlocked(relationship):
    """Check if romance is unlocked (5 hearts)"""
    return relationship.get("hearts", 0) >= 5


def unlock_romance(relationship):
    """Unlock romance for shopkeeper"""
    return {**relationship, "romanced": True}


def get_romance_bonus(shopkeeper_name):
    """Get the romance bonus for each shopkeeper"""
    bonuses = {
        "zara": {
            "type": "discount",
            "value": 0.10,
            "description": "10% discount on all purchases",
        },
        "blorp": {
            "type": "free_revive",
            "value": 1,
            "description": "Free revive once per run",
        },
        "gleep": {
            "type": "starting_powerup",
            "value": 1,
            "description": "Start with +1 random powerup",
        },
        "xylara": {
            "type": "boss_preview",
            "value": True,
            "description": "See next boss traits",
        },
        "boltz": {
            "type": "double_coins",
            "value": 2.0,
            "description": "Coins worth 2x during gameplay",
        },
    }
    return bonuses.get(shopkeeper_name, bonuses["zara"])


def apply_romance_discount(price, shopkeeper_name, romanced):
    """Apply discount if shopkeeper is Zara and romanced"""
    if shopkeeper_name == "zara" and romanced:
        return int(price * 0.9)  # 10% discount
    return price


def get_dating_choices(shopkeeper_name):
    """Get dating location choices for shopkeeper"""
    # Each choice has different heart gains based on shopkeeper preference
    preferences = {
        "zara": {
            "void_edge": 2,
            "arcade": 1,
            "battle": 1,
            "vault": 2,
        },  # Loves romance and money
        "blorp": {
            "void_edge": 2,
            "arcade": 1,
            "battle": 1,
            "vault": 1,
        },  # Loves sophistication
        "gleep": {"void_edge": 1, "arcade": 2, "battle": 2, "vault": 1},  # Loves action
        "xylara": {
            "void_edge": 2,
            "arcade": 1,
            "battle": 1,
            "vault": 1,
        },  # Loves mysticism
        "boltz": {"void_edge": 1, "arcade": 2, "battle": 1, "vault": 1},  # Loves fun
    }

    prefs = preferences.get(shopkeeper_name, preferences["zara"])

    return [
        {
            "key": "void_edge",
            "text": "The Void's Edge (Romantic stargazing)",
            "hearts_gained": prefs["void_edge"],
        },
        {
            "key": "arcade",
            "text": "The Arcade (Fun and games)",
            "hearts_gained": prefs["arcade"],
        },
        {
            "key": "battle",
            "text": "Battle Simulation (Show off skills)",
            "hearts_gained": prefs["battle"],
        },
        {
            "key": "vault",
            "text": "Coin Vault (They love money!)",
            "hearts_gained": prefs["vault"],
        },
    ]


# ============================================================================
# SECTOR SYSTEM
# ============================================================================


def get_sector_from_wave(wave_number):
    """Calculate which sector (1-3) based on wave number

    New structure: 2 regular waves + 1 boss per sector
    Sector 1 (Invaders): Waves 1, 2, 3 (boss)
    Sector 2 (Sidescroll): Waves 4, 5, 6 (boss)
    Sector 3 (JRPG): Waves 7, 8, 9 (boss)
    """
    if wave_number <= 3:
        return 1
    elif wave_number <= 6:
        return 2
    elif wave_number <= 9:
        return 3
    else:
        return 3  # After game complete


def is_sector_boss(wave_number):
    """Check if this wave is a sector-ending boss (waves 3, 6, 9)"""
    return wave_number in [3, 6, 9]


def is_boss_wave(wave_number):
    """Alias for is_sector_boss for backwards compatibility"""
    return is_sector_boss(wave_number)


def get_sector_mode(sector_number):
    """Get gameplay mode for sector"""
    modes = {1: "invaders", 2: "sidescroll", 3: "jrpg"}
    return modes.get(sector_number, "invaders")


def is_game_complete(wave_number):
    """Check if player has completed all 3 sectors (9 waves total)"""
    return wave_number > 9


def get_next_wave_content(wave_number):
    """Determine what content to spawn for a given wave number

    Structure per sector:
    - Waves 1-2, 4-5, 7-8: Regular mode content
    - Waves 3, 6, 9: Boss in that mode
    Then repeat for next sector
    """
    if wave_number > 9:
        return {"type": "complete"}

    sector = get_sector_from_wave(wave_number)
    mode = get_sector_mode(sector)

    # Waves 3, 6, 9 are boss waves (but not wave 0)
    if wave_number > 0 and wave_number % 3 == 0:
        return {"type": "boss", "mode": mode}
    else:
        return {"type": mode, "mode": mode}


# ============================================================================
# SIDESCROLL ENHANCEMENTS (Obstacles & Boss)
# ============================================================================


def create_sidescroll_obstacle(x, y, obstacle_type="asteroid"):
    """Create an environmental hazard for sidescroll mode"""
    import random

    return {
        "x": x,
        "y": y,
        "type": obstacle_type,
        "speed": random.randint(2, 4),
    }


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
# JRPG COMBAT SYSTEM
# ============================================================================


def get_jrpg_player_max_hp(player):
    """Get player's max HP for JRPG battles (base 100)"""
    return 100


def create_jrpg_battle(wave_number):
    """Create a JRPG battle with 3 enemies"""
    import random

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


def jrpg_player_attack(battle, target_index):
    """Player attacks a specific enemy with critical hit chance"""
    import random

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


def jrpg_player_defend(battle):
    """Player defends (reduces incoming damage)"""
    return {
        **battle,
        "player_defending": True,
        "turn": "enemy",
        "last_action": "defend",
    }


def jrpg_player_use_skill(battle, skill_name, target_index=0):
    """Player uses a special skill"""
    import random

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


def jrpg_enemy_turn(battle):
    """Enemy AI takes its turn (random attack or defend)"""
    import random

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


def is_jrpg_battle_won(battle):
    """Check if battle is won (all enemies defeated)"""
    return len(battle["enemies"]) == 0


def is_jrpg_battle_lost(battle):
    """Check if player lost the battle (HP <= 0)"""
    return battle["player_hp"] <= 0


# ============================================================================
# JRPG BOSS SYSTEM (Wave 9)
# ============================================================================


def create_jrpg_boss_battle(wave=9):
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


def jrpg_boss_take_damage(boss, damage):
    """Deal damage to JRPG boss"""
    new_hp = max(0, boss["hp"] - damage)
    new_phase = get_jrpg_boss_phase({"hp": new_hp, "max_hp": boss["max_hp"]})
    return {
        **boss,
        "hp": new_hp,
        "phase": new_phase,
    }


def get_jrpg_boss_phase(boss):
    """Get current JRPG boss phase based on HP"""
    health_percent = boss["hp"] / boss["max_hp"]
    if health_percent > 0.66:
        return 1
    elif health_percent > 0.33:
        return 2
    else:
        return 3


def is_jrpg_boss_alive(boss):
    """Check if JRPG boss is still alive"""
    return boss["hp"] > 0


def get_jrpg_boss_damage_multiplier(phase):
    """Get damage multiplier based on boss phase"""
    multipliers = {1: 1.0, 2: 1.5, 3: 2.0}
    return multipliers.get(phase, 1.0)


def jrpg_boss_special_attack(battle, boss):
    """Boss uses a special attack"""
    import random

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
