"""
Match-3 Mode - Puzzle matching game

This mode handles:
- 8x8 grid of colored gems
- Swapping adjacent gems to create matches
- Cascade system for chain reactions
- Boss battles where matches deal damage
"""

from modes.base import GameMode


class Match3Mode(GameMode):
    """Match-3 puzzle mode implementation"""

    def __init__(self):
        super().__init__("match3")

    def enter(self, game_instance, content):
        """Initialize Match-3 mode"""
        print(f"✨ Entering Match-3 mode (wave {game_instance.waves})")

        # Set game state to match3
        game_instance.game_state = "match3"

        # Initialize board from domain.match3
        from domain.match3 import create_board, create_match3_boss

        game_instance.match3_board = create_board(8, 8)
        game_instance.match3_selected = None
        game_instance.match3_score = 0
        game_instance.match3_target = 500  # Target score to win

        # Create boss if boss wave
        if content.get("type") == "boss":
            game_instance.match3_boss = create_match3_boss(game_instance.waves)
            print(
                f"🎯 Match-3 Boss: {game_instance.match3_boss['name']} (HP: {game_instance.match3_boss['hp']})"
            )
        else:
            game_instance.match3_boss = None

    def update(self, game_instance, delta_time):
        """Update Match-3 game logic"""
        # Check win condition
        if game_instance.match3_boss:
            # Boss fight - check if boss defeated
            from domain.match3 import is_boss_alive

            if not is_boss_alive(game_instance.match3_boss):
                # Boss defeated! Return to playing and advance wave
                from space_invaders import increment_wave

                game_instance.game_state = "playing"
                game_instance.waves = increment_wave(game_instance.waves)
                game_instance.match3_board = None
                game_instance.match3_boss = None
                print("👑 Match-3 Boss Defeated!")
        else:
            # Regular match-3 - check if target score reached
            if game_instance.match3_score >= game_instance.match3_target:
                # Target reached! Return to playing and advance wave
                from space_invaders import increment_wave

                game_instance.game_state = "playing"
                game_instance.waves = increment_wave(game_instance.waves)
                game_instance.match3_board = None
                print(f"✨ Match-3 Complete! Score: {game_instance.match3_score}")

    def draw(self, game_instance):
        """Render Match-3 visuals"""
        try:
            import arcade

            # Draw title
            arcade.draw_text(
                "MATCH-3 PUZZLE",
                400,
                570,
                arcade.color.GOLD,
                24,
                anchor_x="center",
                bold=True,
            )

            # Draw board (8x8 grid)
            board = game_instance.match3_board
            if board:
                gem_size = 50
                start_x = 150
                start_y = 100

                # Gem colors
                gem_colors = {
                    0: arcade.color.RED,
                    1: arcade.color.BLUE,
                    2: arcade.color.GREEN,
                    3: arcade.color.YELLOW,
                    4: arcade.color.PURPLE,
                    5: arcade.color.ORANGE,
                }

                # Draw grid
                for row in range(8):
                    for col in range(8):
                        gem_type = board["grid"][row][col]
                        if gem_type is not None:
                            x = start_x + col * gem_size
                            y = start_y + row * gem_size

                            # Draw gem
                            color = gem_colors.get(gem_type, arcade.color.WHITE)
                            # draw_lrbt_rectangle_filled(left, right, bottom, top, color)
                            arcade.draw_lrbt_rectangle_filled(
                                x + 2,
                                x + gem_size - 2,
                                y + 2,
                                y + gem_size - 2,
                                color,
                            )

                            # Draw gem outline
                            arcade.draw_lrbt_rectangle_outline(
                                x,
                                x + gem_size,
                                y,
                                y + gem_size,
                                arcade.color.WHITE,
                                2,
                            )

                # Draw selection highlight
                if game_instance.match3_selected:
                    row, col = game_instance.match3_selected
                    x = start_x + col * gem_size
                    y = start_y + row * gem_size
                    arcade.draw_lrbt_rectangle_outline(
                        x - 2,
                        x + gem_size + 2,
                        y - 2,
                        y + gem_size + 2,
                        arcade.color.YELLOW,
                        4,
                    )

            # Draw HUD
            arcade.draw_text(
                f"Score: {game_instance.match3_score}", 20, 540, arcade.color.WHITE, 16
            )

            if game_instance.match3_boss:
                # Boss fight - show boss HP
                boss = game_instance.match3_boss
                arcade.draw_text(
                    f"Boss: {boss['name']}", 20, 500, arcade.color.RED, 14, bold=True
                )
                arcade.draw_text(
                    f"HP: {boss['hp']}/{boss['max_hp']}",
                    20,
                    480,
                    arcade.color.WHITE,
                    12,
                )

                # HP bar
                bar_width = 200
                bar_x = 20
                bar_y = 455
                hp_percent = boss["hp"] / boss["max_hp"]
                arcade.draw_lrbt_rectangle_filled(
                    bar_x,
                    bar_x + bar_width * hp_percent,
                    bar_y,
                    bar_y + 10,
                    arcade.color.RED,
                )
                arcade.draw_lrbt_rectangle_outline(
                    bar_x, bar_x + bar_width, bar_y, bar_y + 10, arcade.color.WHITE, 2
                )
            else:
                # Regular level - show target
                arcade.draw_text(
                    f"Target: {game_instance.match3_target}",
                    20,
                    500,
                    arcade.color.CYAN,
                    14,
                )

            # Draw lives
            arcade.draw_text(
                f"Lives: {game_instance.player.get('lives', 0)}",
                20,
                460,
                arcade.color.WHITE,
                14,
            )

            # Draw instructions
            arcade.draw_text(
                "Arrow Keys: Select  |  SPACE: Swap",
                400,
                50,
                arcade.color.LIGHT_GRAY,
                12,
                anchor_x="center",
            )

        except Exception as e:
            print(f"Error drawing Match-3: {e}")
            import traceback

            traceback.print_exc()

    def on_key_press(self, game_instance, key, modifiers):
        """Handle Match-3 input"""
        import arcade
        from domain.match3 import (
            swap_gems,
            find_matches,
            process_all_cascades,
            damage_boss_with_match,
        )

        # Initialize selection if needed
        if game_instance.match3_selected is None:
            game_instance.match3_selected = [0, 0]

        row, col = game_instance.match3_selected

        # ESC - Cancel selection or quit game
        if key == arcade.key.ESCAPE:
            if hasattr(game_instance, "match3_first_selected"):
                # Cancel first selection
                delattr(game_instance, "match3_first_selected")
                print("Selection cancelled")
            else:
                # No selection - quit game
                print("👋 Quitting game...")
                game_instance.close()
            return

        # Arrow key navigation
        if key == arcade.key.UP:
            row = min(7, row + 1)
        elif key == arcade.key.DOWN:
            row = max(0, row - 1)
        elif key == arcade.key.LEFT:
            col = max(0, col - 1)
        elif key == arcade.key.RIGHT:
            col = min(7, col + 1)
        elif key == arcade.key.SPACE or key == arcade.key.ENTER:
            # Try to swap with adjacent gem
            # Store first selection
            if not hasattr(game_instance, "match3_first_selected"):
                game_instance.match3_first_selected = (row, col)
                print(f"Selected gem at ({row}, {col})")
            else:
                # Try to swap
                pos1 = game_instance.match3_first_selected  # (row, col)
                pos2 = (row, col)

                print(f"Swapping {pos1} with {pos2}")

                # Perform swap - swap_gems returns a new board, not a dict with "swapped"
                old_board = game_instance.match3_board
                new_board = swap_gems(game_instance.match3_board, pos1, pos2)

                # Check if gems are adjacent (valid swap)
                r1, c1 = pos1
                r2, c2 = pos2
                is_adjacent = (abs(r1 - r2) + abs(c1 - c2)) == 1

                if is_adjacent:
                    game_instance.match3_board = new_board

                    # Process all cascades - returns (new_board, total_score)
                    new_board, total_score = process_all_cascades(
                        game_instance.match3_board
                    )
                    game_instance.match3_board = new_board

                    # Update score
                    points = total_score
                    game_instance.match3_score += points

                    if points > 0:
                        print(
                            f"💎 Matched! +{points} points (Total: {game_instance.match3_score})"
                        )

                        # Damage boss if in boss fight
                        if game_instance.match3_boss:
                            damage = max(1, points // 10)
                            boss_result = damage_boss_with_match(
                                game_instance.match3_boss, damage
                            )
                            game_instance.match3_boss = boss_result["boss"]
                            print(
                                f"⚔️ Boss took {damage} damage! HP: {boss_result['boss']['hp']}"
                            )
                    else:
                        print("⚠️ No matches found")
                else:
                    print("❌ Not adjacent! Select adjacent gems")

                # Clear first selection
                delattr(game_instance, "match3_first_selected")

        game_instance.match3_selected = [row, col]

    def on_key_release(self, game_instance, key, modifiers):
        """Handle Match-3 input release"""
        pass
