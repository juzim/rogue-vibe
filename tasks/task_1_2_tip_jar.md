# Task 1.2: Fix Romance System with Tip Jar ❤️

## Status: 🔴 Not Started

## Priority: P0 - CRITICAL (Blocks romance completion)

## Context
Current issue: Once player buys all 43 shop items from one shopkeeper (Zara), they can't romance the other 4 shopkeepers because there are no items left to purchase. This is a design flaw that blocks completion.

**Good news:** The solution already exists in the code! The "tip_jar" item exists with infinite purchases, it's just not available in all shopkeeper inventories.

## Goal
Add "tip_jar" to all 5 shopkeeper inventories so players can:
1. Buy all 43 upgrades from any shopkeeper
2. Still romance remaining shopkeepers by buying tip jars
3. Complete all 5 romances

## Prerequisites
- ✅ Read `TDD_ACTION_PLAN.md` Task 1.2
- ✅ Understand romance/hearts system
- ✅ Know that `tip_jar` item already exists!

## TDD Steps

### Phase 1: RED (Write Failing Tests)

**Create file:** `test_tip_jar.py`

```python
import pytest
from space_invaders import (
    get_shopkeeper_inventory,
    get_shopkeeper_names,
    get_shop_items,
    can_purchase_upgrade,
    purchase_upgrade,
    calculate_hearts,
    is_romance_unlocked,
    get_default_player_data,
)


class TestTipJarAvailability:
    """Test tip jar is available in all shops"""
    
    def test_tip_jar_exists_in_shop_items(self):
        items = get_shop_items()
        assert "tip_jar" in items
    
    def test_tip_jar_is_infinite_purchase(self):
        items = get_shop_items()
        tip_jar = items["tip_jar"]
        
        assert tip_jar["max_level"] == 999
        assert tip_jar["type"] == "numeric"
    
    def test_tip_jar_in_all_shopkeeper_inventories(self):
        shopkeepers = get_shopkeeper_names()
        
        for shopkeeper in shopkeepers:
            inventory = get_shopkeeper_inventory(shopkeeper)
            assert "tip_jar" in inventory, \
                f"tip_jar missing from {shopkeeper}'s inventory"


class TestTipJarPurchasing:
    """Test tip jar can be purchased multiple times"""
    
    def test_can_buy_tip_jar_even_when_all_items_maxed(self):
        # Create player with all upgrades maxed
        player_data = get_default_player_data()
        player_data["total_coins"] = 10000
        
        # Max out all non-tip_jar items
        for item_key in get_shop_items().keys():
            if item_key != "tip_jar":
                player_data["permanent_upgrades"][item_key] = 999
        
        # Should still be able to buy tip jar
        can_buy = can_purchase_upgrade(player_data, "tip_jar")
        assert can_buy == True
    
    def test_tip_jar_builds_hearts(self):
        player_data = get_default_player_data()
        player_data["total_coins"] = 100
        
        # Buy 5 tip jars (5 * 20 = 100 coins)
        for _ in range(5):
            result = purchase_upgrade(player_data, "tip_jar", "zara")
            assert result["success"]
            player_data = result["player_data"]
        
        # Should have spent 100 coins on Zara
        relationship = player_data["shopkeeper_relationships"]["zara"]
        assert relationship["coins_spent"] == 100
        
        # 100 coins / 20 = 5 hearts
        hearts = calculate_hearts(relationship["coins_spent"])
        assert hearts == 5
    
    def test_can_buy_multiple_tip_jars_sequentially(self):
        player_data = get_default_player_data()
        player_data["total_coins"] = 200
        
        # Buy 10 tip jars
        for i in range(10):
            result = purchase_upgrade(player_data, "tip_jar", "blorp")
            assert result["success"], f"Failed on tip jar #{i+1}"
            player_data = result["player_data"]
        
        # Should have spent 200 coins
        relationship = player_data["shopkeeper_relationships"]["blorp"]
        assert relationship["coins_spent"] == 200


class TestRomanceWithTipJar:
    """Test can romance all shopkeepers using tip jar"""
    
    def test_can_romance_all_5_shopkeepers_with_tip_jar(self):
        player_data = get_default_player_data()
        player_data["total_coins"] = 500  # 100 per shopkeeper
        
        # Buy tip jars from each shopkeeper to reach 5 hearts
        for shopkeeper in get_shopkeeper_names():
            for _ in range(5):  # 5 * 20 = 100 coins
                result = purchase_upgrade(player_data, "tip_jar", shopkeeper)
                assert result["success"], \
                    f"Failed to buy tip jar from {shopkeeper}"
                player_data = result["player_data"]
        
        # All 5 should be at 5 hearts
        for shopkeeper in get_shopkeeper_names():
            relationship = player_data["shopkeeper_relationships"][shopkeeper]
            hearts = calculate_hearts(relationship["coins_spent"])
            assert hearts == 5, \
                f"{shopkeeper} only has {hearts} hearts, expected 5"
            
            # Should unlock romance
            assert is_romance_unlocked(relationship), \
                f"{shopkeeper} romance not unlocked"
    
    def test_can_romance_after_buying_all_other_items(self):
        # Realistic scenario: buy everything from Zara, then tip jar others
        player_data = get_default_player_data()
        player_data["total_coins"] = 60000
        
        # Buy all items from Zara (simulate full purchase)
        all_items = get_shop_items()
        for item_key, item_config in all_items.items():
            if item_key == "tip_jar":
                continue
            
            max_level = item_config["max_level"]
            if item_config["type"] == "boolean":
                player_data["permanent_upgrades"][item_key] = True
            else:
                player_data["permanent_upgrades"][item_key] = max_level
            
            # Spend coins on Zara
            total_cost = 1000  # Simplified
            player_data["total_coins"] -= total_cost
            relationship = player_data["shopkeeper_relationships"]["zara"]
            relationship["coins_spent"] = relationship.get("coins_spent", 0) + total_cost
        
        # Zara should be romanceable
        zara_rel = player_data["shopkeeper_relationships"]["zara"]
        assert is_romance_unlocked(zara_rel)
        
        # Now buy tip jars from other 4 shopkeepers
        for shopkeeper in ["blorp", "gleep", "xylara", "boltz"]:
            for _ in range(5):
                result = purchase_upgrade(player_data, "tip_jar", shopkeeper)
                if not result["success"]:
                    # Need more coins
                    player_data["total_coins"] += 100
                    result = purchase_upgrade(player_data, "tip_jar", shopkeeper)
                player_data = result["player_data"]
        
        # All 5 should be romanceable
        romanceable_count = sum(
            1 for name in get_shopkeeper_names()
            if is_romance_unlocked(player_data["shopkeeper_relationships"][name])
        )
        assert romanceable_count == 5
```

