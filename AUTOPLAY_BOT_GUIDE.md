# 🤖 Autoplay Bot Guide

## What It Does

The autoplay bot is an AI that plays your Space Invaders game automatically. It's perfect for:
- **Debugging** - Watch the game run and spot bugs visually
- **Testing** - See how far the AI can progress
- **Sidescroll analysis** - Reach wave 3 to see the sidescroll mode in action
- **Fun** - Watch a robot play your game!

---

## Quick Start

### Option 1: Watch the Bot Play (Recommended)
```bash
./watch_bot.sh
```
This opens the game window and you can watch the bot play for 2 minutes.

### Option 2: Run with Custom Time
```bash
source .venv/bin/activate
python autoplay_bot.py --time 30  # Run for 30 seconds
```

### Option 3: Run Indefinitely
```bash
python autoplay_bot.py --time 0  # Runs until game over or you press ESC
```

---

## Bot Behavior

### 🎮 **Playing Mode (Wave 1-6)**
The bot will:
- ✅ Track nearest enemy (alien or boss)
- ✅ Move left/right to align with enemies
- ✅ Shoot constantly
- ✅ Dodge incoming bullets by detecting danger zones
- ✅ Smart dodging (moves away from bullet trajectory)

**Strategy:**
- Follows nearest alien
- Detects bullets within 50px radius
- Dodges for 30 frames when danger detected
- Shoots continuously

### 🛒 **Shop Mode**
The bot will:
- ✅ Buy the cheapest affordable item every second
- ✅ Automatically spend coins on upgrades
- ✅ Romance shopkeepers when 5 hearts reached
- ✅ Return to playing after 2 seconds

**Strategy:**
- Scans shop items from cheapest to most expensive
- Buys first affordable item
- Builds relationship hearts naturally through purchases

### 💕 **Dating Mode**
The bot will:
- ✅ Automatically accept romance at 5 hearts
- ✅ Choose first date option
- ✅ Unlock romance bonuses
- ✅ Return to shop

### ⚔️ **JRPG Mode (Wave 5)**
The bot will:
- ✅ Auto-attack the enemy with most HP
- ✅ Execute attacks every second
- ✅ Fight until battle won or lost

### 🚀 **Sidescroll Mode (Wave 3)**
The bot will:
- ✅ Position in left third of screen for reaction time
- ✅ Dodge bullets vertically (up/down movement)
- ✅ Align with enemy positions
- ✅ Shoot constantly
- ✅ Move left when danger detected

**Strategy:**
- Stays defensive (left side of screen)
- Dodges bullets by moving up/down
- Tracks nearest enemy for vertical alignment

---

## Controls While Watching

While the bot is playing, you can:

| Key | Action |
|-----|--------|
| **[ESC]** | Stop bot and show statistics |
| **[G]** | God mode (99 lives) - makes bot immortal |
| **[W]** | Skip to next wave instantly |

---

## Debug Overlay

The bot shows real-time debug info in the top-left corner:

```
🤖 BOT | Frames: 579 | Time: 10.0s
Shots: 145 | Deaths: 0 | Waves: 1
Target X: 234 | Dodge: False
Bullets: 12P 3E | Enemies: 15
```

**What it means:**
- **Frames**: Number of game updates (60 fps)
- **Time**: Seconds elapsed
- **Shots**: Total bullets fired by bot
- **Deaths**: How many times bot died
- **Waves**: Waves completed
- **Target X**: Where bot is trying to move
- **Dodge**: Whether bot is in dodge mode
- **Bullets**: Player bullets vs Enemy bullets
- **Enemies**: Current enemy count

For sidescroll mode, you'll also see:
```
SIDESCROLL: Duration 234/600 | Enemies: 5
```

---

## Statistics Report

When the bot stops, it prints a full report:

```
======================================================================
🤖 AUTOPLAY BOT STATISTICS
======================================================================
Total Time: 60.0s (3600 frames)
Deaths: 2
Waves Completed: 3
Shots Fired: 847
Final Score: 1543
Final Wave: 4

State Journey: playing → shop → playing → sidescroll → playing → shop
======================================================================
```

**Key Metrics:**
- **Deaths**: How well the bot survived
- **Waves Completed**: Bot progression
- **State Journey**: Shows game flow (helps identify bugs)
- **Final Score**: Bot's performance

