"""
Game Mode Registry

Dynamically discovers and registers all available game modes.
This allows game.py to dispatch to modes without hardcoding them.
"""

from typing import Dict, Optional
from modes.base import GameMode
from modes.invaders_mode import InvadersMode
from modes.sidescroll_mode import SidescrollMode
from modes.jrpg_mode import JRPGMode
from modes.match3_mode import Match3Mode


class GameModeRegistry:
    """Registry for all game modes

    Usage:
        registry = GameModeRegistry()
        mode = registry.get_mode('match3')
        mode.enter(game_instance, content)
    """

    def __init__(self):
        """Initialize registry with all available modes"""
        self._modes: Dict[str, GameMode] = {
            "invaders": InvadersMode(),
            "sidescroll": SidescrollMode(),
            "jrpg": JRPGMode(),
            "match3": Match3Mode(),
            # Add new modes here automatically:
            # 'tower_defense': TowerDefenseMode(),
        }

    def has_mode(self, mode_name: str) -> bool:
        """Check if a mode is registered

        Args:
            mode_name: Name of the mode to check

        Returns:
            True if mode exists, False otherwise
        """
        return mode_name in self._modes

    def get_mode(self, mode_name: str) -> Optional[GameMode]:
        """Get a mode instance by name

        Args:
            mode_name: Name of the mode to get

        Returns:
            GameMode instance or None if not found
        """
        return self._modes.get(mode_name)

    def get_all_modes(self) -> Dict[str, GameMode]:
        """Get all registered modes

        Returns:
            Dict mapping mode names to GameMode instances
        """
        return self._modes.copy()
