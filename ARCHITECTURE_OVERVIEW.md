# Game Architecture Overview

## Visual Structure

```
┌─────────────────────────────────────────────────────────────────┐
│                         GAME LOOP                               │
│                                                                 │
│  Loop 1 (Difficulty: 1.0x)                                     │
│  ├─ Section 1: Space Invaders                                  │
│  │  ├─ Level 1 (24 enemies, health=10)                        │
│  │  └─ Boss (health=100)  ────┐                               │
│  │                              │                               │
│  ├─ Section 2: Sidescroll       │                              │
│  │  ├─ Level 1 (20 enemies)    │                              │
│  │  └─ Boss (health=150)  ─────┤                              │
│  │                              │                               │
│  ├─ Section 3: JRPG             │  No Shop                     │
│  │  ├─ Level 1 (3 enemies)     │  (keep playing!)            │
│  │  └─ Boss (health=250)  ─────┘                              │
│  │                                                              │
│  └─ LOOP COMPLETE! ──────────> [SHOP] 💰                      │
│                                   │                             │
│  Loop 2 (Difficulty: 1.5x)       │ Buy Upgrades               │
│  ├─ Section 1: Invaders <────────┘                            │
│  │  ├─ Level 1 (24 enemies, health=15)                        │
│  │  └─ Boss (health=225)                                       │
│  ├─ Section 2: Sidescroll                                      │
│  ├─ Section 3: JRPG                                            │
│  └─ LOOP COMPLETE! ──────────> [SHOP] 💰                      │
│                                                                 │
│  Loop 3 (Difficulty: 2.0x) ...                                 │
│                                                                 │
│  (Continues infinitely with increasing difficulty)             │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    DEATH FLOW                                   │
│                                                                 │
│  Playing Loop 2, Section 2, Level 1                            │
│  │                                                              │
│  ├─ Player Dies ❌                                             │
│  │                                                              │
│  └─ [SHOP] 💰                                                  │
│      │                                                          │
│      ├─ Buy Upgrades                                           │
│      │                                                          │
│      └─ Restart from beginning of current section              │
│         (Loop 2, Section 2, Level 1)                           │
└─────────────────────────────────────────────────────────────────┘
```

## Section Anatomy

```
┌────────────────────────────────────────────────────────┐
│  SECTION: Space Invaders                               │
├────────────────────────────────────────────────────────┤
│  Genre: "invaders"                                     │
│  Name: "Sector 1: Space Invaders"                      │
│                                                        │
│  Levels:                                               │
│  ┌────────────────────────────────────────┐          │
│  │ Level 1                                 │          │
│  │ - Genre: invaders                       │          │
│  │ - Difficulty: 1.0                       │          │
│  │ - Enemies: 24 (3 rows x 8 cols)        │          │
│  │ - Enemy Types: basic, shooter, tank     │          │
│  └────────────────────────────────────────┘          │
│                                                        │
│  Boss:                                                 │
│  ┌────────────────────────────────────────┐          │
│  │ Invaders Boss                           │          │
│  │ - Base Health: 100                      │          │
│  │ - Traits: rapid_fire, spread_shot       │          │
│  │ - Mechanics: bullet patterns, teleport  │          │
│  └────────────────────────────────────────┘          │
│                                                        │
│  Shop Items (Available when loop completes):          │
│  ├─ invaders_spread_shot (50 coins)                  │
│  ├─ invaders_rapid_fire (40 coins)                   │
│  ├─ invaders_shield (80 coins)                       │
│  ├─ invaders_bomb (100 coins)                        │
│  └─ invaders_extra_life (60 coins)                   │
└────────────────────────────────────────────────────────┘
```

## Difficulty Scaling

