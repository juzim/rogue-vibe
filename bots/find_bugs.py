"""Code analysis to find potential bugs"""

import re
from pathlib import Path


def check_duplicate_code():
    """Check for duplicate code blocks"""
    print("=" * 60)
    print("CHECKING FOR DUPLICATE CODE BLOCKS")
    print("=" * 60)

    # Get path relative to parent directory
    game_path = Path(__file__).parent.parent / "game.py"
    with open(game_path, "r") as f:
        lines = f.readlines()

    # Look for duplicate sidescroll check
    sidescroll_checks = []
    for i, line in enumerate(lines, 1):
        if "if self.game_state == SIDESCROLL:" in line:
            sidescroll_checks.append(i)

    if len(sidescroll_checks) > 1:
        print(f"\n🐛 BUG FOUND: Duplicate sidescroll state check")
        print(f"   Lines: {sidescroll_checks}")
        print(
            f"   The second check at line {sidescroll_checks[1]} is unreachable (dead code)"
        )
        return True
    else:
        print("✓ No duplicate sidescroll checks found")
        return False


def check_todo_comments():
    """Find TODO comments that might indicate incomplete features"""
    print("\n" + "=" * 60)
    print("CHECKING FOR INCOMPLETE FEATURES (TODO)")
    print("=" * 60)

    with open("game.py", "r") as f:
        lines = f.readlines()

    todos = []
    for i, line in enumerate(lines, 1):
        if "TODO" in line or "FIXME" in line:
            todos.append((i, line.strip()))

    if todos:
        print(f"\n⚠ Found {len(todos)} TODO/FIXME comments:")
        for line_num, line in todos:
            print(f"   Line {line_num}: {line}")
        return True
    else:
        print("✓ No TODO comments found")
        return False


def check_list_modification_during_iteration():
    """Check for list modification during iteration"""
    print("\n" + "=" * 60)
    print("CHECKING FOR LIST MODIFICATION DURING ITERATION")
    print("=" * 60)

    with open("game.py", "r") as f:
        content = f.read()
        lines = content.split("\n")

    issues = []

    # Look for patterns like: for item in list: ... list.remove(item)
    for i, line in enumerate(lines, 1):
        if "for" in line and "in self." in line:
            # Extract the list being iterated
            match = re.search(r"for \w+ in (self\.\w+)", line)
            if match:
                list_name = match.group(1)

                # Check next 20 lines for modification of same list
                for j in range(i, min(i + 20, len(lines))):
                    check_line = lines[j]
                    if (
                        f"{list_name}.remove(" in check_line
                        or f"{list_name}.append(" in check_line
                    ):
                        issues.append(
                            (i, j + 1, list_name, line.strip(), check_line.strip())
                        )

    if issues:
        print(f"\n🐛 POTENTIAL BUG: List modification during iteration")
        for start, modify, list_name, iter_line, mod_line in issues:
            print(f"   Iteration starts at line {start}: {iter_line}")
            print(f"   Modification at line {modify}: {mod_line}")
            print(f"   Risk: Modifying {list_name} while iterating can skip elements")
            print()
        return True
    else:
        print("✓ No obvious list modification issues found")
        return False


def check_division_by_zero():
    """Check for potential division by zero"""
    print("\n" + "=" * 60)
    print("CHECKING FOR POTENTIAL DIVISION BY ZERO")
    print("=" * 60)

    with open("game.py", "r") as f:
        lines = f.readlines()

    issues = []
    for i, line in enumerate(lines, 1):
        # Look for division operations
        if "/" in line and "//" not in line and "http://" not in line:
            # Check if there's a zero check before it
            if "if" not in line and "distance > 0" not in line:
                issues.append((i, line.strip()))

    if issues:
        print(
            f"\n⚠ Found {len(issues)} division operations without obvious zero checks:"
        )
        for line_num, line in issues[:5]:  # Show first 5
            print(f"   Line {line_num}: {line}")
        return True
    else:
        print("✓ All divisions appear to have zero checks")
        return False


