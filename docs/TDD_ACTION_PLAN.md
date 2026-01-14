# 🎯 TDD Action Plan - Genre-Switching Roguelite

## Core TDD Philosophy

**RED → GREEN → REFACTOR**

Every feature follows this cycle:
1. **RED**: Write failing test that describes desired behavior
2. **GREEN**: Write minimal code to make test pass
3. **REFACTOR**: Clean up code while keeping tests green

**NO CODE WITHOUT TESTS. NO EXCEPTIONS.**

---

## Sprint 1: Critical Loop System Fixes

### Task 1.1: Difficulty Scaling System ⚡ CRITICAL

**Priority:** 🔴 P0 - Blocks all loop progression

**TDD Steps:**

#### Step 1: Write Tests FIRST (RED Phase)
```bash
# File: test_difficulty_scaling.spec.ts (or .py)
```

**Test Cases to Write:**
```python
class TestDifficultyScaling:
    def test_loop_multiplier_increases_each_loop(self):
        # Loop 1 = 1.0x
        assert get_loop_multiplier(1) == 1.0
        # Loop 2 = 1.5x
        assert get_loop_multiplier(2) == 1.5
        # Loop 3 = 2.0x
        assert get_loop_multiplier(3) == 2.0
        # Loop 10 = 5.5x
        assert get_loop_multiplier(10) == 5.5
    
    def test_enemy_health_scales_with_loop(self):
        base_health = 10
        loop_1_health = scale_enemy_health(base_health, loop=1)
        loop_2_health = scale_enemy_health(base_health, loop=2)
        
        assert loop_1_health == 10  # 10 * 1.0
        assert loop_2_health == 15  # 10 * 1.5
    
    def test_boss_health_scales_higher_than_enemies(self):
        base_health = 100
        loop_1_boss = scale_boss_health(base_health, loop=1)
        loop_1_enemy = scale_enemy_health(base_health, loop=1)
        
        # Boss should have 1.5x multiplier on top of loop multiplier
        assert loop_1_boss > loop_1_enemy
    
    def test_coin_rewards_scale_with_loop(self):
        base_coins = 1
        loop_1_coins = scale_coin_reward(base_coins, loop=1)
        loop_2_coins = scale_coin_reward(base_coins, loop=2)
        
        assert loop_1_coins == 1
        assert loop_2_coins == 1  # or 2, depending on rounding
    
    def test_loop_counter_persists_across_sections(self):
        game = create_game()
        game.current_loop = 1
        
        # Complete wave 9 (all sections)
        complete_wave(game, 9)
        
        # Should advance to loop 2
        assert game.current_loop == 2
    
    def test_loop_counter_resets_to_wave_1(self):
        game = create_game()
        game.current_loop = 1
        game.waves = 9
        
        advance_to_next_loop(game)
        
        assert game.current_loop == 2
        assert game.waves == 1  # Back to wave 1
```

**Run tests (should FAIL):**
```bash
pytest test_difficulty_scaling.py -v
# Expected: All tests fail (RED)
```

---

#### Step 2: Implement Minimal Code (GREEN Phase)

**File: `space_invaders.py`**
```python
def get_loop_multiplier(loop_number: int) -> float:
    """Calculate difficulty multiplier for given loop"""
    return 1.0 + (loop_number - 1) * 0.5

def scale_enemy_health(base_health: int, loop: int) -> int:
    multiplier = get_loop_multiplier(loop)
    return int(base_health * multiplier)

def scale_boss_health(base_health: int, loop: int) -> int:
    multiplier = get_loop_multiplier(loop)
    boss_multiplier = 1.5  # Bosses 50% harder
    return int(base_health * multiplier * boss_multiplier)

def scale_coin_reward(base_coins: int, loop: int) -> int:
    multiplier = get_loop_multiplier(loop)
    return max(1, int(base_coins * multiplier))
```

**File: `game.py`**
```python
class SpaceInvadersGame:
    def __init__(self):
        # ... existing init ...
        self.current_loop = 1  # NEW: Track current loop
    
    def advance_to_next_loop(self):
        """Move to next loop, reset waves"""
        self.current_loop += 1
        self.waves = 0
        # Spawn wave 1 with new difficulty
        self.aliens = create_alien_grid(wave=1, loop=self.current_loop)
```

