# Task 1.1: Implement Difficulty Scaling System ⚡

## Status: 🔴 Not Started

## Priority: P0 - CRITICAL (Blocks loop progression)

## Context
Currently, Loop 1 = Loop 10 in difficulty. Enemies always have the same HP regardless of loop number. This makes the game repetitive after completing the first 9 waves.

## Goal
Implement progressive difficulty scaling where each loop gets 50% harder:
- Loop 1: 1.0x multiplier
- Loop 2: 1.5x multiplier
- Loop 3: 2.0x multiplier
- Loop N: 1.0 + (N-1) * 0.5

## Prerequisites
- ✅ Read `TDD_ACTION_PLAN.md` Task 1.1
- ✅ Read `game_architecture.py` DifficultyScaler class
- ✅ Understand RED-GREEN-REFACTOR TDD cycle

## TDD Steps

### Phase 1: RED (Write Failing Tests)

**Create file:** `test_difficulty_scaling.py`

**Write these test cases:**

```python
import pytest
from space_invaders import (
    get_loop_multiplier,
    scale_enemy_health,
    scale_boss_health,
    scale_coin_reward,
    create_alien_grid,
)

class TestLoopMultiplier:
    """Test loop difficulty multiplier calculation"""
    
    def test_loop_1_has_1x_multiplier(self):
        assert get_loop_multiplier(1) == 1.0
    
    def test_loop_2_has_1_5x_multiplier(self):
        assert get_loop_multiplier(2) == 1.5
    
    def test_loop_3_has_2x_multiplier(self):
        assert get_loop_multiplier(3) == 2.0
    
    def test_loop_10_has_5_5x_multiplier(self):
        assert get_loop_multiplier(10) == 5.5


class TestEnemyHealthScaling:
    """Test enemy health scales with loops"""
    
    def test_base_health_scales_correctly(self):
        base = 10
        
        loop_1 = scale_enemy_health(base, loop=1)
        loop_2 = scale_enemy_health(base, loop=2)
        loop_3 = scale_enemy_health(base, loop=3)
        
        assert loop_1 == 10  # 10 * 1.0
        assert loop_2 == 15  # 10 * 1.5
        assert loop_3 == 20  # 10 * 2.0
    
    def test_alien_grid_uses_loop_parameter(self):
        aliens_loop_1 = create_alien_grid(wave=1, loop=1)
        aliens_loop_2 = create_alien_grid(wave=1, loop=2)
        
        # Same wave, different loop = different health
        assert aliens_loop_2[0]["health"] > aliens_loop_1[0]["health"]


class TestBossHealthScaling:
    """Test bosses scale harder than regular enemies"""
    
    def test_boss_health_is_1_5x_regular_enemies(self):
        base = 100
        
        enemy_health = scale_enemy_health(base, loop=1)
        boss_health = scale_boss_health(base, loop=1)
        
        # Boss should be 1.5x harder
        assert boss_health == int(enemy_health * 1.5)
    
    def test_boss_scales_with_loops(self):
        base = 100
        
        boss_loop_1 = scale_boss_health(base, loop=1)
        boss_loop_2 = scale_boss_health(base, loop=2)
        
        assert boss_loop_2 > boss_loop_1


class TestCoinRewardScaling:
    """Test coin rewards scale with difficulty"""
    
    def test_coins_scale_with_loop(self):
        base = 1
        
        coins_loop_1 = scale_coin_reward(base, loop=1)
        coins_loop_2 = scale_coin_reward(base, loop=2)
        
        assert coins_loop_1 == 1
        assert coins_loop_2 >= 1  # Scales up
    
    def test_coins_never_drop_below_1(self):
        # Even with fractional scaling, minimum 1 coin
        coins = scale_coin_reward(1, loop=1)
        assert coins >= 1
```

**Run tests (should FAIL):**
```bash
pytest test_difficulty_scaling.py -v
```

**Expected output:**
```
test_difficulty_scaling.py::TestLoopMultiplier::test_loop_1_has_1x_multiplier FAILED
... (more failures) ...
FAILED - All tests should fail (functions don't exist yet)
```

**Commit:**
```bash
git add test_difficulty_scaling.py
git commit -m "RED: Add difficulty scaling tests (failing)"
```