```
Loop 1:  Multiplier = 1.0x
├─ Basic Enemy Health: 10 * 1.0 = 10
├─ Tank Enemy Health: 30 * 1.0 = 30
├─ Boss Health: 100 * 1.0 * 1.5 = 150
└─ Coin Drops: 1 coin per basic enemy

Loop 2:  Multiplier = 1.5x
├─ Basic Enemy Health: 10 * 1.5 = 15
├─ Tank Enemy Health: 30 * 1.5 = 45
├─ Boss Health: 100 * 1.5 * 1.5 = 225
└─ Coin Drops: 1.5 coins per basic enemy

Loop 3:  Multiplier = 2.0x
├─ Basic Enemy Health: 10 * 2.0 = 20
├─ Tank Enemy Health: 30 * 2.0 = 60
├─ Boss Health: 100 * 2.0 * 1.5 = 300
└─ Coin Drops: 2 coins per basic enemy

Loop N:  Multiplier = 1.0 + (N-1) * 0.5
```

## Currency Economy

```
┌─────────────────────────────────────────────────┐
│  EARNING COINS                                  │
├─────────────────────────────────────────────────┤
│  Enemy Defeats:                                 │
│  ├─ Basic Enemy:    1 coin × loop_multiplier   │
│  ├─ Shooter Enemy:  2 coins × loop_multiplier  │
│  ├─ Tank Enemy:     3 coins × loop_multiplier  │
│  └─ Bouncer Enemy:  2 coins × loop_multiplier  │
│                                                 │
│  Boss Defeat:       50 coins × loop_multiplier │
│  Section Complete:  25 coins × loop_multiplier │
│  Loop Complete:    200 coins × loop_multiplier │
└─────────────────────────────────────────────────┘

Example: Loop 2 (1.5x multiplier)
- Kill basic enemy: 1.5 coins
- Kill tank enemy: 4.5 coins
- Defeat boss: 75 coins
- Complete section: 37.5 coins
- Complete loop: 300 coins
Total for full loop 2: ~600+ coins (depending on kills)
```

## Shop Trigger Logic

```
┌────────────────────────────────────────────────┐
│  SHOP APPEARS WHEN:                            │
├────────────────────────────────────────────────┤
│                                                │
│  1. LOOP COMPLETE ✓                           │
│     - All sections finished                    │
│     - About to start new loop                  │
│     - Reward: 200 bonus coins                  │
│                                                │
│  2. PLAYER DIES ✓                             │
│     - Lost all lives                           │
│     - Can buy upgrades before retry            │
│     - Restart from current section start       │
│                                                │
│  SHOP DOES NOT APPEAR:                        │
│  ✗ After beating a boss (unless loop complete)│
│  ✗ After completing a level                   │
│  ✗ After completing a section                 │
│                                                │
└────────────────────────────────────────────────┘
```

## Upgrade System

```
┌──────────────────────────────────────────────────────────┐
│  GENRE-SPECIFIC UPGRADES                                 │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  When in INVADERS section, shop shows:                  │
│  ┌────────────────────────────────────────────┐        │
│  │ 💥 Spread Shot      [50 coins] Lv 0/3     │        │
│  │ ⚡ Rapid Fire      [40 coins] Lv 0/3     │        │
│  │ 🛡️ Energy Shield    [80 coins] Owned/1    │        │
│  │ 💣 Smart Bomb      [100 coins] Lv 0/3     │        │
│  │ ❤️ Extra Life       [60 coins] Lv 0/5     │        │
│  └────────────────────────────────────────────┘        │
│                                                          │
│  When in SIDESCROLL section, shop shows:                │
│  ┌────────────────────────────────────────────┐        │
│  │ 🚀 Afterburner     [40 coins] Lv 0/3      │        │
│  │ 🎯 Homing Missiles [70 coins] Lv 0/3      │        │
│  │ 🛡️ Force Field     [90 coins] Lv 0/3      │        │
│  │ 🤖 Combat Drone    [120 coins] Lv 0/2     │        │
│  │ ❤️ Extra Life      [60 coins] Lv 0/5      │        │
│  └────────────────────────────────────────────┘        │
│                                                          │
│  When in JRPG section, shop shows:                      │
│  ┌────────────────────────────────────────────┐        │
│  │ ❤️ HP Boost        [50 coins] Lv 0/5      │        │
│  │ ⚔️ Power Up        [60 coins] Lv 0/5      │        │
│  │ 🛡️ Armor Up        [50 coins] Lv 0/5      │        │
│  │ ✨ Critical Edge   [70 coins] Lv 0/3      │        │
│  │ 🔥 Phoenix Down    [150 coins] Owned/1    │        │
│  └────────────────────────────────────────────┘        │
│                                                          │
│  Upgrades are PERSISTENT across all loops!              │
└──────────────────────────────────────────────────────────┘
```

