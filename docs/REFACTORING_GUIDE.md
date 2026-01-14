# Game Architecture Refactoring Guide

## Overview

This guide explains the new scalable game architecture that makes it easy to add new genres/sections.

## New Architecture Summary

### Key Changes

1. **Section-Based Structure**: Game is organized into sections, each with:
   - 1+ regular levels
   - 1 boss fight
   - Genre-specific upgrades

2. **Loop System**: 
   - Complete all sections = 1 loop
   - After each loop, difficulty increases
   - Game cycles through sections indefinitely

3. **Shop Timing**: 
   - Shop ONLY appears when:
     - Player completes a full loop (all sections)
     - Player dies

4. **Currency System**:
   - Enemies drop coins instead of powerups
   - Coins scale with loop difficulty
   - Spend coins on genre-specific upgrades

5. **Difficulty Scaling**:
   - Consistent within a section
   - Increases each loop (1.0x → 1.5x → 2.0x, etc.)

## Core Components

### 1. `game_architecture.py` - New Architecture File

Contains:
- `SectionConfig`: Defines a complete section (levels + boss + shop items)
- `GameProgress`: Tracks player progress through sections/loops
- `DifficultyScaler`: Calculates scaled health/coins based on loop
- `SectionRegistry`: Central place to define ALL sections
- `UpgradeRegistry`: All available upgrades by genre
- `CurrencySystem`: Coin drop calculations
- `GameFlowController`: Manages progression and shop triggers

### 2. How Sections Work

```python
# Example: Space Invaders Section
SectionConfig(
    section_id="invaders",
    name="Sector 1: Space Invaders",
    genre="invaders",
    levels=[
        LevelConfig(genre="invaders", difficulty_base=1.0, enemy_count_base=24),
        # Add more levels here if you want multiple levels per section
    ],
    boss=BossConfig(
        genre="invaders",
        health_base=100,
        special_mechanics={"traits": ["rapid_fire", "spread_shot"]}
    ),
    shop_items=[
        "invaders_spread_shot",
        "invaders_rapid_fire",
        "invaders_shield",
    ]
)
```

### 3. Difficulty Scaling Formula

```python
# Loop 1: multiplier = 1.0
# Loop 2: multiplier = 1.5
# Loop 3: multiplier = 2.0
# Loop N: multiplier = 1.0 + (N-1) * 0.5

# Enemy health = base_health * loop_multiplier * section_difficulty
# Boss health = base_health * loop_multiplier * 1.5 (bosses harder!)
# Coin rewards = base_coins * loop_multiplier (more coins in harder loops)
```

### 4. Progression Flow

```
START LOOP 1
├─ Section 1 (Invaders)
│  ├─ Level 1
│  └─ Boss Fight → Next Section
├─ Section 2 (Sidescroll)
│  ├─ Level 1
│  └─ Boss Fight → Next Section
├─ Section 3 (JRPG)
│  ├─ Level 1
│  └─ Boss Fight → LOOP COMPLETE!
└─ SHOP (loop complete)
    └─ Buy upgrades

START LOOP 2 (Difficulty: 1.5x)
├─ Section 1 (Invaders - harder)
│  ├─ Level 1
│  └─ Boss Fight
... (repeat)
```

## Integration Steps

### Step 1: Update `space_invaders.py` to Use New Architecture

Replace hardcoded wave logic with new system:

```python
# OLD WAY (remove this):
def get_sector_from_wave(wave_number):
    if wave_number <= 3:
        return 1
    # ... hardcoded logic

# NEW WAY (use this):
from game_architecture import GameFlowController

flow = GameFlowController()
section = flow.get_current_section()  # Gets current section config
level = flow.get_current_level_config()  # Gets level or None if boss
boss = flow.get_current_boss_config()  # Gets boss or None if level
```

### Step 2: Replace Powerup Drops with Currency

```python
# OLD WAY (remove):
if should_drop_powerup():
    powerup = create_powerup(x, y, "spread")
    powerups.append(powerup)

# NEW WAY (use):
from game_architecture import CurrencySystem

coins = CurrencySystem.get_enemy_coin_drop("basic", current_loop)
for _ in range(coins):
    coin = create_coin(x, y)
    coins_list.append(coin)
```

### Step 3: Update Shop Logic

```python
# OLD WAY (remove - shop after every boss):
if boss_defeated:
    enter_shop()

# NEW WAY (shop only on loop complete or death):
if boss_defeated:
    result = flow.advance_level()
    if result["loop_complete"]:
        enter_shop()  # Loop complete!
    # Otherwise just continue to next section

# On death:
if player_died:
    result = flow.handle_death()
    if result["show_shop"]:
        enter_shop()
```

