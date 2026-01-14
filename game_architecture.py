"""
New Game Architecture System

Key Concepts:
- Section: A themed segment with N levels + 1 boss (e.g., "Space Invaders" section)
- Genre: The gameplay mode (invaders, sidescroll, jrpg, etc.)
- Loop: Complete all sections = 1 loop, then difficulty increases and loop restarts
- Shop: Only appears when loop is complete or player dies
- Currency: Enemies drop coins instead of powerups
- Genre-specific upgrades: Each section has unique upgrades
"""

from dataclasses import dataclass
from typing import Dict, List, Callable, Optional


# ============================================================================
# SECTION CONFIGURATION SYSTEM
# ============================================================================


@dataclass
class LevelConfig:
    """Configuration for a single level within a section"""

    genre: str  # "invaders", "sidescroll", "jrpg", etc.
    difficulty_base: float = 1.0  # Base difficulty multiplier
    enemy_count_base: int = 24  # Base number of enemies


@dataclass
class BossConfig:
    """Configuration for a section boss"""

    genre: str  # Which genre mode for the boss fight
    health_base: int = 100  # Base health (scales with loop)
    special_mechanics: Optional[Dict] = None  # Boss-specific mechanics


@dataclass
class SectionConfig:
    """Configuration for a complete game section"""

    section_id: str
    name: str
    genre: str  # Primary genre for this section
    levels: List[LevelConfig]  # Regular levels
    boss: BossConfig  # Final boss
    shop_items: List[str]  # Available upgrades for this section


# ============================================================================
# DIFFICULTY SCALING SYSTEM
# ============================================================================


class DifficultyScaler:
    """Manages difficulty scaling across loops and sections"""

    @staticmethod
    def get_loop_multiplier(loop_number: int) -> float:
        """Get difficulty multiplier for current loop (1.0, 1.5, 2.0, etc.)"""
        return 1.0 + (loop_number - 1) * 0.5

    @staticmethod
    def get_enemy_health(
        base_health: int, loop_number: int, section_difficulty: float = 1.0
    ) -> int:
        """Calculate enemy health based on loop and section"""
        loop_mult = DifficultyScaler.get_loop_multiplier(loop_number)
        return int(base_health * section_difficulty * loop_mult)

    @staticmethod
    def get_boss_health(base_health: int, loop_number: int) -> int:
        """Calculate boss health (scales more than regular enemies)"""
        loop_mult = DifficultyScaler.get_loop_multiplier(loop_number)
        return int(base_health * loop_mult * 1.5)  # Bosses scale 1.5x more

    @staticmethod
    def get_coin_reward(base_coins: int, loop_number: int) -> int:
        """Get coin reward scaled by loop (rewards increase with difficulty)"""
        loop_mult = DifficultyScaler.get_loop_multiplier(loop_number)
        return int(base_coins * loop_mult)


# ============================================================================
# PROGRESSION TRACKING
# ============================================================================


@dataclass
class GameProgress:
    """Tracks player progress through sections and loops"""

    current_loop: int = 1
    current_section_index: int = 0
    current_level_in_section: int = 0  # 0-indexed, last index = boss
    sections_completed_this_loop: int = 0
    total_sections_completed: int = 0

    def is_boss_level(self, section_config: SectionConfig) -> bool:
        """Check if current level is the boss"""
        return self.current_level_in_section >= len(section_config.levels)

    def is_loop_complete(self, total_sections: int) -> bool:
        """Check if current loop is complete"""
        return self.sections_completed_this_loop >= total_sections

    def advance_to_next_level(self, section_config: SectionConfig):
        """Move to next level in current section"""
        self.current_level_in_section += 1

    def advance_to_next_section(self, total_sections: int):
        """Move to next section"""
        self.current_section_index += 1
        self.current_level_in_section = 0
        self.sections_completed_this_loop += 1
        self.total_sections_completed += 1

        # Check if loop is complete
        if self.is_loop_complete(total_sections):
            self.start_new_loop()

    def start_new_loop(self):
        """Start a new loop with increased difficulty"""
        self.current_loop += 1
        self.current_section_index = 0
        self.current_level_in_section = 0
        self.sections_completed_this_loop = 0


# ============================================================================
# SECTION REGISTRY (Easy to add new sections!)
# ============================================================================