**Run tests (should FAIL):**
```bash
pytest test_tip_jar.py -v
```

**Expected failures:**
```
test_tip_jar_in_all_shopkeeper_inventories FAILED
  AssertionError: tip_jar missing from blorp's inventory
  ... (similar for gleep, xylara, boltz)
```

**Commit:**
```bash
git add test_tip_jar.py
git commit -m "RED: Add tip jar availability tests (failing)"
```

---

### Phase 2: GREEN (Make Tests Pass)

**Edit:** `space_invaders.py`

**Find `get_shopkeeper_inventory()` function (around line 464):**

```python
def get_shopkeeper_inventory(shopkeeper_name):
    """Return which items each shopkeeper sells (shopkeeper-specific inventory)"""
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
            "tip_jar",  # ADD THIS LINE
        ],
        "gleep": [
            "starting_spread",
            "starting_speed",
            "starting_count",
            "piercing_rounds",
            "boss_slayer",
            "tip_jar",  # ADD THIS LINE
        ],
        "xylara": [
            "bullet_time",
            "rainbow_powerup",
            "ultimate_weapon",
            "time_lord",
            "tip_jar",  # ADD THIS LINE
        ],
        "boltz": [
            "revenge_shot", 
            "cosmic_armor", 
            "tip_jar",  # ADD THIS LINE
        ],
    }
    return inventories.get(shopkeeper_name, [])
```

**That's it! Just add 4 lines.**

**Run tests (should PASS):**
```bash
pytest test_tip_jar.py -v
```

**Expected output:**
```
test_tip_jar.py::TestTipJarAvailability::test_tip_jar_exists_in_shop_items PASSED
test_tip_jar.py::TestTipJarAvailability::test_tip_jar_is_infinite_purchase PASSED
test_tip_jar.py::TestTipJarAvailability::test_tip_jar_in_all_shopkeeper_inventories PASSED
... (all green)
====== 9 passed in 0.08s ======
```