### Step 4: Update Enemy/Boss Health Scaling

```python
# OLD WAY (remove):
base_health = 2 ** (wave - 1)  # Exponential per wave

# NEW WAY (use):
from game_architecture import DifficultyScaler

base_health = 10  # Fixed base
scaled_health = DifficultyScaler.get_enemy_health(
    base_health,
    flow.progress.current_loop,
    section_difficulty=1.0
)
```

### Step 5: Update Shop Items to be Genre-Specific

```python
# OLD WAY (remove - single global shop):
shop_items = get_shop_items()  # Returns ALL items

# NEW WAY (use - genre-specific):
from game_architecture import UpgradeRegistry

section = flow.get_current_section()
shop_items = UpgradeRegistry.get_upgrades_for_genre(section.genre)
# Only shows upgrades for current section's genre
```

## Adding a New Genre/Section

It's now SUPER EASY to add new genres! Just follow these steps:

### Step 1: Define Section in `game_architecture.py`

```python
# In SectionRegistry class:

@staticmethod
def create_tower_defense_section() -> SectionConfig:
    """Tower Defense - Strategic placement"""
    return SectionConfig(
        section_id="tower_defense",
        name="Sector 4: The Fortress",
        genre="tower_defense",
        levels=[
            LevelConfig(genre="tower_defense", difficulty_base=1.0, enemy_count_base=30),
        ],
        boss=BossConfig(
            genre="tower_defense",
            health_base=300,
            special_mechanics={"wave_count": 5}
        ),
        shop_items=[
            "td_tower_damage",
            "td_tower_range",
            "td_slow_towers",
        ]
    )

# Add to get_all_sections():
@staticmethod
def get_all_sections() -> List[SectionConfig]:
    return [
        SectionRegistry.create_invaders_section(),
        SectionRegistry.create_sidescroll_section(),
        SectionRegistry.create_jrpg_section(),
        SectionRegistry.create_tower_defense_section(),  # <-- ADD HERE
    ]
```

### Step 2: Define Upgrades for New Genre

```python
# In UpgradeRegistry.get_upgrades_for_genre():

# Tower Defense upgrades
"td_tower_damage": UpgradeConfig(
    "td_tower_damage", "Tower Power", 
    "+20% tower damage", 50, 5, "numeric", "tower_defense"
),
"td_tower_range": UpgradeConfig(
    "td_tower_range", "Long Range",
    "+1 tile range", 60, 3, "numeric", "tower_defense"
),
"td_slow_towers": UpgradeConfig(
    "td_slow_towers", "Slow Towers",
    "Unlock slow tower type", 100, 1, "boolean", "tower_defense"
),
```

### Step 3: Implement Gameplay Logic

```python
# In game.py or new genre file:

def update_tower_defense(self):
    """Handle tower defense mode logic"""
    section = self.flow.get_current_section()
    
    # Get scaled difficulty
    loop_number = self.flow.progress.current_loop
    enemy_health = DifficultyScaler.get_enemy_health(20, loop_number)
    
    # Your tower defense logic here...
    
    # Drop coins when enemy defeated
    coins = CurrencySystem.get_enemy_coin_drop("basic", loop_number)
    self.player_coins += coins
```

### Step 4: Add Visual/UI Updates

```python
# In sprites.py - add new sprites for tower defense
# In game.py - add new game state and rendering
```

That's it! The new section is now integrated into the loop.

## Benefits of New Architecture

✅ **Easy to add new genres** - Just add to SectionRegistry  
✅ **Automatic difficulty scaling** - No manual calculations  
✅ **Genre-specific progression** - Each section feels unique  
✅ **Fair coin economy** - Rewards scale with difficulty  
✅ **Clean shop flow** - Only at meaningful points  
✅ **Infinite replayability** - Loops increase difficulty forever  

## Migration Checklist

- [ ] Create `game_architecture.py` with new system
- [ ] Update `space_invaders.py` to use `GameFlowController`
- [ ] Replace powerup drops with currency drops
- [ ] Update shop trigger logic (loop complete or death only)
- [ ] Refactor enemy health to use `DifficultyScaler`
- [ ] Update shop items to be genre-specific
- [ ] Test progression through full loop
- [ ] Test difficulty scaling across loops
- [ ] Test shop appears at correct times
- [ ] Document how to add new sections

## Questions?

The new architecture is in `game_architecture.py`. Review the file and run the `example_usage()` function at the bottom to see it in action!
