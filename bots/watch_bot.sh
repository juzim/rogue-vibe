#!/bin/bash
# Watch the autoplay bot play the game visually

cd /home/julian/dev/ai_game_test
source .venv/bin/activate

echo "🤖 Starting Autoplay Bot..."
echo "The game window will open and the bot will play automatically."
echo ""
echo "Controls while watching:"
echo "  [ESC] - Stop bot"
echo "  [G] - God mode (99 lives)"
echo "  [W] - Skip to next wave"
echo ""
echo "Bot will run for 120 seconds (2 minutes) or until you press ESC"
echo ""

# Run with 120 second limit (should be enough to see sidescroll at wave 3)
python autoplay_bot.py --time 120

echo ""
echo "Bot stopped!"
