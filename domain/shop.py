"""Shop and Economy System - Domain Logic

This module contains all shop, upgrade, and relationship mechanics including:
- Shop items and inventory management
- Upgrade purchase and pricing system
- Shopkeeper relationships and romance system
- Dating mini-game mechanics
"""

import math
import random
from typing import Any, Dict, List, Optional


# Type aliases
PlayerData = Dict[str, Any]
ShopItem = Dict[str, Any]
Relationship = Dict[str, Any]


# ============================================================================
# SHOP INVENTORY MANAGEMENT
# ============================================================================


def get_shopkeeper_inventory(shopkeeper_name: str) -> List[str]:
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


def get_shop_items(shopkeeper_name: Optional[str] = None) -> Dict[str, ShopItem]:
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


# ============================================================================
# UPGRADE PRICING AND PURCHASE
# ============================================================================


def get_upgrade_price(upgrade_key: str, current_level: int) -> int:
    """Calculate price for upgrade using exponential scaling formula"""
    items = get_shop_items()
    if upgrade_key not in items:
        return 0

    item = items[upgrade_key]
    base_price = item["base_price"]
    value_mult = item["value_multiplier"]

    # Formula: base_price * (1.5 ^ current_level) * value_multiplier
    price = base_price * math.pow(1.5, current_level) * value_mult
    return int(round(price))


def can_purchase_upgrade(player_data: PlayerData, upgrade_key: str) -> bool:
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


def purchase_upgrade(
    player_data: PlayerData, upgrade_key: str, shopkeeper_name: str
) -> Dict[str, Any]:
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


# ============================================================================
# SHOPKEEPER MANAGEMENT
# ============================================================================


def get_shopkeeper_names() -> List[str]:
    """Return list of all shopkeeper names"""
    return ["zara", "blorp", "gleep", "xylara", "boltz"]


def select_random_shopkeeper() -> str:
    """Randomly select a shopkeeper for this shop visit"""
    return random.choice(get_shopkeeper_names())


def get_shopkeeper_dialogue(shopkeeper_name: str, hearts: int = 0) -> str:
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


def get_shopkeeper_info(shopkeeper_name: str) -> Dict[str, str]:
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


# ============================================================================
# RELATIONSHIP AND ROMANCE SYSTEM
# ============================================================================


def calculate_hearts(coins_spent: int) -> int:
    """Calculate heart level based on coins spent (20 coins = 1 heart, max 5)"""
    hearts = coins_spent // 20
    return min(hearts, 5)


def update_shopkeeper_hearts(
    relationship: Relationship, coins_spent: int
) -> Relationship:
    """Update shopkeeper relationship with new coins spent total"""
    new_hearts = calculate_hearts(coins_spent)
    return {**relationship, "hearts": new_hearts, "coins_spent": coins_spent}


def is_romance_unlocked(relationship: Relationship) -> bool:
    """Check if romance is unlocked (5 hearts)"""
    return relationship.get("hearts", 0) >= 5


def unlock_romance(relationship: Relationship) -> Relationship:
    """Unlock romance for shopkeeper"""
    return {**relationship, "romanced": True}


def get_romance_bonus(shopkeeper_name: str) -> Dict[str, Any]:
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


def apply_romance_discount(price: int, shopkeeper_name: str, romanced: bool) -> int:
    """Apply discount if shopkeeper is Zara and romanced"""
    if shopkeeper_name == "zara" and romanced:
        return int(price * 0.9)  # 10% discount
    return price


def get_dating_choices(shopkeeper_name: str) -> List[Dict[str, Any]]:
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
