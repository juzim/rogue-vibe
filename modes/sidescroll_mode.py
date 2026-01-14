"""
Sidescroll Mode - Horizontal scrolling shooter

This mode handles:
- Horizontal scrolling space shooter
- Enemies and obstacles moving from right to left
- Combo system for consecutive kills
- Boss fights with multiple phases
"""

from modes.base import GameMode


class SidescrollMode(GameMode):
    """Sidescroll shooter mode implementation"""

    def __init__(self):
        super().__init__("sidescroll")

    def enter(self, game_instance, content):
        """Initialize Sidescroll mode"""
        # Call existing enter_sidescroll() for now
        if hasattr(game_instance, "enter_sidescroll"):
            game_instance.enter_sidescroll()

    def update(self, game_instance, delta_time):
        """Update Sidescroll game logic"""
        # Handled by existing update_sidescroll() in game.py
        pass

    def draw(self, game_instance):
        """Render Sidescroll visuals"""
        # Handled by existing draw_sidescroll() in game.py
        pass

    def on_key_press(self, game_instance, key, modifiers):
        """Handle Sidescroll input"""
        # Handled by existing key handlers in game.py
        pass

    def on_key_release(self, game_instance, key, modifiers):
        """Handle Sidescroll input release"""
        # Handled by existing key handlers in game.py
        pass
