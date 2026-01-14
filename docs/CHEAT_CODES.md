# 🎮 Cheat Codes & Debug Commands

## Overview

This document contains all cheat codes and debug commands available in the game. These are designed for testing, debugging, and having fun!

**Note:** Cheat codes work during gameplay (not on start/game over/victory screens).

---

## 🕹️ Cheat Codes

### Game Mode Cheats

#### `[S]` - Jump to Sidescroll Mode
**Usage:** Press `S` during gameplay  
**Effect:** 
- Instantly switches to Sidescroll Shooter mode
- Sets wave to 4 (start of sidescroll section)
- Preserves your current stats and upgrades

**Use Case:** Testing sidescroll mechanics without playing through Space Invaders

---

#### `[J]` - Jump to JRPG Mode
**Usage:** Press `J` during gameplay  
**Effect:**
- Instantly switches to JRPG Combat mode
- Sets wave to 7 (start of JRPG section)
- Preserves your current stats and upgrades

**Use Case:** Testing JRPG battles without playing through earlier sections

---

#### `[M]` - Jump to Match-3 Mode ✨ NEW!
**Usage:** Press `M` during gameplay  
**Effect:**
- Instantly switches to Match-3 Puzzle mode
- Sets wave to 10 (start of match-3 section)
- Preserves your current stats and upgrades

**Use Case:** Testing Match-3 mechanics without playing through earlier sections

**Note:** Match-3 rendering in game.py coming soon - logic is complete!

---

### Boss Battle Cheats

#### `[1]` - Jump to Sidescroll Boss
**Usage:** Press `1` during gameplay  
**Effect:**
- Jumps to Wave 6 (Sidescroll Boss Fight)
- Enters sidescroll mode with boss active
- Boss has full health and abilities

**Use Case:** Quickly test sidescroll boss mechanics

---

#### `[2]` - Jump to JRPG Boss
**Usage:** Press `2` during gameplay  
**Effect:**
- Jumps to Wave 9 (JRPG Final Boss)
- Enters JRPG mode with boss battle active
- Boss has full health and special attacks

**Use Case:** Test JRPG boss encounters and mechanics

---

#### `[B]` - Spawn Boss Immediately
**Usage:** Press `B` during gameplay  
**Effect:**
- Clears all regular enemies
- Spawns a boss in current game mode
- Boss gets random traits/abilities

**Use Case:** Test boss mechanics in current section without waiting

---

### Player Power Cheats

#### `[G]` - God Mode
**Usage:** Press `G` during gameplay  
**Effect:**
- Sets player lives to 99
- Effectively makes you invincible
- Death still triggers shop, but you have many retries

**Use Case:** 
- Testing game mechanics without dying
- Exploring all sections without game over
- Speed testing full game loop

**Note:** You can still take damage, but with 99 lives you're practically immortal!

---

#### `[C]` - Add 100 Coins
**Usage:** Press `C` during gameplay  
**Effect:**
- Instantly adds 100 coins to your wallet
- Can be used repeatedly
- Great for testing shop purchases

**Use Case:**
- Testing shop items without grinding
- Buying all upgrades quickly
- Testing romance system (requires spending coins)

**Tip:** Press multiple times to get enough coins for expensive items!

---

## 🎯 Testing Workflows

### Quick Test All Sections
```
1. Start game
2. Press [G] for god mode
3. Press [C] several times for coins
4. Press [S] to test Sidescroll
5. Press [J] to test JRPG
6. Visit shop and buy upgrades
```

### Boss Rush Mode
```
1. Start game
2. Press [G] for god mode
3. Press [B] to spawn Invaders boss
4. Defeat boss
5. Press [1] for Sidescroll boss
6. Defeat boss
7. Press [2] for JRPG boss
8. Defeat boss
```

### Shop Testing
```
1. Start game
2. Press [C] repeatedly (10+ times) for 1000+ coins
3. Die intentionally or complete a wave
4. Enter shop and test all items
5. Test romance system by buying from same shopkeeper
```

### Speed Run Practice
```
1. Press [G] for god mode
2. Play through sections normally
3. Learn enemy patterns without fear of death
4. Use [C] if you need coins
```

---

## 🛠️ Developer Notes

### Cheat Code Implementation

**Location:** `game.py` around line 2644-2687

**How It Works:**
- Cheat codes are checked in `on_key_press()` method
- Only active during `PLAYING`, `SHOP`, `JRPG`, `SIDESCROLL`, `DATING` states
- Each cheat modifies game state directly
- Cheats print confirmation to console

**Adding New Cheats:**
```python
# In on_key_press() method, after line 2687:
elif symbol == arcade.key.X:  # Your key
    print("🎮 CHEAT: Your cheat description!")
    # Your cheat effect here
    return
```

---

## 🎲 Fun Challenges

### No-Cheat Challenges
- **Ironman:** Beat all 4 sections without god mode
- **Minimalist:** Complete a loop without buying any upgrades
- **Pacifist:** Try to avoid killing enemies (impossible but fun!)

### Cheat-Enhanced Challenges
- **Boss Rush:** Use cheats to fight all bosses back-to-back
- **Shopping Spree:** Get 10,000 coins and buy everything
- **Romance All:** Use coins to romance all 5 shopkeepers

---

## 📋 Cheat Code Quick Reference

