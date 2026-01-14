"""
Game Modes Package

Each game mode is a self-contained module that implements the GameMode interface.
Modes can be imported dynamically without dependencies on each other.
"""

# This allows: from modes import invaders_mode, sidescroll_mode, etc.
from modes import invaders_mode, sidescroll_mode, jrpg_mode, match3_mode

__all__ = ["invaders_mode", "sidescroll_mode", "jrpg_mode", "match3_mode"]
