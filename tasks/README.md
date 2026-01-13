# 📋 Task Files for AI Agents

## Overview

This directory contains task files designed for AI agents to pick up and implement features following TDD (Test-Driven Development) methodology.

## Task Structure

Each task file follows this format:

```markdown
# Task X.Y: Feature Name

## Status: 🔴/🟡/🟢
## Priority: P0/P1/P2
## Context: What problem this solves
## Goal: What success looks like
## Prerequisites: What to read first

## TDD Steps:
### Phase 1: RED (Write Failing Tests)
### Phase 2: GREEN (Make Tests Pass)
### Phase 3: REFACTOR (Improve Code)
### Phase 4: Integration (Connect to Game)
### Phase 5: Verification (Manual/Bot Testing)

## Acceptance Criteria: Checklist
## Estimated Time: Hours
## Dependencies: What must be done first
## Next Task: What to do after
```

## Current Tasks

### Sprint 1: Critical Loop System Fixes

| Task | File | Priority | Time | Status |
|------|------|----------|------|--------|
| 1.1 | `task_1_1_difficulty_scaling.md` | 🔴 P0 | 2-3h | Not Started |
| 1.2 | `task_1_2_tip_jar.md` | 🔴 P0 | 30m | Not Started |
| 1.3 | `task_1_3_victory_ux.md` | 🟡 P1 | 1h | Not Started |

**Total Sprint 1:** ~4 hours

### Sprint 2: Genre Depth (Coming Soon)

| Task | Description | Priority | Time | Status |
|------|-------------|----------|------|--------|
| 2.1 | Genre-Specific Upgrades | 🟡 P1 | 4-6h | Planned |
| 2.2 | JRPG Skills System | 🟡 P1 | 4-6h | Planned |
| 2.3 | Meta-Progression | 🟡 P1 | 2-4h | Planned |

**Total Sprint 2:** ~12 hours

### Sprint 3: Polish (Coming Soon)

| Task | Description | Priority | Time | Status |
|------|-------------|----------|------|--------|
| 3.1 | Visual Juice (particles, shake) | 🟢 P2 | 2-3h | Planned |
| 3.2 | Tutorial/Onboarding | 🟢 P2 | 2-3h | Planned |
| 3.3 | Balance Pass | 🟢 P2 | 2h | Planned |

**Total Sprint 3:** ~6 hours

### Sprint 4: New Genres (Future)

| Task | Description | Priority | Time | Status |
|------|-------------|----------|------|--------|
| 4.1 | Tower Defense Genre | 🟢 P2 | 8h | Planned |
| 4.2 | Bullet Hell Genre | 🟢 P2 | 8h | Planned |
| 4.3 | Rhythm Game Genre | 🟢 P2 | 8h | Planned |

**Total Sprint 4:** ~24 hours

---

## How to Pick Up a Task

### For AI Agents:

1. **Read Prerequisites**
   - `TDD_ACTION_PLAN.md` - Overall plan
   - `GAME_VISION.md` - Design philosophy
   - Specific task file

2. **Follow TDD Cycle**
   - **RED**: Write tests that fail
   - **GREEN**: Write minimal code to pass
   - **REFACTOR**: Improve code quality
   - **INTEGRATE**: Connect to game
   - **VERIFY**: Test manually/with bot

3. **Commit After Each Phase**
   ```bash
   git commit -m "RED: Add difficulty scaling tests"
   git commit -m "GREEN: Implement difficulty scaling"
   git commit -m "REFACTOR: Extract scaling constants"
   ```

4. **Check Acceptance Criteria**
   - All boxes must be checked
   - All tests must pass
   - Integration must work

5. **Move to Next Task**
   - Update task status to 🟢 Complete
   - Pick up next task in sequence

---

## Task Status Legend

| Status | Meaning |
|--------|---------|
| 🔴 Not Started | No work done yet |
| 🟡 In Progress | Currently being worked on |
| 🟢 Complete | All acceptance criteria met |
| ⏸️ Blocked | Waiting on dependency |
| ❌ Cancelled | No longer needed |

---

## Priority Legend

| Priority | Meaning |
|----------|---------|
| 🔴 P0 | Critical - Blocks core functionality |
| 🟡 P1 | High - Important for good UX |
| 🟢 P2 | Medium - Nice to have |
| ⚪ P3 | Low - Future enhancement |

---

## Dependencies