| Key | Cheat | Effect |
|-----|-------|--------|
| `S` | Sidescroll Mode | Jump to Wave 4 (Sidescroll) |
| `J` | JRPG Mode | Jump to Wave 7 (JRPG) |
| `M` | Match-3 Mode | Jump to Wave 10 (Match-3) ✨ |
| `1` | Sidescroll Boss | Jump to Wave 6 Boss |
| `2` | JRPG Boss | Jump to Wave 9 Boss |
| `B` | Spawn Boss | Spawn boss in current mode |
| `G` | God Mode | 99 lives |
| `C` | Add Coins | +100 coins |

---

## ⚠️ Known Limitations

### What Cheats DON'T Do

1. **Can't Skip Victory Screen**
   - Cheats are disabled on victory/game over screens
   - Must restart or continue normally

2. **Can't Jump to Specific Waves**
   - Only predefined jumps available (S, J, 1, 2)
   - Can't jump to Wave 1, 2, 5, 8, etc. directly

3. **Can't Modify Boss Health**
   - Boss spawns with normal health
   - Use god mode and play normally

4. **Can't Unlock All Shop Items**
   - Shop items are tied to game architecture
   - Use coin cheat and buy manually

5. **Can't Skip Shop/Dating**
   - Must press ESC to exit normally
   - No cheat to auto-purchase or auto-romance

---

## 🎪 Easter Eggs

While not technically cheats, here are some fun discoveries:

### Hidden Mechanics
- **Combo System:** In Sidescroll mode, kill enemies rapidly for score multipliers
- **Critical Hits:** In JRPG mode, 20% chance for 2x damage
- **Boss Traits:** Bosses get random abilities - try spawning multiple times!
- **Romance Bonuses:** Each shopkeeper gives unique permanent bonuses

### Funny Interactions
- **Invincibility Flash:** When invincible, player flashes - looks like disco mode!
- **Control Inversion:** Some enemy bullets invert your controls (chaotic fun)
- **Dating Choices:** Each shopkeeper has different favorite date locations
- **Shopkeeper Personalities:** Gleep is sassy, Boltz speaks in robot, etc.

---

## 🐛 Debugging Tools

### Console Output

When using cheats, watch the console for:
```
🎮 CHEAT: God mode activated! (99 lives)
🎮 CHEAT: +100 coins!
🎮 CHEAT: Jumping to JRPG mode!
```

### Useful Console Info
- Wave transitions
- Boss trait assignments
- Shop purchases
- Romance unlocks
- Death triggers

---

## 📝 Testing Checklist

Use these cheats to systematically test the game:

### Core Mechanics
- [ ] Test Space Invaders (default start)
- [ ] Test Sidescroll (`S` key)
- [ ] Test JRPG (`J` key)
- [ ] Test Match-3 (complete previous sections)

### Boss Battles
- [ ] Test Invaders Boss (`B` in invaders)
- [ ] Test Sidescroll Boss (`1` key)
- [ ] Test JRPG Boss (`2` key)
- [ ] Test Match-3 Boss (play through)

### Progression Systems
- [ ] Test Shop with coins (`C` for coins)
- [ ] Test Romance (spend 100 coins with one shopkeeper)
- [ ] Test Dating (unlock 5 hearts)
- [ ] Test Upgrades (buy items, test effects)

### Survival
- [ ] Test without God Mode (normal difficulty)
- [ ] Test with God Mode (`G` for immortality)
- [ ] Test death and shop flow
- [ ] Test loop progression

---

## 🎓 Advanced Techniques

### Frame-Perfect Testing
Use god mode (`G`) to:
- Learn enemy spawn patterns
- Practice boss dodging
- Test weapon timings
- Optimize routes

### Economy Testing
Use coin cheat (`C`) to:
- Calculate optimal upgrade paths
- Test all shop items
- Romance multiple shopkeepers
- Verify price scaling

### Section Testing
Use mode cheats (`S`, `J`) to:
- Test specific sections repeatedly
- Measure difficulty curves
- Balance enemy counts
- Verify boss mechanics

---

## 🚀 Pro Tips

### Speedrun Practice
1. Use `G` for god mode
2. Practice optimal paths through sections
3. Learn when to skip enemies vs. farm coins
4. Time your boss fights

### Content Creation
1. Use `C` to get coins for demonstrations
2. Use `S`/`J` to show specific sections
3. Use `B` to showcase boss fights
4. Use `G` to avoid death during recordings

### Balance Testing
1. Don't use god mode initially
2. Use coin cheat to test all upgrades
3. Use mode jumps to test each section
4. Document which cheats were used in bug reports

---

## 🎉 Have Fun!

Cheat codes are here to make development and testing easier - and to have fun! 

**Remember:** 
- Cheats are for testing and experimentation
- The "real" game experience is without cheats
- But there's nothing wrong with a little chaos!

**Enjoy breaking the game!** 🎮✨

---

**Last Updated:** 2026-01-14  
**Game Version:** v0.1.0  
**Cheat Codes:** 8 total  
**Total Sections:** 4 (dynamically extensible!)  
**Total Waves:** 12 (3 waves per section)

### 9. [N] - Next Wave (Universal Skip)

**Purpose:** Skip current wave/mode in ANY game state

**Effect:**
- **Invaders:** Clears aliens and boss
- **Sidescroll:** Sets duration to 601 to trigger end
- **JRPG:** Defeats all enemies and boss instantly
- **Match-3:** Forces completion and advances wave
- Works universally across all 4 sections

**Use Cases:**
- Test wave progression without playing
- Quickly reach specific sections
- Debug transition logic between modes
- Verify all 4 sections are accessible

