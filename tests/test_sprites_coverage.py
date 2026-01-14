"""Tests for sprites.py to improve coverage"""

import pytest
from sprites import (
    create_player_sprite,
    create_alien_sprite,
    create_boss_sprite,
    create_powerup_sprite,
    create_shopkeeper_sprite,
)


def test_player_sprite_level_0():
    """Test player sprite creation at level 0 (default)"""
    sprite = create_player_sprite(level=0)
    assert sprite is not None
    # Level 0 should be light green/white colors
    assert sprite.width == 40  # base_size


def test_player_sprite_level_2():
    """Test player sprite creation at level 2 (green upgrade)"""
    sprite = create_player_sprite(level=2)
    assert sprite is not None
    # Level 2 should be bigger and have wings
    expected_size = 40 + (2 * 6)  # base_size + (level * 6)
    assert sprite.width == expected_size


def test_player_sprite_level_4():
    """Test player sprite creation at level 4 (dark green)"""
    sprite = create_player_sprite(level=4)
    assert sprite is not None
    expected_size = 40 + (4 * 6)
    assert sprite.width == expected_size


def test_player_sprite_level_6():
    """Test player sprite creation at level 6 (gold)"""
    sprite = create_player_sprite(level=6)
    assert sprite is not None
    expected_size = 40 + (6 * 6)
    assert sprite.width == expected_size


def test_alien_sprite_basic():
    """Test basic alien sprite creation"""
    sprite = create_alien_sprite(alien_type="basic")
    assert sprite is not None


def test_alien_sprite_shooter():
    """Test shooter alien sprite creation"""
    sprite = create_alien_sprite(alien_type="shooter")
    assert sprite is not None


def test_alien_sprite_tank():
    """Test tank alien sprite creation"""
    sprite = create_alien_sprite(alien_type="tank")
    assert sprite is not None


def test_alien_sprite_bouncer():
    """Test bouncer alien sprite creation"""
    sprite = create_alien_sprite(alien_type="bouncer")
    assert sprite is not None


def test_boss_sprite_no_traits():
    """Test basic boss sprite creation with no traits"""
    sprite = create_boss_sprite(traits=None)
    assert sprite is not None
    # Boss should be larger than regular aliens
    assert sprite.width >= 80


def test_boss_sprite_with_tank_trait():
    """Test boss sprite with tank trait"""
    sprite = create_boss_sprite(traits=["tank"])
    assert sprite is not None


def test_boss_sprite_with_shooter_trait():
    """Test boss sprite with shooter trait"""
    sprite = create_boss_sprite(traits=["shooter"])
    assert sprite is not None


def test_boss_sprite_with_speed_trait():
    """Test boss sprite with speed trait"""
    sprite = create_boss_sprite(traits=["speed"])
    assert sprite is not None


def test_boss_sprite_with_multiple_traits():
    """Test boss sprite with multiple traits"""
    sprite = create_boss_sprite(traits=["tank", "shooter", "speed"])
    assert sprite is not None


def test_powerup_sprite_health():
    """Test health powerup sprite creation"""
    sprite = create_powerup_sprite(powerup_type="health")
    assert sprite is not None


def test_powerup_sprite_shield():
    """Test shield powerup sprite creation"""
    sprite = create_powerup_sprite(powerup_type="shield")
    assert sprite is not None


def test_powerup_sprite_rapid_fire():
    """Test rapid fire powerup sprite creation"""
    sprite = create_powerup_sprite(powerup_type="rapid_fire")
    assert sprite is not None


def test_powerup_sprite_coin():
    """Test coin powerup sprite creation"""
    sprite = create_powerup_sprite(powerup_type="coin")
    assert sprite is not None


def test_shopkeeper_sprite_alice():
    """Test Alice shopkeeper sprite"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Alice")
    assert sprite is not None


def test_shopkeeper_sprite_bob():
    """Test Bob shopkeeper sprite"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Bob")
    assert sprite is not None


def test_shopkeeper_sprite_charlie():
    """Test Charlie shopkeeper sprite"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Charlie")
    assert sprite is not None


def test_shopkeeper_sprite_diana():
    """Test Diana shopkeeper sprite"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Diana")
    assert sprite is not None


def test_shopkeeper_sprite_eve():
    """Test Eve shopkeeper sprite"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Eve")
    assert sprite is not None


def test_shopkeeper_sprite_with_animation_frame():
    """Test shopkeeper sprite with animation frame"""
    sprite = create_shopkeeper_sprite(shopkeeper_name="Alice", animation_frame=5)
    assert sprite is not None