**Update alien grid creation:**
```python
def create_alien_grid(wave=1, loop=1):
    """Create alien grid with scaled health"""
    aliens = []
    
    for row in range(3):
        for col in range(8):
            # Determine type...
            alien_type = determine_alien_type(row)
            
            # Calculate scaled health
            base_health = 2 ** (wave - 1)
            type_multiplier = get_alien_base_health(alien_type)
            
            # APPLY LOOP SCALING
            scaled_health = scale_enemy_health(
                base_health * type_multiplier, 
                loop
            )
            
            alien = {
                "x": 100 + col * 80,
                "y": 500 - row * 50,
                "health": scaled_health,
                "type": alien_type,
            }
            aliens.append(alien)
    return aliens
```

**Run tests (should PASS):**
```bash
pytest test_difficulty_scaling.py -v
# Expected: All tests pass (GREEN)
```

---

#### Step 3: Refactor (REFACTOR Phase)

**Refactoring checklist:**
- [ ] Extract magic numbers to constants
- [ ] Add docstrings to all functions
- [ ] Check for code duplication
- [ ] Ensure naming is clear

**Run tests after refactoring:**
```bash
pytest test_difficulty_scaling.py -v
# Expected: Still green after refactoring
```

---

#### Step 4: Integration Tests

**Test in actual game context:**
```python
class TestDifficultyScalingIntegration:
    def test_loop_2_enemies_harder_than_loop_1(self):
        game = create_game()
        
        # Loop 1
        game.current_loop = 1
        aliens_loop_1 = create_alien_grid(wave=1, loop=1)
        
        # Loop 2
        game.current_loop = 2
        aliens_loop_2 = create_alien_grid(wave=1, loop=2)
        
        # Same wave, different loop = harder
        assert aliens_loop_2[0]["health"] > aliens_loop_1[0]["health"]
    
    def test_victory_screen_advances_loop(self):
        game = create_game()
        game.current_loop = 1
        game.waves = 9
        
        # Defeat wave 9 boss
        # ... simulate boss defeat ...
        
        # Press R to continue
        game.on_key_press(arcade.key.R)
        
        assert game.current_loop == 2
        assert game.waves == 0  # Reset to beginning
```

---

#### Step 5: UI Integration

**Add to HUD (test-driven):**

```python
class TestLoopHUD:
    def test_hud_shows_loop_number(self):
        game = create_game()
        game.current_loop = 3
        
        hud_text = game.get_hud_text()
        
        assert "Loop: 3" in hud_text
    
    def test_hud_shows_difficulty_multiplier(self):
        game = create_game()
        game.current_loop = 5
        
        hud_text = game.get_hud_text()
        multiplier = get_loop_multiplier(5)  # 3.0x
        
        assert f"Difficulty: {multiplier}x" in hud_text
```

**Implementation:**
```python
# In draw() method
arcade.draw_text(
    f"Loop: {self.current_loop} | Difficulty: {get_loop_multiplier(self.current_loop)}x",
    10,
    SCREEN_HEIGHT - 60,
    arcade.color.YELLOW,
    16,
)
```

---

**Acceptance Criteria:**
- ✅ All tests pass
- ✅ Bot can play to Loop 5
- ✅ Loop 3 feels noticeably harder
- ✅ HUD shows loop number
- ✅ Victory screen shows next loop difficulty

**Estimated Time:** 2-3 hours

---

### Task 1.2: Fix Romance System with Tip Jar ❤️

**Priority:** 🔴 P0 - Blocks romance completion

**TDD Steps:**

#### Step 1: Write Tests (RED)

```python
class TestTipJarSystem:
    def test_tip_jar_exists_in_all_shopkeeper_inventories(self):
        for shopkeeper in get_shopkeeper_names():
            inventory = get_shopkeeper_inventory(shopkeeper)
            assert "tip_jar" in inventory
    
    def test_tip_jar_is_infinite_purchase(self):
        tip_jar = get_shop_items()["tip_jar"]
        assert tip_jar["max_level"] == 999
    
    def test_can_buy_tip_jar_even_when_all_items_maxed(self):
        player_data = create_player_with_all_upgrades_maxed()
        
        result = can_purchase_upgrade(player_data, "tip_jar")
        
        assert result == True
    
    def test_tip_jar_purchase_increases_hearts(self):
        player_data = get_default_player_data()
        player_data["total_coins"] = 100
        
        # Buy 5 tip jars (5 * 20 = 100 coins)
        for _ in range(5):
            result = purchase_upgrade(player_data, "tip_jar", "zara")
            player_data = result["player_data"]
        
        relationship = player_data["shopkeeper_relationships"]["zara"]
        hearts = calculate_hearts(relationship["coins_spent"])
        
        assert hearts == 5  # 100 coins / 20 = 5 hearts
    
    def test_can_romance_all_5_shopkeepers_with_tip_jar(self):
        player_data = get_default_player_data()
        player_data["total_coins"] = 500  # 100 per shopkeeper
        
        # Buy tip jars from each shopkeeper
        for shopkeeper in get_shopkeeper_names():
            for _ in range(5):  # 5 * 20 = 100 coins
                result = purchase_upgrade(player_data, "tip_jar", shopkeeper)
                player_data = result["player_data"]
        
        # Check all are romanceable
        for shopkeeper in get_shopkeeper_names():
            relationship = player_data["shopkeeper_relationships"][shopkeeper]
            assert is_romance_unlocked(relationship)
```

