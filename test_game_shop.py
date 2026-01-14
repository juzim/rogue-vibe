"""Tests for shop and romance system in space_invaders.py"""

import pytest
from space_invaders import (
    get_shop_items,
    get_upgrade_price,
    can_purchase_upgrade,
    purchase_upgrade,
    select_random_shopkeeper,
    get_shopkeeper_dialogue,
    get_shopkeeper_info,
    calculate_hearts,
    update_shopkeeper_hearts,
    get_romance_bonus,
    apply_romance_discount,
    is_romance_unlocked,
    unlock_romance,
    get_dating_choices,
    get_shopkeeper_names,
    get_shopkeeper_inventory,
)


def test_get_shop_items():
    """Test getting shop items"""
    items = get_shop_items()

    assert isinstance(items, dict)
    assert len(items) > 0

    # Check structure of items
    for key, item in items.items():
        assert "name" in item
        assert "description" in item
        assert "base_price" in item


def test_get_shop_items_for_specific_shopkeeper():
    """Test getting shop items for specific shopkeeper"""
    shopkeepers = get_shopkeeper_names()
    if shopkeepers:
        items = get_shop_items(shopkeeper_name=shopkeepers[0])
        assert isinstance(items, dict)


def test_get_upgrade_price():
    """Test getting upgrade price"""
    items = get_shop_items()
    if items:
        upgrade_key = list(items.keys())[0]
        price = get_upgrade_price(upgrade_key, current_level=0)
        assert price > 0


def test_can_purchase_upgrade():
    """Test checking if player can purchase upgrade"""
    items = get_shop_items()
    if items:
        upgrade_key = list(items.keys())[0]

        player_data = {
            "total_coins": 1000,
            "permanent_upgrades": {},
        }

        # Can purchase if enough coins
        assert can_purchase_upgrade(player_data, upgrade_key) is True

        # Cannot purchase if not enough coins
        player_data_poor = {
            "total_coins": 0,
            "permanent_upgrades": {},
        }
        assert can_purchase_upgrade(player_data_poor, upgrade_key) is False


def test_purchase_upgrade():
    """Test purchasing an upgrade"""
    player_data = {
        "permanent_upgrades": {},
        "total_coins": 1000,
        "stats": {"coins_spent": 0},
        "relationships": {},
    }

    items = get_shop_items()
    if items:
        shopkeepers = get_shopkeeper_names()
        shopkeeper = shopkeepers[0] if shopkeepers else "Alice"

        upgrade_key = list(items.keys())[0]
        initial_coins = player_data["total_coins"]

        result = purchase_upgrade(player_data, upgrade_key, shopkeeper)

        # Should return success info
        assert isinstance(result, dict)


def test_select_random_shopkeeper():
    """Test selecting a random shopkeeper"""
    shopkeeper = select_random_shopkeeper()

    assert shopkeeper is not None
    assert isinstance(shopkeeper, str)
    assert len(shopkeeper) > 0


def test_get_shopkeeper_dialogue():
    """Test getting shopkeeper dialogue"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        dialogue = get_shopkeeper_dialogue(shopkeepers[0], hearts=0)
        assert isinstance(dialogue, str)
        assert len(dialogue) > 0


def test_get_shopkeeper_dialogue_with_hearts():
    """Test shopkeeper dialogue changes with hearts"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        dialogue_low = get_shopkeeper_dialogue(shopkeepers[0], hearts=0)
        dialogue_high = get_shopkeeper_dialogue(shopkeepers[0], hearts=100)

        assert isinstance(dialogue_low, str)
        assert isinstance(dialogue_high, str)


def test_get_shopkeeper_info():
    """Test getting shopkeeper info"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        info = get_shopkeeper_info(shopkeepers[0])

        assert "full_name" in info
        assert "personality" in info
        assert "species" in info


def test_calculate_hearts():
    """Test calculating hearts from coins spent"""
    hearts = calculate_hearts(coins_spent=100)

    assert hearts >= 0
    assert isinstance(hearts, int)


def test_update_shopkeeper_hearts():
    """Test updating shopkeeper hearts"""
    relationship = {
        "hearts": 0,
        "coins_spent": 0,
    }

    relationship = update_shopkeeper_hearts(relationship, coins_spent=50)

    assert relationship["hearts"] >= 0
    assert relationship["coins_spent"] == 50


def test_is_romance_unlocked():
    """Test checking if romance is unlocked (requires 5+ hearts)"""
    relationship_locked = {
        "hearts": 3,
        "romanced": False,
    }

    relationship_unlocked = {
        "hearts": 5,
        "romanced": False,
    }

    # Low hearts (< 5)
    assert is_romance_unlocked(relationship_locked) is False

    # 5+ hearts
    assert is_romance_unlocked(relationship_unlocked) is True


def test_unlock_romance():
    """Test unlocking romance"""
    relationship = {
        "hearts": 100,
        "romanced": False,
    }

    relationship = unlock_romance(relationship)

    assert relationship["romanced"] is True


def test_get_romance_bonus():
    """Test getting romance bonus"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        bonus = get_romance_bonus(shopkeepers[0])

        assert isinstance(bonus, dict)


def test_apply_romance_discount():
    """Test applying romance discount"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        original_price = 100

        # No discount when not romanced
        price_no_romance = apply_romance_discount(original_price, shopkeepers[0], False)
        assert price_no_romance == original_price

        # Discount when romanced
        price_with_romance = apply_romance_discount(
            original_price, shopkeepers[0], True
        )
        assert price_with_romance <= original_price


def test_get_dating_choices():
    """Test getting dating choices for shopkeeper"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        choices = get_dating_choices(shopkeepers[0])

        assert isinstance(choices, list)
        assert len(choices) > 0

        # Each choice should have text and hearts gained
        for choice in choices:
            assert "text" in choice
            assert "hearts_gained" in choice


def test_get_shopkeeper_names():
    """Test getting all shopkeeper names"""
    names = get_shopkeeper_names()

    assert isinstance(names, list)
    assert len(names) > 0
    assert all(isinstance(name, str) for name in names)


def test_get_shopkeeper_inventory():
    """Test getting shopkeeper inventory"""
    shopkeepers = get_shopkeeper_names()

    if shopkeepers:
        inventory = get_shopkeeper_inventory(shopkeepers[0])

        assert isinstance(inventory, list)