```
graph TD
    1.1[Difficulty Scaling] --> 1.3[Victory UX]
    1.2[Tip Jar] --> Independent
    1.3[Victory UX] --> 2.1[Genre Upgrades]
    2.1 --> 2.2[JRPG Skills]
    2.2 --> 2.3[Meta Progression]
    2.3 --> 3.1[Visual Juice]
    3.1 --> 3.2[Tutorial]
    3.2 --> 3.3[Balance]
    3.3 --> 4.1[Tower Defense]
```

**Independent tasks** (can be done in any order):
- Task 1.2 (Tip Jar Fix)
- Task 3.1 (Visual Juice)
- Task 3.2 (Tutorial)

**Dependent tasks** (require previous tasks):
- Task 1.3 requires Task 1.1 (needs loop counter)
- Task 2.1 requires Task 1.3 (needs section tracking)

---

## TDD Checklist (For Every Task)

Before starting:
- [ ] Read task file completely
- [ ] Understand context and goal
- [ ] Check prerequisites are met
- [ ] Set up test file

During RED phase:
- [ ] Write test cases
- [ ] Run tests (confirm FAIL)
- [ ] Commit: "RED: Add X tests"

During GREEN phase:
- [ ] Write minimal code
- [ ] Run tests (confirm PASS)
- [ ] Commit: "GREEN: Implement X"

During REFACTOR phase:
- [ ] Improve code quality
- [ ] Run tests (confirm still PASS)
- [ ] Commit: "REFACTOR: Clean up X"

During INTEGRATION phase:
- [ ] Connect to game systems
- [ ] Run integration tests
- [ ] Commit: "INTEGRATE: Add X to game"

During VERIFICATION phase:
- [ ] Manual testing
- [ ] Bot testing
- [ ] Check acceptance criteria

After completion:
- [ ] All tests pass
- [ ] All acceptance criteria met
- [ ] Documentation updated
- [ ] Status changed to 🟢 Complete

---

## Running Tests

```bash
# Run all tests
pytest -v

# Run specific test file
pytest test_difficulty_scaling.py -v

# Run with coverage
pytest --cov=. --cov-report=html

# Run integration tests
python test_gameplay.py

# Run bot verification
python autoplay_bot_full.py --time 300
```

---

## Getting Help

### Documentation to Read:

1. **Before Starting:**
   - `README.md` - Project overview
   - `GAME_VISION.md` - Design philosophy
   - `TDD_ACTION_PLAN.md` - Development roadmap

2. **During Development:**
   - `game_architecture.py` - Architecture reference
   - `REFACTORING_GUIDE.md` - How to integrate new systems
   - Specific task file

3. **For Testing:**
   - `test_space_invaders.py` - Example tests
   - `test_gameplay.py` - Integration test examples

### Common Issues:

**Tests won't run:**
```bash
# Install test dependencies
pip install pytest pytest-cov

# Verify Python version
python --version  # Should be 3.8+
```

**Import errors:**
```python
# Make sure to import from correct module
from space_invaders import function_name  # Core logic
from game import SpaceInvadersGame  # Game class
from game_architecture import ClassName  # New architecture
```

**Tests pass but game breaks:**
- Check integration tests
- Run bot verification
- Manual playtest

---

## Task File Template

Creating new tasks? Use this template:

```markdown
# Task X.Y: Feature Name

## Status: 🔴 Not Started
## Priority: P0 - CRITICAL
## Context: Problem description
## Goal: What success looks like
## Prerequisites: What to read

## TDD Steps

### Phase 1: RED
- Create test file
- Write failing tests
- Run and verify failure

### Phase 2: GREEN
- Implement minimal code
- Make tests pass
- Commit

### Phase 3: REFACTOR
- Improve quality
- Keep tests green
- Commit

### Phase 4: Integration
- Connect to game
- Integration tests
- Commit

### Phase 5: Verification
- Manual test
- Bot test
- Check criteria

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2

## Estimated Time: Xh
## Dependencies: task_X_Y
## Next Task: task_X_Y
```

---

## Progress Tracking

**Sprint 1 Progress:**
- Task 1.1: 🔴 Not Started (0%)
- Task 1.2: 🔴 Not Started (0%)
- Task 1.3: 🔴 Not Started (0%)

**Overall Progress:** 0/3 tasks complete (0%)

---

**Remember: TDD isn't slower, it's FASTER because you catch bugs immediately!** ✨