## Adding New Sections - Step by Step

```
1. Define Section Config
   └─> game_architecture.py
       └─> SectionRegistry.create_your_section()

2. Define Upgrades
   └─> game_architecture.py
       └─> UpgradeRegistry.get_upgrades_for_genre()

3. Implement Gameplay
   └─> game.py or new file
       └─> update_your_genre()
       └─> draw_your_genre()

4. Add to Registry
   └─> game_architecture.py
       └─> SectionRegistry.get_all_sections()
           └─> Add your section to the list

5. Done! 
   └─> Your section is now in the loop rotation
```

## Code Organization

```
game_architecture.py
├─ SectionConfig         (Define sections)
├─ LevelConfig           (Define levels)
├─ BossConfig            (Define bosses)
├─ GameProgress          (Track player progress)
├─ DifficultyScaler      (Calculate scaled values)
├─ SectionRegistry       (All section definitions)
├─ UpgradeRegistry       (All upgrade definitions)
├─ CurrencySystem        (Coin calculations)
└─ GameFlowController    (Main controller)

space_invaders.py
└─ Game logic functions (use GameFlowController)

game.py
├─ SpaceInvadersGame class
├─ Uses GameFlowController
├─ update_invaders()
├─ update_sidescroll()
├─ update_jrpg()
└─ Shop logic (triggered by controller)

sprites.py
└─ Visual assets for all genres
```

## Key Design Principles

✅ **Single Source of Truth**: All sections defined in `SectionRegistry`  
✅ **Genre Isolation**: Each genre has its own upgrades and mechanics  
✅ **Scalable Difficulty**: Automatic scaling via `DifficultyScaler`  
✅ **Clean Progression**: Clear flow through sections → loops  
✅ **Meaningful Rewards**: Shop only at impactful moments  
✅ **Easy Extension**: Add new genres by implementing one function  

## Example: Adding a Rhythm Game Section

```python
# 1. Define Section
@staticmethod
def create_rhythm_section() -> SectionConfig:
    return SectionConfig(
        section_id="rhythm",
        name="Sector 4: The Dance Floor",
        genre="rhythm",
        levels=[
            LevelConfig(genre="rhythm", difficulty_base=1.0, enemy_count_base=50),
        ],
        boss=BossConfig(
            genre="rhythm",
            health_base=200,
            special_mechanics={"bpm": 140, "perfect_hits_required": 100}
        ),
        shop_items=[
            "rhythm_timing_window",
            "rhythm_combo_multiplier",
            "rhythm_auto_hit",
        ]
    )

# 2. Add to Registry
@staticmethod
def get_all_sections() -> List[SectionConfig]:
    return [
        SectionRegistry.create_invaders_section(),
        SectionRegistry.create_sidescroll_section(),
        SectionRegistry.create_jrpg_section(),
        SectionRegistry.create_rhythm_section(),  # <-- NEW!
    ]

# 3. Define Upgrades
"rhythm_timing_window": UpgradeConfig(
    "rhythm_timing_window", "Perfect Timing",
    "+10% timing window", 50, 5, "numeric", "rhythm"
),
"rhythm_combo_multiplier": UpgradeConfig(
    "rhythm_combo_multiplier", "Combo King",
    "+25% combo score", 70, 3, "numeric", "rhythm"
),
"rhythm_auto_hit": UpgradeConfig(
    "rhythm_auto_hit", "Auto Perfect",
    "Auto-hit 10% of notes", 150, 1, "boolean", "rhythm"
),

# 4. Implement gameplay in game.py
def update_rhythm(self):
    # Your rhythm game logic
    # Use flow.progress.current_loop for difficulty scaling
    pass
```

That's it! The rhythm section is now part of the game loop.