def check_magic_numbers():
    """Find magic numbers that should be constants"""
    print("\n" + "=" * 60)
    print("CHECKING FOR MAGIC NUMBERS")
    print("=" * 60)

    with open("game.py", "r") as f:
        lines = f.readlines()

    # Find numbers used multiple times that aren't defined as constants
    numbers = {}
    for i, line in enumerate(lines, 1):
        # Skip comments and constant definitions
        if line.strip().startswith("#") or "=" in line and "self." not in line:
            continue

        # Find numbers
        found = re.findall(r"\b(\d+)\b", line)
        for num in found:
            if int(num) > 10 and int(num) not in [60, 100]:  # Common values
                if num not in numbers:
                    numbers[num] = []
                numbers[num].append(i)

    repeated = {k: v for k, v in numbers.items() if len(v) > 3}

    if repeated:
        print(f"\n⚠ Found magic numbers used multiple times:")
        for num, lines_used in list(repeated.items())[:5]:
            print(
                f"   Number {num} used {len(lines_used)} times (lines: {lines_used[:5]}...)"
            )
    else:
        print("✓ No obvious magic numbers found")

    return bool(repeated)


def check_state_machine():
    """Check game state machine for missing states"""
    print("\n" + "=" * 60)
    print("CHECKING GAME STATE MACHINE")
    print("=" * 60)

    with open("game.py", "r") as f:
        content = f.read()

    # Find all state definitions
    state_defs = re.findall(r'^(\w+) = "(\w+)"', content, re.MULTILINE)
    states = [state[1] for state in state_defs]

    print(f"   Found {len(states)} game states: {states}")

    # Check if all states are handled in on_draw
    on_draw = content.split("def on_draw(self):")[1].split("def ")[0]

    missing_in_draw = []
    for state in states:
        if state.upper() not in on_draw:
            missing_in_draw.append(state)

    if missing_in_draw:
        print(f"\n⚠ States potentially not handled in on_draw: {missing_in_draw}")
        return True
    else:
        print("✓ All states appear to be handled")
        return False


def check_player_data_save():
    """Check if player data is being saved at critical points"""
    print("\n" + "=" * 60)
    print("CHECKING PLAYER DATA PERSISTENCE")
    print("=" * 60)

    with open("game.py", "r") as f:
        lines = f.readlines()

    save_calls = []
    for i, line in enumerate(lines, 1):
        if "save_player_data" in line:
            save_calls.append((i, line.strip()))

    print(f"   Found {len(save_calls)} save_player_data calls:")
    for line_num, line in save_calls:
        print(f"   Line {line_num}: {line}")

    # Check if saved after important events
    content = "\n".join(lines)

    issues = []
    if "award_wave_completion_coins" in content:
        # Find lines with award_wave but no save nearby
        for i, line in enumerate(lines, 1):
            if "award_wave_completion_coins" in line:
                # Check next 5 lines for save
                has_save = any(
                    "save_player_data" in lines[j]
                    for j in range(i, min(i + 5, len(lines)))
                )
                if not has_save:
                    issues.append(f"Line {i}: Coins awarded but not immediately saved")

    if issues:
        print(f"\n⚠ Potential save issues:")
        for issue in issues:
            print(f"   {issue}")
        return True
    else:
        print("✓ Player data appears to be saved appropriately")
        return False


def main():
    """Run all bug checks"""
    print("\n" + "=" * 70)
    print(" " * 20 + "CODE ANALYSIS BUG DETECTION")
    print("=" * 70 + "\n")

    bugs_found = []

    checks = [
        ("Duplicate Code", check_duplicate_code),
        ("Incomplete Features", check_todo_comments),
        ("List Modification", check_list_modification_during_iteration),
        ("Division by Zero", check_division_by_zero),
        ("Magic Numbers", check_magic_numbers),
        ("State Machine", check_state_machine),
        ("Data Persistence", check_player_data_save),
    ]

    for name, check_func in checks:
        try:
            if check_func():
                bugs_found.append(name)
        except Exception as e:
            print(f"\n✗ Error running {name} check: {str(e)}")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)

    if bugs_found:
        print(f"\n🐛 Found issues in {len(bugs_found)} categories:")
        for bug in bugs_found:
            print(f"   - {bug}")
    else:
        print("\n✓ No major bugs detected!")

    print("\nNote: These are potential issues. Some may be false positives.")
    print("Manual code review and playtesting are still recommended.")


if __name__ == "__main__":
    main()