---

## Use Cases

### 1. **Debug Sidescroll Mode**
```bash
# Run until wave 3
python autoplay_bot.py --time 90
```
Watch carefully during wave 3 (sidescroll) to see:
- Are bullets rendering?
- Do enemies spawn correctly?
- Does it exit properly?

### 2. **Test Game Balance**
```bash
# See how long bot survives
python autoplay_bot.py --time 0
```
Check statistics to see if game is too hard/easy.

### 3. **Stress Test**
```bash
# God mode + long runtime
python autoplay_bot.py --time 300
```
Press [G] immediately for god mode, watch for crashes/bugs.

### 4. **Quick Smoke Test**
```bash
# 10 second test
python autoplay_bot.py --time 10
```
Verify game starts and basic mechanics work.

---

## Known Bot Limitations

The bot is smart but not perfect:

❌ **Doesn't use powerups optimally** - Just shoots, doesn't strategize
❌ **Can't dodge purple bullets** (control inversion) - Gets confused
❌ **Doesn't optimize shop purchases** - Buys cheapest, not best
❌ **Simple JRPG strategy** - Just attacks, never defends
❌ **No boss pattern recognition** - Treats bosses like regular enemies

These limitations are intentional - the bot should show how a decent player performs, not be superhuman.

---

## Advanced Usage

### Run Multiple Bots (Parallel Testing)
```bash
# Terminal 1
python autoplay_bot.py --time 60 &

# Terminal 2
python autoplay_bot.py --time 60 &
```

### Disable Debug Overlay
```bash
python autoplay_bot.py --no-debug --time 60
```
Cleaner visuals, slightly better performance.

### Custom Bot Behavior
Edit `autoplay_bot.py` and modify:
- `bot_play_invaders()` - Change combat strategy
- `bot_play_sidescroll()` - Adjust sidescroll tactics
- `bot_shop()` - Change purchase logic

---

## Debugging with the Bot

### Finding the Sidescroll Bug

1. **Run bot to wave 3:**
   ```bash
   ./watch_bot.sh
   ```

2. **Watch carefully during sidescroll:**
   - Do you see bullets? (Bug: they might not render)
   - Are enemies spawning?
   - Does time-based exit work?

3. **Check debug overlay:**
   - "Bullets: XP YE" shows bullet counts
   - If no player bullets (P=0), there's a shooting bug
   - If bullets exist but invisible, it's a rendering bug

4. **Press ESC when sidescroll starts** to examine state

### Expected Wave Progression

```
Wave 1: Regular invaders (PLAYING)
Wave 2: Boss fight (PLAYING) → Shop
Wave 3: Sidescroll (SIDESCROLL) → Should see this!
Wave 4: Boss fight (PLAYING) → Shop
Wave 5: JRPG battle (JRPG)
Wave 6: Final boss (PLAYING) → Shop → Victory
```

If bot doesn't reach wave 3, it died or there's a bug preventing progression.

---

## Tips for Watching

1. **Keep window focused** - Bot needs window active to render
2. **Don't minimize** - Game pauses when minimized
3. **Watch the debug overlay** - Numbers tell the story
4. **Use ESC to stop** - Get statistics any time
5. **Press G for god mode** - Makes bot immortal for longer testing

---

## Troubleshooting

**Bot dies immediately:**
- Press [G] for god mode
- Check if control inversion bullets (purple) are confusing it

**Bot doesn't reach sidescroll (wave 3):**
- Increase time limit: `--time 120`
- Use god mode to guarantee survival

**Game doesn't open:**
- Check DISPLAY variable: `echo $DISPLAY`
- Activate venv first: `source .venv/bin/activate`

**Bot gets stuck in shop:**
- Normal if no coins to spend
- Will auto-continue after 2 seconds

---

## What You'll Learn

By watching the bot, you'll see:
- ✅ Actual gameplay flow (not just unit tests)
- ✅ Visual bugs (rendering issues, positioning)
- ✅ Timing issues (animations, cooldowns)
- ✅ Balance problems (too hard/easy)
- ✅ State transitions (shop → playing → sidescroll)
- ✅ **Sidescroll mode in action!** 🎯

---

**Now go watch your bot play the game and spot those sidescroll bugs!** 🤖✨