class SectionRegistry:
    """Central registry of all game sections - ADD NEW GENRES HERE!"""

    @staticmethod
    def get_all_sections() -> List[SectionConfig]:
        """Return all configured sections in order"""
        return [
            SectionRegistry.create_invaders_section(),
            SectionRegistry.create_sidescroll_section(),
            SectionRegistry.create_jrpg_section(),
            SectionRegistry.create_match3_section(),
            # ADD MORE SECTIONS HERE - examples:
            # SectionRegistry.create_tower_defense_section(),
            # SectionRegistry.create_bullet_hell_section(),
            # SectionRegistry.create_rhythm_section(),
        ]

    @staticmethod
    def create_invaders_section() -> SectionConfig:
        """Space Invaders - Classic top-down shooter"""
        return SectionConfig(
            section_id="invaders",
            name="Sector 1: Space Invaders",
            genre="invaders",
            levels=[
                LevelConfig(genre="invaders", difficulty_base=1.0, enemy_count_base=24),
                # Add more levels here as needed (e.g., 2-3 levels per section)
            ],
            boss=BossConfig(
                genre="invaders",
                health_base=100,
                special_mechanics={"traits": ["rapid_fire", "spread_shot", "teleport"]},
            ),
            shop_items=[
                "invaders_spread_shot",
                "invaders_rapid_fire",
                "invaders_shield",
                "invaders_bomb",
                "invaders_extra_life",
            ],
        )

    @staticmethod
    def create_sidescroll_section() -> SectionConfig:
        """Sidescroll Shooter - Horizontal movement"""
        return SectionConfig(
            section_id="sidescroll",
            name="Sector 2: Asteroid Field",
            genre="sidescroll",
            levels=[
                LevelConfig(
                    genre="sidescroll", difficulty_base=1.0, enemy_count_base=20
                ),
            ],
            boss=BossConfig(
                genre="sidescroll", health_base=150, special_mechanics={"phases": 3}
            ),
            shop_items=[
                "sidescroll_speed_boost",
                "sidescroll_homing_missiles",
                "sidescroll_shield",
                "sidescroll_drone",
                "sidescroll_extra_life",
            ],
        )

    @staticmethod
    def create_jrpg_section() -> SectionConfig:
        """JRPG Combat - Turn-based battles"""
        return SectionConfig(
            section_id="jrpg",
            name="Sector 3: Ancient Temple",
            genre="jrpg",
            levels=[
                LevelConfig(genre="jrpg", difficulty_base=1.0, enemy_count_base=3),
            ],
            boss=BossConfig(
                genre="jrpg",
                health_base=250,
                special_mechanics={
                    "special_attacks": ["Meteor Strike", "Dark Pulse", "Void Drain"]
                },
            ),
            shop_items=[
                "jrpg_max_hp_up",
                "jrpg_attack_up",
                "jrpg_defense_up",
                "jrpg_critical_chance",
                "jrpg_revive",
            ],
        )

    @staticmethod
    def create_match3_section() -> SectionConfig:
        """Match-3 Puzzle - Match gems to damage enemies"""
        return SectionConfig(
            section_id="match3",
            name="Sector 4: Crystal Mines",
            genre="match3",
            levels=[
                LevelConfig(genre="match3", difficulty_base=1.0, enemy_count_base=1),
            ],
            boss=BossConfig(
                genre="match3",
                health_base=200,
                special_mechanics={
                    "special_moves": ["Gem Shuffle", "Board Lock", "Cascade Block"]
                },
            ),
            shop_items=[
                "match3_extra_moves",
                "match3_bomb_gem",
                "match3_color_remove",
                "match3_score_multiplier",
                "match3_extra_life",
            ],
        )

    # EXAMPLE: How to add a new section type
    # @staticmethod
    # def create_tower_defense_section() -> SectionConfig:
    #     """Tower Defense - Strategic placement"""
    #     return SectionConfig(
    #         section_id="tower_defense",
    #         name="Sector 4: The Fortress",
    #         genre="tower_defense",
    #         levels=[
    #             LevelConfig(genre="tower_defense", difficulty_base=1.0, enemy_count_base=30),
    #         ],
    #         boss=BossConfig(
    #             genre="tower_defense",
    #             health_base=300,
    #             special_mechanics={"wave_count": 5}
    #         ),
    #         shop_items=[
    #             "td_tower_damage",
    #             "td_tower_range",
    #             "td_slow_towers",
    #             "td_multi_shot",
    #         ]
    #     )


