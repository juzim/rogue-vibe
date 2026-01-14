"""Match-3 Puzzle Game - Domain Logic

This module contains all Match-3 game mechanics including:
- Board creation and management
- Gem matching and swapping
- Gravity and refill mechanics
- Boss battles
- Scoring system
"""

import random
from typing import Any, Dict, List, Tuple, Set


# Type aliases
Board = Dict[str, Any]
Boss = Dict[str, Any]
Position = Tuple[int, int]


# ============================================================================
# BOARD CREATION AND MANAGEMENT
# ============================================================================


def create_board(rows: int, cols: int) -> Board:
    """Create a Match-3 board with random gems (no initial matches)

    Args:
        rows: Number of rows (typically 8)
        cols: Number of columns (typically 8)

    Returns:
        Board with grid, score, and metadata (guaranteed no initial matches)
    """
    # Create grid with random gems, ensuring no initial matches
    max_attempts = 100
    for attempt in range(max_attempts):
        # Create grid with random gems (0-5 for 6 colors)
        grid = []
        for row in range(rows):
            grid_row = []
            for col in range(cols):
                # Try to place a gem that doesn't create a match
                valid_gems = list(range(6))

                # Check horizontal (left 2)
                if col >= 2 and grid_row[col - 1] == grid_row[col - 2]:
                    # Would create horizontal match - exclude this gem
                    if grid_row[col - 1] in valid_gems:
                        valid_gems.remove(grid_row[col - 1])

                # Check vertical (top 2)
                if row >= 2 and grid[row - 1][col] == grid[row - 2][col]:
                    # Would create vertical match - exclude this gem
                    if grid[row - 1][col] in valid_gems:
                        valid_gems.remove(grid[row - 1][col])

                # Place a random gem from valid options
                if valid_gems:
                    gem = random.choice(valid_gems)
                else:
                    gem = random.randint(0, 5)  # Fallback
                grid_row.append(gem)
            grid.append(grid_row)

        # Verify no matches exist
        board = {
            "grid": grid,
            "rows": rows,
            "cols": cols,
            "score": 0,
            "moves": 0,
            "target_score": 1000,
        }

        matches = find_matches(board)
        if not matches:
            return board  # Success - no initial matches

    # Fallback - return board even if it has matches (very rare)
    return board


def swap_gems(board: Board, pos1: Position, pos2: Position) -> Board:
    """Swap two gems on the board

    Args:
        board: Current board state
        pos1: First gem position (row, col)
        pos2: Second gem position (row, col)

    Returns:
        New board with gems swapped
    """
    new_grid = [row[:] for row in board["grid"]]  # Deep copy

    row1, col1 = pos1
    row2, col2 = pos2

    # Swap the gems
    new_grid[row1][col1], new_grid[row2][col2] = (
        new_grid[row2][col2],
        new_grid[row1][col1],
    )

    return {
        **board,
        "grid": new_grid,
        "moves": board["moves"] + 1,
    }


def can_swap(pos1: Position, pos2: Position) -> bool:
    """Check if two positions are adjacent (can be swapped)

    Args:
        pos1: First position
        pos2: Second position

    Returns:
        True if positions are adjacent horizontally or vertically
    """
    row1, col1 = pos1
    row2, col2 = pos2

    # Check horizontal adjacency
    if row1 == row2 and abs(col1 - col2) == 1:
        return True

    # Check vertical adjacency
    if col1 == col2 and abs(row1 - row2) == 1:
        return True

    return False


# ============================================================================
# MATCH DETECTION
# ============================================================================


def find_matches(board: Board) -> Set[Position]:
    """Find all gems that are part of 3+ matches

    Args:
        board: Current board state

    Returns:
        Set of positions that are part of matches
    """
    grid = board["grid"]
    rows = board["rows"]
    cols = board["cols"]
    matches = set()

    # Check horizontal matches
    for row in range(rows):
        for col in range(cols - 2):
            gem = grid[row][col]
            if gem == -1:  # Skip empty spaces
                continue

            # Check if next 2 gems match
            if gem == grid[row][col + 1] == grid[row][col + 2]:
                matches.add((row, col))
                matches.add((row, col + 1))
                matches.add((row, col + 2))

                # Check for longer matches
                check_col = col + 3
                while check_col < cols and grid[row][check_col] == gem:
                    matches.add((row, check_col))
                    check_col += 1

    # Check vertical matches
    for col in range(cols):
        for row in range(rows - 2):
            gem = grid[row][col]
            if gem == -1:  # Skip empty spaces
                continue

            # Check if next 2 gems match
            if gem == grid[row + 1][col] == grid[row + 2][col]:
                matches.add((row, col))
                matches.add((row + 1, col))
                matches.add((row + 2, col))

                # Check for longer matches
                check_row = row + 3
                while check_row < rows and grid[check_row][col] == gem:
                    matches.add((check_row, col))
                    check_row += 1

    return matches