**Run (should FAIL initially):**
```bash
pytest test_tip_jar.py -v
```

---

#### Step 2: Implement (GREEN)

**File: `space_invaders.py`**

**Already exists! Just need to add to inventories:**

```python
def get_shopkeeper_inventory(shopkeeper_name):
    """Return which items each shopkeeper sells"""
    inventories = {
        "zara": [
            "extra_lives",
            "coin_magnet",
            "lucky_clover",
            "second_chance",
            "tip_jar",  # ALREADY HAS THIS!
        ],
        "blorp": [
            "shield_generator",
            "phoenix_rebirth",
            "regeneration",
            "invincibility_start",
            "tip_jar",  # ADD THIS
        ],
        "gleep": [
            "starting_spread",
            "starting_speed",
            "starting_count",
            "piercing_rounds",
            "boss_slayer",
            "tip_jar",  # ADD THIS
        ],
        "xylara": [
            "bullet_time",
            "rainbow_powerup",
            "ultimate_weapon",
            "time_lord",
            "tip_jar",  # ADD THIS
        ],
        "boltz": [
            "revenge_shot",
            "cosmic_armor",
            "tip_jar",  # ADD THIS
        ],
    }
    return inventories.get(shopkeeper_name, [])
```

**That's it! The tip_jar item already exists in `get_shop_items()`!**

**Run tests (should PASS):**
```bash
pytest test_tip_jar.py -v
```

---

#### Step 3: Integration Test

```python
class TestTipJarIntegration:
    def test_player_can_romance_all_after_buying_everything(self):
        # Simulate: Buy all 43 items from Zara
        player_data = get_default_player_data()
        player_data["total_coins"] = 60000
        
        # Max out all items with Zara
        for item_key in get_shop_items().keys():
            if item_key != "tip_jar":
                while can_purchase_upgrade(player_data, item_key):
                    result = purchase_upgrade(player_data, item_key, "zara")
                    if not result["success"]:
                        break
                    player_data = result["player_data"]
        
        # Now buy tip jars from other 4 shopkeepers
        for shopkeeper in ["blorp", "gleep", "xylara", "boltz"]:
            for _ in range(5):
                result = purchase_upgrade(player_data, "tip_jar", shopkeeper)
                player_data = result["player_data"]
        
        # All 5 should be romanceable
        romanceable_count = 0
        for shopkeeper in get_shopkeeper_names():
            rel = player_data["shopkeeper_relationships"][shopkeeper]
            if is_romance_unlocked(rel):
                romanceable_count += 1
        
        assert romanceable_count == 5
```

---

**Acceptance Criteria:**
- ✅ All tests pass
- ✅ Tip jar in all 5 shopkeeper inventories
- ✅ Can romance all 5 even after buying everything
- ✅ Bot can romance all 5 in test run

**Estimated Time:** 30 minutes

---

### Task 1.3: Victory Screen UX Improvements 🏆

**Priority:** 🟡 P1 - Important for player retention

**TDD Steps:**

#### Step 1: Write Tests (RED)