# ============================================================================
# UPGRADE SYSTEM (Genre-specific)
# ============================================================================


@dataclass
class UpgradeConfig:
    """Configuration for a purchasable upgrade"""

    upgrade_id: str
    name: str
    description: str
    base_price: int
    max_level: int
    upgrade_type: str  # "numeric" or "boolean"
    genre_specific: str  # Which genre this applies to


class UpgradeRegistry:
    """Registry of all available upgrades by genre"""

    @staticmethod
    def get_upgrades_for_genre(genre: str) -> Dict[str, UpgradeConfig]:
        """Get all upgrades available for a specific genre"""
        all_upgrades = {
            # Invaders upgrades
            "invaders_spread_shot": UpgradeConfig(
                "invaders_spread_shot",
                "Spread Shot",
                "Shoot in 3 directions",
                50,
                3,
                "numeric",
                "invaders",
            ),
            "invaders_rapid_fire": UpgradeConfig(
                "invaders_rapid_fire",
                "Rapid Fire",
                "Shoot faster",
                40,
                3,
                "numeric",
                "invaders",
            ),
            "invaders_shield": UpgradeConfig(
                "invaders_shield",
                "Energy Shield",
                "Block 1 hit per wave",
                80,
                1,
                "boolean",
                "invaders",
            ),
            "invaders_bomb": UpgradeConfig(
                "invaders_bomb",
                "Smart Bomb",
                "Clear screen ability",
                100,
                3,
                "numeric",
                "invaders",
            ),
            "invaders_extra_life": UpgradeConfig(
                "invaders_extra_life",
                "Extra Life",
                "+1 life",
                60,
                5,
                "numeric",
                "invaders",
            ),
            # Sidescroll upgrades
            "sidescroll_speed_boost": UpgradeConfig(
                "sidescroll_speed_boost",
                "Afterburner",
                "Move faster",
                40,
                3,
                "numeric",
                "sidescroll",
            ),
            "sidescroll_homing_missiles": UpgradeConfig(
                "sidescroll_homing_missiles",
                "Homing Missiles",
                "Missiles track enemies",
                70,
                3,
                "numeric",
                "sidescroll",
            ),
            "sidescroll_shield": UpgradeConfig(
                "sidescroll_shield",
                "Force Field",
                "Absorb damage",
                90,
                3,
                "numeric",
                "sidescroll",
            ),
            "sidescroll_drone": UpgradeConfig(
                "sidescroll_drone",
                "Combat Drone",
                "Auto-firing companion",
                120,
                2,
                "numeric",
                "sidescroll",
            ),
            "sidescroll_extra_life": UpgradeConfig(
                "sidescroll_extra_life",
                "Extra Life",
                "+1 life",
                60,
                5,
                "numeric",
                "sidescroll",
            ),
            # JRPG upgrades
            "jrpg_max_hp_up": UpgradeConfig(
                "jrpg_max_hp_up", "HP Boost", "+20 max HP", 50, 5, "numeric", "jrpg"
            ),
            "jrpg_attack_up": UpgradeConfig(
                "jrpg_attack_up",
                "Power Up",
                "+20% attack damage",
                60,
                5,
                "numeric",
                "jrpg",
            ),
            "jrpg_defense_up": UpgradeConfig(
                "jrpg_defense_up",
                "Armor Up",
                "Reduce damage by 10%",
                50,
                5,
                "numeric",
                "jrpg",
            ),
            "jrpg_critical_chance": UpgradeConfig(
                "jrpg_critical_chance",
                "Critical Edge",
                "+10% crit chance",
                70,
                3,
                "numeric",
                "jrpg",
            ),
            "jrpg_revive": UpgradeConfig(
                "jrpg_revive",
                "Phoenix Down",
                "Auto-revive once per battle",
                150,
                1,
                "boolean",
                "jrpg",
            ),
        }

        # Filter by genre
        return {k: v for k, v in all_upgrades.items() if v.genre_specific == genre}


# ============================================================================
# CURRENCY SYSTEM
# ============================================================================