---

### Phase 2: GREEN (Make Tests Pass)

**Edit:** `space_invaders.py`

**Add these functions:**

```python
def get_loop_multiplier(loop_number: int) -> float:
    """Calculate difficulty multiplier for given loop
    
    Args:
        loop_number: Current loop (1, 2, 3, ...)
    
    Returns:
        Difficulty multiplier (1.0, 1.5, 2.0, ...)
    
    Examples:
        >>> get_loop_multiplier(1)
        1.0
        >>> get_loop_multiplier(2)
        1.5
        >>> get_loop_multiplier(10)
        5.5
    """
    return 1.0 + (loop_number - 1) * 0.5


def scale_enemy_health(base_health: int, loop: int) -> int:
    """Scale enemy health based on loop difficulty
    
    Args:
        base_health: Base HP without scaling
        loop: Current loop number
    
    Returns:
        Scaled health as integer
    """
    multiplier = get_loop_multiplier(loop)
    return int(base_health * multiplier)


def scale_boss_health(base_health: int, loop: int) -> int:
    """Scale boss health (1.5x harder than regular enemies)
    
    Args:
        base_health: Base boss HP
        loop: Current loop number
    
    Returns:
        Scaled boss health
    """
    multiplier = get_loop_multiplier(loop)
    boss_multiplier = 1.5  # Bosses are 50% harder
    return int(base_health * multiplier * boss_multiplier)


def scale_coin_reward(base_coins: int, loop: int) -> int:
    """Scale coin rewards with difficulty
    
    Args:
        base_coins: Base coin amount
        loop: Current loop number
    
    Returns:
        Scaled coins (minimum 1)
    """
    multiplier = get_loop_multiplier(loop)
    return max(1, int(base_coins * multiplier))
```

**Update `create_alien_grid()` to accept loop parameter:**

```python
def create_alien_grid(wave=1, loop=1):  # ADD loop parameter
    """Create alien grid with health based on wave AND loop"""
    aliens = []
    import random

    alien_types = ["basic", "shooter", "tank"]

    for row in range(3):
        for col in range(8):
            # ... type selection logic ...
            
            # Calculate base health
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
                "health": scaled_health,  # Use scaled health
                "type": alien_type,
            }
            aliens.append(alien)
    return aliens
```

**Run tests (should PASS):**
```bash
pytest test_difficulty_scaling.py -v
```

**Expected output:**
```
test_difficulty_scaling.py::TestLoopMultiplier::test_loop_1_has_1x_multiplier PASSED
... (all green) ...
====== 10 passed in 0.05s ======
```

**Commit:**
```bash
git add space_invaders.py
git commit -m "GREEN: Implement difficulty scaling functions"
```

---

### Phase 3: REFACTOR (Improve Code Quality)

**Refactoring checklist:**

1. **Extract constants:**
```python
# At top of space_invaders.py
LOOP_DIFFICULTY_INCREMENT = 0.5
BOSS_HEALTH_MULTIPLIER = 1.5
MIN_COIN_REWARD = 1
```

2. **Update functions to use constants:**
```python
def get_loop_multiplier(loop_number: int) -> float:
    return 1.0 + (loop_number - 1) * LOOP_DIFFICULTY_INCREMENT

def scale_boss_health(base_health: int, loop: int) -> int:
    multiplier = get_loop_multiplier(loop)
    return int(base_health * multiplier * BOSS_HEALTH_MULTIPLIER)
```

3. **Add type hints everywhere**
4. **Ensure docstrings are complete**
5. **Check for code duplication**

**Run tests (should still PASS):**
```bash
pytest test_difficulty_scaling.py -v
```

**Commit:**
```bash
git add space_invaders.py
git commit -m "REFACTOR: Extract scaling constants and improve docs"
```

---

### Phase 4: Integration with Game

**Edit:** `game.py`

**Add loop tracking:**