**Commit:**
```bash
git add space_invaders.py
git commit -m "GREEN: Add tip jar to all shopkeeper inventories"
```

---

### Phase 3: REFACTOR (Already Clean!)

**Check:**
- [ ] Code is readable? ✅
- [ ] No duplication? ✅
- [ ] Clear naming? ✅

**Nothing to refactor - the code is already clean!**

---

### Phase 4: Integration Testing

**Manual test:**

1. Run game
2. Go to shop
3. Buy all items from Zara
4. Verify "Tip Jar" appears in inventory
5. Buy 5 tip jars from Zara (100 coins)
6. Check Zara has 5 hearts
7. Go to shop again (different shopkeeper)
8. Buy 5 tip jars from Blorp
9. Check Blorp has 5 hearts
10. Repeat for all 5 shopkeepers

**Bot test:**

```python
# test_tip_jar.py - add bot simulation

class TestTipJarBotSimulation:
    """Simulate bot behavior with tip jar"""
    
    def test_bot_can_romance_all_5_with_tip_jar_strategy(self):
        # Give bot enough coins
        player_data = get_default_player_data()
        player_data["total_coins"] = 60500
        
        # Strategy 1: Buy all items first
        # ... (buy all 43 items)
        
        # Strategy 2: Use tip jar for remaining shopkeepers
        for shopkeeper in get_shopkeeper_names():
            relationship = player_data["shopkeeper_relationships"][shopkeeper]
            coins_needed = 100 - relationship.get("coins_spent", 0)
            
            if coins_needed > 0:
                tips_needed = (coins_needed + 19) // 20  # Round up
                
                for _ in range(tips_needed):
                    result = purchase_upgrade(
                        player_data, 
                        "tip_jar", 
                        shopkeeper
                    )
                    if result["success"]:
                        player_data = result["player_data"]
        
        # Verify all romanceable
        for shopkeeper in get_shopkeeper_names():
            rel = player_data["shopkeeper_relationships"][shopkeeper]
            assert is_romance_unlocked(rel), \
                f"Failed to romance {shopkeeper}"
```

**Run:**
```bash
pytest test_tip_jar.py::TestTipJarBotSimulation -v
```

---

### Phase 5: Documentation

**Update `DATING_SYSTEM_GUIDE.md`:**

Add section:
```markdown
## Tip Jar System

**Can't romance everyone?** Use the Tip Jar!

If you've already bought all items from one shopkeeper, you can still 
romance the others by purchasing "Tip Jar" items.

**Tip Jar Details:**
- Cost: 20 coins
- Unlimited purchases
- Available from ALL shopkeepers
- Builds relationship hearts just like regular purchases

**Strategy:**
1. Buy all 43 upgrades (any shopkeeper)
2. Romance remaining shopkeepers with Tip Jar
3. Cost: ~100 coins per shopkeeper for 5 hearts
```

---

## Acceptance Criteria

- [ ] All tests pass (9+ tests)
- [ ] Tip jar in all 5 shopkeeper inventories
- [ ] Can purchase tip jar infinitely
- [ ] Tip jar purchases build hearts
- [ ] Can romance all 5 shopkeepers even after buying everything
- [ ] Bot test confirms strategy works
- [ ] Documentation updated

## Estimated Time: 30 minutes

## Dependencies
- None (independent task)

## Blocks
- None

## Next Task
→ `task_1_3_victory_ux.md`

---

## Notes

**The tip jar item already exists!**

Check `get_shop_items()` around line 500:
```python
"tip_jar": {
    "name": "Tip Jar",
    "description": "Leave a tip! (Builds relationship)",
    "base_price": 20,
    "value_multiplier": 1.0,
    "max_level": 999,  # Infinite purchases!
    "type": "numeric",
}
```

**It just wasn't in all shopkeeper inventories!**

This is a **4-line fix** but needs tests to verify it works correctly.

---

## Troubleshooting

**Tests still fail after adding tip_jar:**
- Check spelling: "tip_jar" (underscore, not hyphen)
- Verify it's in the list, not outside
- Check all 5 shopkeepers have it

**Can't purchase tip jar:**
- Verify player has coins
- Check `can_purchase_upgrade()` logic
- Ensure max_level is 999

**Hearts not increasing:**
- Check `calculate_hearts()` function
- Verify coins_spent is being tracked
- Should be: coins_spent / 20 = hearts

---

**This is the easiest task! Just add 4 lines and write tests.** ✨