```python
class TestVictoryScreen:
    def test_victory_screen_shows_loop_number(self):
        game = create_game()
        game.current_loop = 3
        game.game_state = VICTORY
        
        victory_text = game.get_victory_screen_text()
        
        assert "Loop 3" in victory_text
    
    def test_victory_screen_shows_next_loop_difficulty(self):
        game = create_game()
        game.current_loop = 2
        game.game_state = VICTORY
        
        victory_text = game.get_victory_screen_text()
        next_multiplier = get_loop_multiplier(3)  # 2.0x
        
        assert f"+{int((next_multiplier - 1) * 100)}%" in victory_text
        # Should show "+100%" for loop 3 (2.0x = +100%)
    
    def test_victory_screen_title_shows_loop_complete(self):
        game = create_game()
        game.current_loop = 1
        game.game_state = VICTORY
        
        victory_text = game.get_victory_screen_text()
        
        assert "LOOP 1 COMPLETE" in victory_text
        assert "VICTORY" not in victory_text  # Changed!
    
    def test_pressing_r_advances_to_next_loop(self):
        game = create_game()
        game.current_loop = 1
        game.waves = 9
        game.game_state = VICTORY
        
        game.on_key_press(arcade.key.R)
        
        assert game.current_loop == 2
        assert game.waves == 0
        assert game.game_state == PLAYING
```

---

#### Step 2: Implement (GREEN)

**File: `game.py`**

```python
def draw_victory(self):
    """Render the victory screen"""
    
    # Title - shows current loop completion
    arcade.draw_text(
        f"🎉 LOOP {self.current_loop} COMPLETE! 🎉",
        SCREEN_WIDTH // 2,
        SCREEN_HEIGHT - 120,
        arcade.color.GOLD,
        70,
        anchor_x="center",
        bold=True,
    )
    
    # Next loop info
    next_loop = self.current_loop + 1
    next_multiplier = get_loop_multiplier(next_loop)
    difficulty_increase = int((next_multiplier - get_loop_multiplier(self.current_loop)) * 100)
    
    arcade.draw_text(
        f"Next: Loop {next_loop} - Difficulty +{difficulty_increase}%",
        SCREEN_WIDTH // 2,
        SCREEN_HEIGHT - 200,
        arcade.color.CYAN,
        24,
        anchor_x="center",
    )
    
    # Stats...
    # ... existing stats code ...
    
    # Continue options (updated)
    arcade.draw_text(
        "🛍️ Press ENTER to visit the Shop 🛍️",
        SCREEN_WIDTH // 2,
        100,
        arcade.color.GOLD,
        18,
        anchor_x="center",
        bold=True,
    )
    
    arcade.draw_text(
        f"Press R to Continue to Loop {next_loop}",
        SCREEN_WIDTH // 2,
        70,
        arcade.color.LIGHT_BLUE,
        16,
        anchor_x="center",
    )
```

**Update key handler:**
```python
# Victory screen controls
if self.game_state == VICTORY:
    if symbol == arcade.key.R:
        # Advance to next loop
        self.advance_to_next_loop()  # Uses new method
```

---

**Acceptance Criteria:**
- ✅ All tests pass
- ✅ Victory shows "LOOP X COMPLETE"
- ✅ Shows next loop difficulty increase
- ✅ R key advances to next loop
- ✅ Loop counter increments

**Estimated Time:** 1 hour

---

## Sprint 2: Genre-Specific Upgrades

### Task 2.1: Genre-Specific Shop Items 🎮

**Priority:** 🟡 P1 - Core feature for depth

**This uses the ALREADY DESIGNED `game_architecture.py` system!**

#### Step 1: Write Tests (RED)

```python
class TestGenreSpecificUpgrades:
    def test_invaders_shop_only_shows_invaders_upgrades(self):
        game = create_game()
        game.current_section = "invaders"
        
        shop_items = game.get_available_shop_items()
        
        # Should only have invaders items
        for item_key in shop_items.keys():
            assert item_key.startswith("invaders_") or item_key == "tip_jar"
    
    def test_sidescroll_shop_only_shows_sidescroll_upgrades(self):
        game = create_game()
        game.current_section = "sidescroll"
        
        shop_items = game.get_available_shop_items()
        
        for item_key in shop_items.keys():
            assert item_key.startswith("sidescroll_") or item_key == "tip_jar"
    
    def test_invaders_upgrades_only_work_in_invaders(self):
        game = create_game()
        game.current_section = "sidescroll"
        
        # Buy invaders_spread_shot
        player_data = get_default_player_data()
        player_data["permanent_upgrades"]["invaders_spread_shot"] = 3
        
        # Should NOT apply in sidescroll
        bullets = game.shoot_bullet(player_data)
        
        assert len(bullets) == 1  # Single bullet, not spread
    
    def test_genre_specific_upgrades_apply_in_correct_genre(self):
        game = create_game()
        game.current_section = "invaders"
        
        player_data = get_default_player_data()
        player_data["permanent_upgrades"]["invaders_spread_shot"] = 3
        
        # SHOULD apply in invaders
        bullets = game.shoot_bullet(player_data)
        
        assert len(bullets) == 3  # Spread shot active
```

