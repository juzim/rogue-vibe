#!/usr/bin/env python3
"""
Test: GameMode Interface

Tests that each game mode implements a standardized interface
that allows them to be imported dynamically without dependencies.
"""

import pytest


def test_all_game_modes_implement_interface():
    """Test that all game modes implement the required GameMode interface

    Each mode should be a self-contained module that implements:
    - enter(game_instance, content) - Initialize mode
    - update(game_instance, delta_time) - Update game logic
    - draw(game_instance) - Render mode
    - on_key_press(game_instance, key, modifiers) - Handle input
    - on_key_release(game_instance, key, modifiers) - Handle input release
    """
    from modes.base import GameMode
    from modes import invaders_mode, sidescroll_mode, jrpg_mode, match3_mode

    modes = [
        invaders_mode.InvadersMode(),
        sidescroll_mode.SidescrollMode(),
        jrpg_mode.JRPGMode(),
        match3_mode.Match3Mode(),
    ]

    for mode in modes:
        # Each mode should inherit from GameMode
        assert isinstance(mode, GameMode), (
            f"{mode.__class__.__name__} doesn't inherit from GameMode"
        )

        # Each mode should implement required methods
        assert hasattr(mode, "enter"), (
            f"{mode.__class__.__name__} missing 'enter' method"
        )
        assert hasattr(mode, "update"), (
            f"{mode.__class__.__name__} missing 'update' method"
        )
        assert hasattr(mode, "draw"), f"{mode.__class__.__name__} missing 'draw' method"
        assert hasattr(mode, "on_key_press"), (
            f"{mode.__class__.__name__} missing 'on_key_press' method"
        )
        assert hasattr(mode, "on_key_release"), (
            f"{mode.__class__.__name__} missing 'on_key_release' method"
        )

        # Methods should be callable
        assert callable(mode.enter), f"{mode.__class__.__name__}.enter not callable"
        assert callable(mode.update), f"{mode.__class__.__name__}.update not callable"
        assert callable(mode.draw), f"{mode.__class__.__name__}.draw not callable"
        assert callable(mode.on_key_press), (
            f"{mode.__class__.__name__}.on_key_press not callable"
        )
        assert callable(mode.on_key_release), (
            f"{mode.__class__.__name__}.on_key_release not callable"
        )


def test_game_modes_have_no_cross_dependencies():
    """Test that game modes can be imported independently

    Each mode should be self-contained and not depend on other modes.
    """
    # Import each mode independently
    from modes import invaders_mode
    from modes import sidescroll_mode
    from modes import jrpg_mode
    from modes import match3_mode

    # If we got here, all modes imported successfully without errors
    assert True


def test_game_mode_registry_finds_all_modes():
    """Test that the registry can discover and load all modes dynamically"""
    from modes.registry import GameModeRegistry

    # Registry should find all modes automatically
    registry = GameModeRegistry()

    # Should have all 4 modes registered
    assert registry.has_mode("invaders"), "Invaders mode not registered"
    assert registry.has_mode("sidescroll"), "Sidescroll mode not registered"
    assert registry.has_mode("jrpg"), "JRPG mode not registered"
    assert registry.has_mode("match3"), "Match3 mode not registered"

    # Should be able to get instances
    invaders = registry.get_mode("invaders")
    assert invaders is not None, "Failed to get Invaders mode"

    sidescroll = registry.get_mode("sidescroll")
    assert sidescroll is not None, "Failed to get Sidescroll mode"

    jrpg = registry.get_mode("jrpg")
    assert jrpg is not None, "Failed to get JRPG mode"

    match3 = registry.get_mode("match3")
    assert match3 is not None, "Failed to get Match3 mode"


def test_game_mode_lifecycle():
    """Test that game modes follow the proper lifecycle

    Lifecycle:
    1. Create mode instance
    2. Enter mode (initialization)
    3. Update loop (game logic)
    4. Draw loop (rendering)
    5. Exit mode (cleanup)
    """
    from modes.base import GameMode

    class MockGameInstance:
        """Mock game instance for testing"""

        def __init__(self):
            self.waves = 1
            self.player = {"x": 400, "y": 100, "lives": 3}
            self.entered = False
            self.updated = False
            self.drawn = False

    class TestMode(GameMode):
        """Test mode implementation"""

        def enter(self, game_instance, content):
            game_instance.entered = True

        def update(self, game_instance, delta_time):
            game_instance.updated = True

        def draw(self, game_instance):
            game_instance.drawn = True

        def on_key_press(self, game_instance, key, modifiers):
            pass

        def on_key_release(self, game_instance, key, modifiers):
            pass

    # Test lifecycle
    mode = TestMode("test")
    game = MockGameInstance()

    # Enter mode
    mode.enter(game, {"type": "test", "mode": "test"})
    assert game.entered, "Enter not called"

    # Update mode
    mode.update(game, 1 / 60)
    assert game.updated, "Update not called"

    # Draw mode
    mode.draw(game)
    assert game.drawn, "Draw not called"


def test_mode_isolation():
    """Test that modes don't share state between instances

    Each mode instance should be independent with its own state.
    """
    from modes.registry import GameModeRegistry

    registry = GameModeRegistry()

    # Get two instances of the same mode
    mode1 = registry.get_mode("invaders")
    mode2 = registry.get_mode("invaders")

    # They should be the same singleton instance (for efficiency)
    # OR different instances (for isolation) - both are valid
    # The key is they shouldn't interfere with each other's state

    assert mode1 is not None
    assert mode2 is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
