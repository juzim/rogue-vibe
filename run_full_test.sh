#!/bin/bash
# Full Feature Bot Test Runner

cd /home/julian/dev/ai_game_test
source .venv/bin/activate

echo "=" * 70
echo "🤖 FULL FEATURE BOT TEST"
echo "="
* 70
echo ""
echo "This will run the bot to test ALL game features:"
echo "  ✅ Complete all 6 waves (win the game)"
echo "  ✅ Visit shop multiple times"
echo "  ✅ Buy upgrades progressively"
echo "  ✅ Romance all 5 shopkeepers"
echo "  ✅ Experience sidescroll mode (Wave 3) ⭐"
echo "  ✅ Experience JRPG mode (Wave 5)"
echo "  ✅ Reach victory screen"
echo ""
echo "Bot will run for up to 10 minutes (600 seconds)"
echo "God mode is ENABLED (999 lives for guaranteed completion)"
echo ""
echo "What to watch for:"
echo "  🐛 Wave 3 Sidescroll (3-4 minutes in) - Check for bullet bugs!"
echo "  💕 Romance unlocks when shopkeepers reach 5 hearts"
echo "  🎉 Victory screen at the end"
echo ""
echo "Controls:"
echo "  [ESC] - Stop bot early and see stats"
echo "  [W] - Skip current wave"
echo ""
read -p "Press ENTER to start the bot..."

python autoplay_bot_full.py --time 600

echo ""
echo "Bot test complete!"
echo ""
echo "Check the output above for:"
echo "  - Sidescroll bugs detected"
echo "  - Romances unlocked"
echo "  - Final statistics"
echo ""
