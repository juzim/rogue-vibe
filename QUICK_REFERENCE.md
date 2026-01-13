# Quick Reference Guide - New Game Architecture

## TL;DR - What Changed?

### Old System ❌
- Hardcoded waves (1-9)
- Powerups drop from enemies
- Shop after every boss
- No clear difficulty progression
- Hard to add new genres

### New System ✅
- **Sections** with levels + boss
- **Currency** drops from enemies
- **Shop only** on loop complete or death
- **Loop-based** difficulty scaling (1.0x → 1.5x → 2.0x)
- **Easy to add** new genres

## Quick Start

```python
# Initialize the game flow controller
from game_architecture import GameFlowController

flow = GameFlowController()

# Get current section
section = flow.get_current_section()
print(f"Playing: {section.name} ({section.genre})")

# Get scaled enemy health
from game_architecture import DifficultyScaler
health = DifficultyScaler.get_enemy_health(10, flow.progress.current_loop)

# Get coin drops
from game_architecture import CurrencySystem
coins = CurrencySystem.get_enemy_coin_drop("basic", flow.progress.current_loop)

# Advance level/section
result = flow.advance_level()
if result["loop_complete"]:
    show_shop()

# Handle death
result = flow.handle_death()
if result["show_shop"]:
    show_shop()
```

## Game Flow

```
Loop 1 → Section 1 → Level → Boss → 
         Section 2 → Level → Boss → 
         Section 3 → Level → Boss → 
         [SHOP] 💰

Loop 2 (harder) → Section 1 → ... → [SHOP] 💰

Loop 3 (harder) → ...
```

## Shop Triggers

| Event | Shop? | Why |
|-------|-------|-----|
| Level complete | ❌ No | Keep momentum |
| Boss defeated | ❌ No | Continue to next section |
| Section complete | ❌ No | Keep playing |
| **Loop complete** | ✅ **YES** | Major milestone |
| **Player dies** | ✅ **YES** | Chance to upgrade |

## Adding a New Section - 3 Steps

### 1. Define Section (in `game_architecture.py`)

```python
@staticmethod
def create_your_section() -> SectionConfig:
    return SectionConfig(
        section_id="your_genre",
        name="Your Section Name",
        genre="your_genre",
        levels=[LevelConfig(genre="your_genre")],
        boss=BossConfig(genre="your_genre", health_base=100),
        shop_items=["your_upgrade_1", "your_upgrade_2"]
    )
```

### 2. Add to Registry

```python
@staticmethod
def get_all_sections() -> List[SectionConfig]:
    return [
        # ... existing sections
        SectionRegistry.create_your_section(),  # ADD HERE
    ]
```

### 3. Implement Gameplay (in `game.py`)

```python
def update_your_genre(self):
    # Your game logic here
    # Use self.flow.progress.current_loop for difficulty
    pass
```

Done! Your section is now in the game.

## Difficulty Formulas

```python
# Loop multiplier
multiplier = 1.0 + (loop_number - 1) * 0.5

# Enemy health
health = base_health * multiplier * section_difficulty

# Boss health  
boss_health = base_health * multiplier * 1.5

# Coin rewards
coins = base_coins * multiplier
```

## Currency Guide

| Source | Base Coins | Loop 1 | Loop 2 | Loop 3 |
|--------|-----------|--------|--------|--------|
| Basic enemy | 1 | 1 | 1.5 | 2 |
| Shooter enemy | 2 | 2 | 3 | 4 |
| Tank enemy | 3 | 3 | 4.5 | 6 |
| Boss defeat | 50 | 50 | 75 | 100 |
| Section complete | 25 | 25 | 37.5 | 50 |
| Loop complete | 200 | 200 | 300 | 400 |

## Upgrade Template

```python
"your_upgrade": UpgradeConfig(
    upgrade_id="your_upgrade",
    name="Display Name",
    description="What it does",
    base_price=50,           # Starting price
    max_level=3,             # Max level (or 1 for boolean)
    upgrade_type="numeric",  # "numeric" or "boolean"
    genre_specific="your_genre"  # Which genre it applies to
)
```

## Common Patterns

### Get current difficulty
```python
loop = flow.progress.current_loop
multiplier = DifficultyScaler.get_loop_multiplier(loop)
```

### Spawn enemy with scaled health
```python
enemy_health = DifficultyScaler.get_enemy_health(
    base_health=10,
    loop_number=flow.progress.current_loop
)
```

### Drop coins
```python
coins = CurrencySystem.get_enemy_coin_drop(
    enemy_type="basic",
    loop_number=flow.progress.current_loop
)
player_coins += coins
```

### Check if boss level
```python
section = flow.get_current_section()
is_boss = flow.progress.is_boss_level(section)
```

### Advance and check for shop
```python
result = flow.advance_level()

if result["loop_complete"]:
    # Show shop - loop is done!
    self.enter_shop()
elif result["new_section"]:
    # New section started
    section = flow.get_current_section()
    print(f"Now playing: {section.name}")
```

## Debug Helpers

```python
# Print current state
flow = GameFlowController()
print(f"Loop: {flow.progress.current_loop}")
print(f"Section: {flow.progress.current_section_index}")
print(f"Level: {flow.progress.current_level_in_section}")
print(f"Sections completed: {flow.progress.sections_completed_this_loop}/{len(flow.sections)}")

# Check shop trigger
print(f"Loop complete: {flow.progress.is_loop_complete(len(flow.sections))}")
```

## Files to Know

| File | Purpose |
|------|---------|
| `game_architecture.py` | **NEW** - All section/upgrade definitions |
| `REFACTORING_GUIDE.md` | Detailed migration guide |
| `ARCHITECTURE_OVERVIEW.md` | Visual diagrams and explanations |
| `QUICK_REFERENCE.md` | This file - quick lookup |
| `game.py` | Main game class - integrate GameFlowController here |
| `space_invaders.py` | Game logic functions - use new scaling |

## Next Steps

1. ✅ Review `game_architecture.py` - understand the new system
2. ✅ Read `REFACTORING_GUIDE.md` - see how to integrate
3. ✅ Check `ARCHITECTURE_OVERVIEW.md` - see visual flow
4. ⏭️ Start integrating into `game.py` and `space_invaders.py`
5. ⏭️ Test loop progression and shop triggers
6. ⏭️ Add your own custom sections!

## Questions?

Run the example:
```bash
python game_architecture.py
```

This will show you how the system works in practice.
