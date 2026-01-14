---
name: TDD Task
about: Create a TDD task for implementing a feature
title: '[TDD] '
labels: tdd, enhancement
assignees: ''
---

## Feature to Implement
<!-- Brief description of what needs to be built -->

## Test List (Base Functionality Only)
<!-- List core test cases - no advanced features yet -->

```python
describe("Feature Name", () => {
  it.todo("should handle basic case 1");
  it.todo("should handle basic case 2");
  it.todo("should handle edge case 1");
})
```

## TDD Phases

### 🔴 Red Phase
- [ ] Write first failing test
- [ ] Predict: What error will occur?
- [ ] Run test and verify prediction
- [ ] Document: Was prediction correct?

### 🟢 Green Phase
- [ ] Implement minimal code to pass test
- [ ] No premature optimization
- [ ] No features beyond current test
- [ ] Verify test passes

### 🔄 Refactor Phase
- [ ] Evaluate naming - does it reveal intent?
- [ ] Check for duplication (DRY)
- [ ] Calculate code mass (if applicable)
- [ ] Apply Simple Design rules
- [ ] Document: What was improved?

## Acceptance Criteria
<!-- What must be true for this to be complete? -->

- [ ] All tests pass
- [ ] Code follows Simple Design rules
- [ ] No duplication
- [ ] Clear, intention-revealing names
- [ ] Mass calculated (if complex logic)

## Related Issues/Tasks
<!-- Link to related work -->

## Notes
<!-- Any additional context for implementation -->

---

**TDD Checklist:**
- [ ] Test list created (base functionality only)
- [ ] One test activated at a time
- [ ] Predictions made before running tests
- [ ] Minimal implementations (no lookahead)
- [ ] Refactoring attempted after each green
- [ ] All phases documented
