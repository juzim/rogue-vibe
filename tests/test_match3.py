"""Test Match-3 Game Logic"""

import pytest


class TestMatch3Board:
    """Test Match-3 board creation and management"""

    def test_should_create_board_with_grid(self):
        """Test creating a Match-3 board"""
        # RED: Function doesn't exist yet
        from domain.match3 import create_board

        board = create_board(8, 8)  # 8x8 grid

        assert board is not None
        assert "grid" in board
        assert len(board["grid"]) == 8
        assert len(board["grid"][0]) == 8

    def test_should_create_board_with_gem_types(self):
        """Test that board contains valid gem types"""
        from domain.match3 import create_board

        board = create_board(8, 8)

        # Check all gems are valid types (0-5 for 6 gem colors)
        for row in board["grid"]:
            for gem in row:
                assert 0 <= gem <= 5

    def test_should_swap_adjacent_gems(self):
        """Test swapping two adjacent gems"""
        from domain.match3 import create_board, swap_gems

        board = create_board(8, 8)
        original_gem1 = board["grid"][0][0]
        original_gem2 = board["grid"][0][1]

        # Swap horizontally adjacent gems
        new_board = swap_gems(board, (0, 0), (0, 1))

        assert new_board["grid"][0][0] == original_gem2
        assert new_board["grid"][0][1] == original_gem1

    def test_should_not_swap_non_adjacent_gems(self):
        """Test that non-adjacent gems cannot be swapped"""
        from domain.match3 import create_board, swap_gems, can_swap

        board = create_board(8, 8)

        # Gems at (0,0) and (2,2) are not adjacent
        assert can_swap((0, 0), (2, 2)) is False

    def test_should_detect_horizontal_match(self):
        """Test detecting 3+ horizontal matches"""
        from domain.match3 import create_board, find_matches

        # Create board with known pattern
        board = create_board(8, 8)
        # Set up horizontal match: [1, 1, 1] at top row
        board["grid"][0][0] = 1
        board["grid"][0][1] = 1
        board["grid"][0][2] = 1

        matches = find_matches(board)

        assert len(matches) > 0
        # Should find the match at row 0
        assert (0, 0) in matches or (0, 1) in matches or (0, 2) in matches

    def test_should_detect_vertical_match(self):
        """Test detecting 3+ vertical matches"""
        from domain.match3 import create_board, find_matches

        board = create_board(8, 8)
        # Set up vertical match: column 0, rows 0-2
        board["grid"][0][0] = 2
        board["grid"][1][0] = 2
        board["grid"][2][0] = 2

        matches = find_matches(board)

        assert len(matches) > 0

    def test_should_remove_matched_gems(self):
        """Test removing matched gems from board"""
        from domain.match3 import create_board, remove_gems

        board = create_board(8, 8)
        matched_positions = [(0, 0), (0, 1), (0, 2)]

        new_board = remove_gems(board, matched_positions)

        # Removed gems should be None or -1 (empty)
        assert new_board["grid"][0][0] == -1
        assert new_board["grid"][0][1] == -1
        assert new_board["grid"][0][2] == -1

    def test_should_apply_gravity_to_empty_spaces(self):
        """Test that gems fall down to fill empty spaces"""
        from domain.match3 import create_board, apply_gravity

        board = create_board(8, 8)
        # Create empty space at bottom
        board["grid"][7][0] = -1

        new_board = apply_gravity(board)

        # Bottom row should no longer be empty (gems fell down)
        # Top row might have new gems or be empty waiting for refill
        assert new_board["grid"][7][0] != -1 or new_board["grid"][0][0] == -1

    def test_should_refill_empty_spaces(self):
        """Test refilling board with new gems"""
        from domain.match3 import create_board, refill_board

        board = create_board(8, 8)
        # Create empty spaces
        board["grid"][0][0] = -1
        board["grid"][0][1] = -1

        new_board = refill_board(board)

        # All spaces should be filled with valid gems
        for row in new_board["grid"]:
            for gem in row:
                assert 0 <= gem <= 5

    def test_should_track_score(self):
        """Test tracking match score"""
        from domain.match3 import create_board

        board = create_board(8, 8)

        assert "score" in board
        assert board["score"] == 0

    def test_should_increase_score_on_match(self):
        """Test score increases when matches are made"""
        from domain.match3 import create_board, calculate_match_score

        board = create_board(8, 8)
        matched_positions = [(0, 0), (0, 1), (0, 2)]  # 3 gems

        score = calculate_match_score(matched_positions)

        # 3 gems should give base score (e.g., 30 points)
        assert score == 30


class TestMatch3Boss:
    """Test Match-3 boss mechanics"""

    def test_should_create_match3_boss(self):
        """Test creating a boss for Match-3 mode"""
        from domain.match3 import create_match3_boss

        boss = create_match3_boss(wave=10)

        assert boss is not None
        assert "health" in boss
        assert boss["health"] > 0
        assert "max_health" in boss

    def test_should_damage_boss_on_matches(self):
        """Test damaging boss based on match size"""
        from domain.match3 import create_match3_boss, damage_boss_with_match

        boss = create_match3_boss(wave=10)
        initial_health = boss["health"]

        # 3-gem match should deal damage
        new_boss = damage_boss_with_match(boss, match_size=3)

        assert new_boss["health"] < initial_health

    def test_should_check_boss_alive(self):
        """Test checking if boss is still alive"""
        from domain.match3 import create_match3_boss, is_match3_boss_alive

        boss = create_match3_boss(wave=10)
        assert is_match3_boss_alive(boss) is True

        boss["health"] = 0
        assert is_match3_boss_alive(boss) is False