def remove_gems(board: Board, positions: List[Position]) -> Board:
    """Remove gems at specified positions (set to -1 for empty)

    Args:
        board: Current board state
        positions: List of positions to clear

    Returns:
        New board with gems removed
    """
    new_grid = [row[:] for row in board["grid"]]

    for row, col in positions:
        new_grid[row][col] = -1  # -1 represents empty space

    return {
        **board,
        "grid": new_grid,
    }


# ============================================================================
# GRAVITY AND REFILL
# ============================================================================


def apply_gravity(board: Board) -> Board:
    """Apply gravity - gems fall down to fill empty spaces

    Gems only fall DOWN. Gems below empty spaces don't move.
    Only gems ABOVE empty spaces fall down to fill the gaps.

    Args:
        board: Current board state

    Returns:
        New board with gravity applied
    """
    new_grid = [row[:] for row in board["grid"]]
    rows = board["rows"]
    cols = board["cols"]

    # Process each column from bottom to top
    for col in range(cols):
        # Start from bottom and move up, shifting gems down
        write_row = rows - 1  # Start writing at bottom

        # First pass: collect all non-empty gems from bottom to top
        # This preserves gems that are already at bottom
        for read_row in range(rows - 1, -1, -1):
            if new_grid[read_row][col] != -1:
                # Found a gem - if we're not at the same position, move it down
                if read_row != write_row:
                    new_grid[write_row][col] = new_grid[read_row][col]
                    new_grid[read_row][col] = -1  # Clear old position
                write_row -= 1  # Move write position up

        # Remaining positions at top are empty (will be filled by refill)

    return {
        **board,
        "grid": new_grid,
    }


def refill_board(board: Board) -> Board:
    """Refill empty spaces with new random gems

    Args:
        board: Current board state

    Returns:
        New board with all spaces filled
    """
    new_grid = [row[:] for row in board["grid"]]
    rows = board["rows"]
    cols = board["cols"]

    for row in range(rows):
        for col in range(cols):
            if new_grid[row][col] == -1:
                new_grid[row][col] = random.randint(0, 5)

    return {
        **board,
        "grid": new_grid,
    }


# ============================================================================
# SCORING
# ============================================================================


def calculate_match_score(matched_positions: List[Position]) -> int:
    """Calculate score for a match

    Args:
        matched_positions: List of positions that matched

    Returns:
        Score value (10 points per gem)
    """
    return len(matched_positions) * 10


def add_score(board: Board, points: int) -> Board:
    """Add points to board score

    Args:
        board: Current board state
        points: Points to add

    Returns:
        New board with updated score
    """
    return {
        **board,
        "score": board["score"] + points,
    }


# ============================================================================
# BOSS MECHANICS
# ============================================================================


def create_match3_boss(wave: int = 10) -> Boss:
    """Create a Match-3 boss

    Args:
        wave: Current wave number (affects difficulty)

    Returns:
        Boss with health and mechanics
    """
    base_health = 200 + (wave - 10) * 50

    return {
        "health": base_health,
        "max_health": base_health,
        "wave": wave,
        "name": "The Gem Tyrant",
        "special_moves": ["Gem Shuffle", "Board Lock", "Cascade Block"],
    }


def damage_boss_with_match(boss: Boss, match_size: int) -> Boss:
    """Damage boss based on match size

    Args:
        boss: Current boss state
        match_size: Number of gems in match

    Returns:
        Boss with updated health
    """
    # Base damage: 10 per gem
    damage = match_size * 10

    # Bonus damage for big matches (4+ gems)
    if match_size >= 4:
        damage = int(damage * 1.5)
    if match_size >= 5:
        damage = int(damage * 2.0)

    new_health = max(0, boss["health"] - damage)

    return {
        **boss,
        "health": new_health,
    }


def is_match3_boss_alive(boss: Boss) -> bool:
    """Check if boss is still alive

    Args:
        boss: Current boss state

    Returns:
        True if boss has health remaining
    """
    return boss["health"] > 0


# ============================================================================
# GAME LOGIC HELPERS
# ============================================================================


def is_board_complete(board: Board) -> bool:
    """Check if player has reached target score

    Args:
        board: Current board state

    Returns:
        True if target score reached
    """
    return board["score"] >= board["target_score"]


def process_cascade(board: Board) -> Tuple[Board, int]:
    """Process one cascade: find matches, remove, apply gravity, refill

    Args:
        board: Current board state

    Returns:
        Tuple of (new board, points earned)
    """
    # Find matches
    matches = find_matches(board)

    if not matches:
        return board, 0

    # Calculate score
    points = calculate_match_score(list(matches))

    # Remove matched gems
    board = remove_gems(board, list(matches))

    # Apply gravity
    board = apply_gravity(board)

    # Refill empty spaces
    board = refill_board(board)

    # Add score
    board = add_score(board, points)

    return board, points


def process_all_cascades(board: Board) -> Tuple[Board, int]:
    """Process cascades until no more matches

    Args:
        board: Current board state

    Returns:
        Tuple of (final board, total points)
    """
    total_points = 0
    max_cascades = 10  # Prevent infinite loops

    for _ in range(max_cascades):
        new_board, points = process_cascade(board)

        if points == 0:  # No more matches
            break

        total_points += points
        board = new_board

    return board, total_points