class CurrencySystem:
    """Handles currency drops and rewards"""

    @staticmethod
    def get_enemy_coin_drop(enemy_type: str, loop_number: int) -> int:
        """Calculate coins dropped by enemy type"""
        base_coins = {
            "basic": 1,
            "shooter": 2,
            "tank": 3,
            "bouncer": 2,
        }
        return DifficultyScaler.get_coin_reward(
            base_coins.get(enemy_type, 1), loop_number
        )

    @staticmethod
    def get_boss_coin_reward(loop_number: int) -> int:
        """Coins awarded for defeating a boss"""
        return DifficultyScaler.get_coin_reward(50, loop_number)

    @staticmethod
    def get_section_completion_reward(loop_number: int) -> int:
        """Bonus coins for completing entire section"""
        return DifficultyScaler.get_coin_reward(25, loop_number)

    @staticmethod
    def get_loop_completion_reward(loop_number: int) -> int:
        """Big bonus for completing full loop"""
        return DifficultyScaler.get_coin_reward(200, loop_number)


# ============================================================================
# GAME FLOW CONTROLLER
# ============================================================================


class GameFlowController:
    """Manages progression through sections, levels, and shop access"""

    def __init__(self):
        self.progress = GameProgress()
        self.sections = SectionRegistry.get_all_sections()
        self.scaler = DifficultyScaler()
        self.currency_system = CurrencySystem()

    def get_current_section(self) -> SectionConfig:
        """Get the currently active section"""
        index = self.progress.current_section_index % len(self.sections)
        return self.sections[index]

    def get_current_level_config(self) -> Optional[LevelConfig]:
        """Get current level config (None if boss)"""
        section = self.get_current_section()
        if self.progress.is_boss_level(section):
            return None
        return section.levels[self.progress.current_level_in_section]

    def get_current_boss_config(self) -> Optional[BossConfig]:
        """Get boss config if on boss level"""
        section = self.get_current_section()
        if self.progress.is_boss_level(section):
            return section.boss
        return None

    def should_show_shop(self, reason: str) -> bool:
        """
        Determine if shop should be shown
        Args:
            reason: "death" or "loop_complete"
        """
        if reason == "death":
            return True
        elif reason == "loop_complete":
            return self.progress.is_loop_complete(len(self.sections))
        return False

    def advance_level(self) -> Dict:
        """
        Advance to next level/section
        Returns dict with info about what happened
        """
        section = self.get_current_section()
        result = {
            "advanced": False,
            "new_section": False,
            "loop_complete": False,
            "show_shop": False,
        }

        # Check if we just beat a boss
        if self.progress.is_boss_level(section):
            # Boss defeated - move to next section
            total_sections = len(self.sections)
            self.progress.advance_to_next_section(total_sections)
            result["advanced"] = True
            result["new_section"] = True

            # Check if loop is complete
            if self.progress.is_loop_complete(total_sections):
                result["loop_complete"] = True
                result["show_shop"] = True
        else:
            # Regular level complete - advance to next level in section
            self.progress.advance_to_next_level(section)
            result["advanced"] = True

        return result

    def handle_death(self) -> Dict:
        """
        Handle player death
        Returns info about death handling
        """
        return {
            "show_shop": True,
            "reset_to_section_start": True,
        }


# ============================================================================
# GENRE HANDLER REGISTRY (Extensibility Pattern)
# ============================================================================


class GenreHandler:
    """Base class for genre-specific handlers

    Each handler knows how to:
    1. Determine if it should activate based on wave content
    2. Enter its gameplay mode (calls the appropriate enter_X method)
    """

    def __init__(self, genre: str):
        self.genre = genre

    def should_enter(self, game_state: Dict) -> bool:
        """Determine if this handler should activate

        Args:
            game_state: Dict with 'content' (from get_next_wave_content)

        Returns:
            True if this handler should enter its mode
        """
        content = game_state.get("content", {})
        mode = content.get("mode", "")
        return mode == self.genre

    def enter_mode(self, game_instance):
        """Enter this genre's gameplay mode

        Args:
            game_instance: The Game instance to modify

        This method should call the appropriate enter_X() method
        """
        raise NotImplementedError(f"enter_mode not implemented for {self.genre}")