```python
class SpaceInvadersGame:
    def __init__(self):
        # ... existing init ...
        self.current_loop = 1  # NEW: Track current loop
    
    def start_new_run(self):
        # ... existing code ...
        self.current_loop = 1  # Reset on new run
    
    def advance_to_next_loop(self):
        """Advance to next loop (called from victory/shop)"""
        self.current_loop += 1
        self.waves = 0
        self.game_state = PLAYING
        
        # Spawn wave 1 with new difficulty
        self.aliens = create_alien_grid(wave=1, loop=self.current_loop)
        self.bullets = []
        self.powerups = []
        self.boss = None
        self.combo = create_combo_state()
```

**Update all alien creation calls:**

```python
# Find: create_alien_grid(wave=X)
# Replace: create_alien_grid(wave=X, loop=self.current_loop)

# Example:
self.aliens = create_alien_grid(wave=1, loop=self.current_loop)
```

**Update boss creation:**

```python
# In boss creation code:
self.boss = create_boss()
self.boss["health"] = scale_boss_health(
    self.boss["health"],
    self.current_loop
)
```

**Add to HUD:**

```python
def draw(self):
    # ... existing HUD code ...
    
    # Add loop counter
    multiplier = get_loop_multiplier(self.current_loop)
    arcade.draw_text(
        f"Loop: {self.current_loop} | Difficulty: {multiplier:.1f}x",
        10,
        SCREEN_HEIGHT - 60,
        arcade.color.YELLOW,
        16,
    )
```

**Test integration:**

```python
# test_difficulty_scaling.py - add integration tests

class TestDifficultyIntegration:
    """Test difficulty scaling in actual game"""
    
    def test_game_starts_at_loop_1(self):
        from game import SpaceInvadersGame
        game = SpaceInvadersGame()
        assert game.current_loop == 1
    
    def test_advance_loop_increments_counter(self):
        from game import SpaceInvadersGame
        game = SpaceInvadersGame()
        
        game.advance_to_next_loop()
        
        assert game.current_loop == 2
        assert game.waves == 0
```

**Commit:**
```bash
git add game.py test_difficulty_scaling.py
git commit -m "INTEGRATE: Add loop tracking to game and HUD"
```

---

### Phase 5: Verification

**Manual testing:**
1. Run game
2. Check HUD shows "Loop: 1 | Difficulty: 1.0x"
3. Complete waves 1-9
4. Press R to continue
5. Check HUD shows "Loop: 2 | Difficulty: 1.5x"
6. Verify enemies are tougher

**Bot testing:**
```bash
# Run bot to Loop 5
python autoplay_bot_full.py --time 600
```

**Check bot log:**
- Should reach Loop 2+
- Should show increased difficulty
- Enemies should have higher HP

---

## Acceptance Criteria

- [ ] All unit tests pass (10+ tests)
- [ ] Integration tests pass
- [ ] HUD shows current loop number
- [ ] HUD shows difficulty multiplier
- [ ] Enemies get harder each loop
- [ ] Bosses scale 1.5x harder than enemies
- [ ] Bot can play to Loop 5
- [ ] Code is clean and documented

## Estimated Time: 2-3 hours

## Dependencies
- None (this is first task)

## Blocks
- Task 1.3 (Victory Screen) - needs loop counter

## Next Task
→ `task_1_2_tip_jar.md`

---

## Notes

**Important:** Update ALL calls to `create_alien_grid()` to include loop parameter!

**Search for:**
```python
create_alien_grid(
```

**Common locations:**
- `start_new_run()`
- `advance_to_next_loop()`
- Wave completion logic
- Any place aliens are spawned

**Coin scaling integration:**
Update coin drop logic to use `scale_coin_reward()`:

```python
# OLD:
coins = CurrencySystem.get_enemy_coin_drop("basic", wave)

# NEW:
base_coins = CurrencySystem.get_enemy_coin_drop("basic", wave)
scaled_coins = scale_coin_reward(base_coins, self.current_loop)
```

---

## Troubleshooting

**Tests fail with "function not found":**
- Make sure functions are defined in `space_invaders.py`
- Check imports in test file

**Integration tests fail:**
- Verify `game.py` has `self.current_loop` attribute
- Check all `create_alien_grid()` calls include loop param

**HUD doesn't show loop:**
- Check `draw()` method has loop text
- Verify `get_loop_multiplier()` is imported

---

**Good luck! Remember: RED → GREEN → REFACTOR** ✨