---

#### Step 2: Implement Using `game_architecture.py` (GREEN)

**File: `game.py`**

```python
from game_architecture import (
    SectionRegistry,
    UpgradeRegistry,
    GameFlowController
)

class SpaceInvadersGame:
    def __init__(self):
        # ... existing init ...
        self.flow_controller = GameFlowController()
        self.current_section = "invaders"  # Track current genre
    
    def get_available_shop_items(self):
        """Get shop items for current section"""
        section = self.flow_controller.get_current_section()
        return UpgradeRegistry.get_upgrades_for_genre(section.genre)
    
    def is_upgrade_active(self, upgrade_key):
        """Check if upgrade should be active in current section"""
        upgrades = self.player_data["permanent_upgrades"]
        
        if upgrade_key not in upgrades:
            return False
        
        # Get upgrade config
        all_upgrades = UpgradeRegistry.get_upgrades_for_genre("all")
        upgrade_config = all_upgrades.get(upgrade_key)
        
        if not upgrade_config:
            return False
        
        # Check if genre matches
        section = self.flow_controller.get_current_section()
        if upgrade_config.genre_specific == section.genre:
            return True
        
        return False
```

**Update shooting logic:**
```python
def shoot_bullet(self):
    """Shoot bullet(s) based on active upgrades"""
    bullets = []
    
    # Check for spread shot (genre-specific)
    if self.is_upgrade_active("invaders_spread_shot"):
        level = self.player_data["permanent_upgrades"]["invaders_spread_shot"]
        # Create spread bullets
        offsets = [-20, 0, 20] if level >= 1 else [0]
        for offset in offsets:
            bullets.append(create_bullet(self.player["x"] + offset, self.player["y"]))
    else:
        bullets.append(create_bullet(self.player["x"], self.player["y"]))
    
    return bullets
```

---

**Acceptance Criteria:**
- ✅ All tests pass
- ✅ Each genre shows only its upgrades in shop
- ✅ Upgrades only work in their genre
- ✅ Tip jar still available everywhere

**Estimated Time:** 4-6 hours

---

## Task Files for Agents

### File 1: `tasks/task_1_1_difficulty_scaling.md`

```markdown
# Task: Implement Difficulty Scaling System

## Status: 🔴 Not Started

## Prerequisites
- Read `TDD_ACTION_PLAN.md` Task 1.1
- Read `game_architecture.py` DifficultyScaler class
- Understand RED-GREEN-REFACTOR cycle

## Steps

### RED Phase
1. Create `test_difficulty_scaling.py`
2. Write all test cases from action plan
3. Run tests - confirm they FAIL
4. Commit: "RED: Add difficulty scaling tests"

### GREEN Phase
1. Implement functions in `space_invaders.py`
2. Add `current_loop` to game state
3. Update `create_alien_grid()` to use loop parameter
4. Run tests - confirm they PASS
5. Commit: "GREEN: Implement difficulty scaling"

### REFACTOR Phase
1. Extract magic numbers to constants
2. Add docstrings
3. Run tests - confirm still GREEN
4. Commit: "REFACTOR: Clean up difficulty scaling code"

### Integration
1. Add loop counter to HUD
2. Test with bot to Loop 5
3. Commit: "INTEGRATE: Add loop counter to HUD"

## Acceptance Criteria
- [ ] All tests pass
- [ ] Loop counter visible on HUD
- [ ] Bot can reach Loop 5
- [ ] Loop 3 feels harder than Loop 1

## Estimated Time: 2-3 hours

## Next Task: task_1_2_tip_jar.md
```

---

### File 2: `tasks/task_1_2_tip_jar.md`

