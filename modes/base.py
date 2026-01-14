"""
Base GameMode Interface

All game modes must inherit from this base class and implement
the required methods. This ensures a consistent interface across
all modes.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class GameMode(ABC):
    """Abstract base class for all game modes

    Each mode is responsible for:
    - Initializing its state when entered
    - Updating game logic each frame
    - Rendering its visuals
    - Handling input events

    Modes should be self-contained and not depend on other modes.
    """

    def __init__(self, mode_name: str):
        """Initialize the game mode

        Args:
            mode_name: Unique identifier for this mode (e.g., "invaders", "match3")
        """
        self.mode_name = mode_name

    @abstractmethod
    def enter(self, game_instance: Any, content: Dict):
        """Called when entering this mode

        Args:
            game_instance: The main Game instance
            content: Wave content dict from get_next_wave_content()
                     Contains: {"type": "boss"/"mode_name", "mode": "mode_name"}

        This method should:
        - Set game_instance.game_state to the appropriate state constant
        - Initialize mode-specific state (enemies, player position, etc.)
        - Set up any mode-specific sprites or resources
        """
        pass

    @abstractmethod
    def update(self, game_instance: Any, delta_time: float):
        """Update game logic for this mode

        Args:
            game_instance: The main Game instance
            delta_time: Time since last frame (typically 1/60)

        This method should:
        - Update enemy positions
        - Check collisions
        - Handle game logic (scoring, wave completion, etc.)
        - Update sprites
        """
        pass

    @abstractmethod
    def draw(self, game_instance: Any):
        """Render this mode's visuals

        Args:
            game_instance: The main Game instance

        This method should:
        - Draw sprite lists
        - Draw HUD elements (score, health, etc.)
        - Draw any mode-specific UI
        """
        pass

    @abstractmethod
    def on_key_press(self, game_instance: Any, key: int, modifiers: int):
        """Handle key press events

        Args:
            game_instance: The main Game instance
            key: The key that was pressed (arcade.key constants)
            modifiers: Modifier keys held (Shift, Ctrl, etc.)

        This method should handle mode-specific controls.
        """
        pass

    @abstractmethod
    def on_key_release(self, game_instance: Any, key: int, modifiers: int):
        """Handle key release events

        Args:
            game_instance: The main Game instance
            key: The key that was released
            modifiers: Modifier keys held

        This method should handle mode-specific control releases.
        """
        pass

    def exit(self, game_instance: Any):
        """Called when exiting this mode (optional cleanup)

        Args:
            game_instance: The main Game instance

        Override this if your mode needs cleanup when exiting.
        """
        pass