class InvadersHandler(GenreHandler):
    """Handler for Space Invaders mode"""

    def __init__(self):
        super().__init__("invaders")

    def enter_mode(self, game_instance):
        """Enter invaders mode - spawn aliens or boss"""
        content = game_instance._current_content

        if content.get("type") == "boss":
            # Spawn invaders boss
            from space_invaders import create_boss, assign_boss_traits

            game_instance.boss = create_boss()
            game_instance.boss = assign_boss_traits(game_instance.boss)
            game_instance.boss["action_counter"] = 0
            game_instance.boss["direction"] = 1
        else:
            # Regular invaders wave
            from space_invaders import create_alien_grid

            game_instance.aliens = create_alien_grid(game_instance.waves)


class SidescrollHandler(GenreHandler):
    """Handler for Sidescroll Shooter mode"""

    def __init__(self):
        super().__init__("sidescroll")

    def enter_mode(self, game_instance):
        """Enter sidescroll mode"""
        game_instance.enter_sidescroll()


class JRPGHandler(GenreHandler):
    """Handler for JRPG Combat mode"""

    def __init__(self):
        super().__init__("jrpg")

    def enter_mode(self, game_instance):
        """Enter JRPG mode"""
        game_instance.enter_jrpg()


class Match3Handler(GenreHandler):
    """Handler for Match-3 Puzzle mode"""

    def __init__(self):
        super().__init__("match3")

    def enter_mode(self, game_instance):
        """Enter Match-3 mode"""
        # Use the modular match3_mode
        from modes.match3_mode import Match3Mode

        mode = Match3Mode()
        mode.enter(game_instance, game_instance._current_content)


class GenreHandlerRegistry:
    """Registry of all genre handlers

    Adding a new genre requires:
    1. Create handler class inheriting from GenreHandler
    2. Register it in _handlers dict below
    3. That's it! No game.py changes needed.
    """

    _handlers = {
        "invaders": InvadersHandler(),
        "sidescroll": SidescrollHandler(),
        "jrpg": JRPGHandler(),
        "match3": Match3Handler(),
        # ADD NEW HANDLERS HERE:
        # "tower_defense": TowerDefenseHandler(),
        # "bullet_hell": BulletHellHandler(),
    }

    @classmethod
    def get_handler(cls, genre: str) -> Optional[GenreHandler]:
        """Get handler for a specific genre"""
        return cls._handlers.get(genre)

    @classmethod
    def dispatch(cls, game_instance, content: Dict):
        """Automatically dispatch to correct genre handler

        This is the KEY method that replaces if/elif chains!

        Args:
            game_instance: The Game instance
            content: Wave content from get_next_wave_content()
        """
        # Store content for handlers to access
        game_instance._current_content = content

        # Get the mode from content
        mode = content.get("mode")

        if not mode:
            return

        # Get handler for this genre
        handler = cls.get_handler(mode)

        if handler:
            # Dispatch to handler
            handler.enter_mode(game_instance)
        else:
            print(f"⚠️  No handler registered for genre: {mode}")


# ============================================================================
# EXAMPLE USAGE
# ============================================================================


def example_usage():
    """Example of how to use the new architecture"""

    # Initialize game flow
    flow = GameFlowController()

    # Get current section and level
    section = flow.get_current_section()
    print(f"Section: {section.name}")
    print(f"Genre: {section.genre}")
    print(f"Loop: {flow.progress.current_loop}")

    # Get difficulty-scaled enemy health
    base_health = 10
    scaled_health = flow.scaler.get_enemy_health(
        base_health, flow.progress.current_loop
    )
    print(f"Enemy health: {scaled_health}")

    # Get coin drops
    coins = flow.currency_system.get_enemy_coin_drop(
        "basic", flow.progress.current_loop
    )
    print(f"Coins from basic enemy: {coins}")

    # Advance level
    result = flow.advance_level()
    print(f"Advancement result: {result}")

    # Check if shop should show
    should_show = flow.should_show_shop("loop_complete")
    print(f"Show shop: {should_show}")

    # Get available upgrades for current genre
    upgrades = UpgradeRegistry.get_upgrades_for_genre(section.genre)
    print(f"Available upgrades: {list(upgrades.keys())}")


if __name__ == "__main__":
    example_usage()