```markdown
# Task: Fix Romance System with Tip Jar

## Status: 🔴 Not Started

## Prerequisites
- Read `TDD_ACTION_PLAN.md` Task 1.2
- Understand romance/hearts system
- Know that tip_jar already exists in code!

## Steps

### RED Phase
1. Create `test_tip_jar.py`
2. Write all test cases
3. Run tests - should FAIL (tip_jar not in all inventories)
4. Commit: "RED: Add tip jar tests"

### GREEN Phase
1. Edit `get_shopkeeper_inventory()` in `space_invaders.py`
2. Add "tip_jar" to blorp, gleep, xylara, boltz inventories
3. Run tests - should PASS
4. Commit: "GREEN: Add tip jar to all shopkeepers"

### Integration
1. Test manually: buy all items, then buy tip jars
2. Verify can romance all 5 shopkeepers
3. Commit: "INTEGRATE: Verify tip jar system"

## Acceptance Criteria
- [ ] All tests pass
- [ ] Tip jar in all 5 shopkeeper inventories
- [ ] Can romance all 5 after buying everything
- [ ] Bot test confirms romancing all 5 works

## Estimated Time: 30 minutes

## Next Task: task_1_3_victory_ux.md
```

---

### File 3: `tasks/task_1_3_victory_ux.md`

```markdown
# Task: Improve Victory Screen UX

## Status: 🔴 Not Started

## Prerequisites
- Read `TDD_ACTION_PLAN.md` Task 1.3
- Task 1.1 (difficulty scaling) must be complete
- Understand loop progression

## Steps

### RED Phase
1. Create `test_victory_screen.py`
2. Write tests for loop messaging
3. Run tests - should FAIL
4. Commit: "RED: Add victory screen tests"

### GREEN Phase
1. Update `draw_victory()` in `game.py`
2. Change title to "LOOP X COMPLETE"
3. Add next loop difficulty info
4. Update R key handler to advance loop
5. Run tests - should PASS
6. Commit: "GREEN: Improve victory screen UX"

## Acceptance Criteria
- [ ] All tests pass
- [ ] Shows "LOOP X COMPLETE"
- [ ] Shows next loop difficulty increase
- [ ] R key advances to next loop
- [ ] Feels like "continue" not "game over"

## Estimated Time: 1 hour

## Next Task: task_2_1_genre_upgrades.md
```

---

**Estimated Time:** 30 minutes

---

## Sprint Summary

**Sprint 1 Total:** ~4 hours
- Task 1.1: Difficulty Scaling (2-3 hours)
- Task 1.2: Tip Jar Fix (30 min)
- Task 1.3: Victory UX (1 hour)

**Sprint 2 Total:** ~12 hours
- Task 2.1: Genre-Specific Upgrades (4-6 hours)
- Task 2.2: JRPG Skills System (4-6 hours)
- Task 2.3: Meta-Progression (2-4 hours)

**Sprint 3 Total:** ~6 hours
- Polish, juice, tutorial

**Sprint 4 Total:** ~24+ hours
- New genres (8 hours each)

---

## TDD Best Practices

### Always Follow This Order:
1. ✅ **Write test FIRST** (describe behavior)
2. ✅ **Run test, watch it FAIL** (confirm test works)
3. ✅ **Write minimal code** (make it pass)
4. ✅ **Run test, watch it PASS** (confirm implementation works)
5. ✅ **Refactor** (improve code quality)
6. ✅ **Run tests again** (confirm refactor didn't break anything)

### Never:
- ❌ Write code without a test
- ❌ Write tests after code is done
- ❌ Skip the RED phase
- ❌ Write complex code in GREEN phase
- ❌ Refactor without running tests

### Always:
- ✅ Commit after each phase (RED, GREEN, REFACTOR)
- ✅ Keep tests fast (< 1 second per test)
- ✅ One assertion per test when possible
- ✅ Test behavior, not implementation

---

## Running All Tests

```bash
# Run all tests
pytest -v

# Run specific test file
pytest test_difficulty_scaling.py -v

# Run specific test
pytest test_difficulty_scaling.py::TestDifficultyScaling::test_loop_multiplier -v

# Run with coverage
pytest --cov=. --cov-report=html

# Run only failing tests
pytest --lf -v
```

---

## Git Workflow

```bash
# Start task
git checkout -b feature/difficulty-scaling

# RED phase
git add test_difficulty_scaling.py
git commit -m "RED: Add difficulty scaling tests"

# GREEN phase
git add space_invaders.py game.py
git commit -m "GREEN: Implement difficulty scaling"

# REFACTOR phase
git add space_invaders.py
git commit -m "REFACTOR: Extract scaling constants"

# Integration
git add game.py
git commit -m "INTEGRATE: Add loop counter to HUD"

# Merge
git checkout main
git merge feature/difficulty-scaling
```

---

**Remember: TDD isn't slower - it's FASTER because you catch bugs immediately and refactor fearlessly!** ✨
