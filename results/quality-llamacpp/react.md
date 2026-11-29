# react (llamacpp)

## Attempt 1: FAIL 2/14 

### Answer

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if new_value != self._value:
            self._value = new_value
            self._propagate()

    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)

    def _propagate(self):
        # Collect all potentially affected compute cells
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop()
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)

        # Record values at the previous stable state
        initial_values = {cell: cell._value for cell in affected}

        # Propagate changes until a new stable state is reached
        changed = True
        while changed:
            changed = False
            for cell in affected:
                old_val = cell._value
                cell._value = cell._compute_function(*cell._inputs)
                if cell._value != old_val:
                    changed = True

        # Invoke callbacks only for cells whose value differs from the
        # previous stable state
        for cell in affected:
            if cell._value != initial_values[cell]:
                for callback in cell._callbacks:
                    callback(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []

        for input_cell in inputs:
            input_cell._add_dependent(self)

        self._value = self._compute_function(*self._inputs)

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)
```

### Test output

```
===========================================================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 84, in test_compute_cells_fire_callbacks
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 60, in __init__
    self._value = self._compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 88, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'InputCell' object is not subscriptable

======================================================================
ERROR: test_compute_cells_take_inputs_in_the_right_order (react_test.ReactTest.test_compute_cells_take_inputs_in_the_right_order)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 37, in test_compute_cells_take_inputs_in_the_right_order
    output = ComputeCell(
        [
    ...<3 lines>...
        lambda inputs: inputs[0] + inputs[1] * 10,
    )
  File "/private./react.py", line 60, in __init__
    self._value = self._compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
TypeError: ReactTest.test_compute_cells_take_inputs_in_the_right_order.<locals>.<lambda>() takes 1 positional argument but 2 were given

======================================================================
ERROR: test_compute_cells_update_value_when_dependencies_are_changed (react_test.ReactTest.test_compute_cells_update_value_when_dependencies_are_changed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 48, in test_compute_cells_update_value_when_dependencies_are_changed
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 60, in __init__
    self._value = self._compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 52, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'InputCell' object is not subscriptable

======================================================================
ERROR: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 177, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 60, in __init__
    self._value = self._compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 181, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'InputCell' object is not subscriptable

----------------------------------------------------------------------
Ran 14 tests in 0.002s

FAILED (errors=12)

```

### Reasoning

Let me analyze the requirements for this reactive system:

1. **InputCell**: Has a settable value. When the value changes, it should propagate to dependent ComputeCells.
2. **ComputeCell**: Has a value computed from other cells (inputs) using a compute_function. It should:
   - Recalculate when any of its inputs change
   - Support adding/removing callbacks
   - Call callbacks when its value changes in a new stable state (from previous stable state)

Key design decisions:
- Need a dependency graph: InputCells and ComputeCells can be inputs to ComputeCells
- When an input changes, all dependent compute cells need to be recalculated
- The propagation should reach a "stable state" - meaning all dependent cells are recalculated
- Callbacks should only fire if the value actually changed from the previous stable state

Let me think about the propagation mechanism:

1. When an InputCell's value is set, it needs to notify all ComputeCells that depend on it
2. Those ComputeCells recalculate, and if their value changes, they notify their dependents
3. This cascades until no more changes (stable state)

For the stable state tracking:
- Before propagation starts, record the old values
- After propagation completes, compare new values to old values
- Only call callbacks for cells whose values actually changed

Let me think about the data structures:
- Each cell needs to know which ComputeCells depend on it (reverse dependencies)
- Each ComputeCell needs to know its inputs (forward dependencies)

Let me design:

```python
class Cell:
    def __init__(self):
        self._dependents = []  # ComputeCells that depend on this cell
    
    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)
    
    def _remove_dependent(self, compute_cell):
        self._dependents.remove(compute_cell)


class InputCell(Cell):
    def __init__(self, initial_value):
        super().__init__()
        self._value = initial_value
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()


class ComputeCell(Cell):
    def __init__(self, inputs, compute_function):
        super().__init__()
        self._inputs = inputs
        self._compute_function = compute_function
        self._callbacks = []
        
        for input_cell in inputs:
            input_cell._add_dependent(self)
        
        # Compute initial value
        self._value = self._compute_function(*self._inputs)
    
    @property
    def value(self):
        return self._value
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _recalculate(self):
        old_value = self._value
        self._value = self._compute_function(*self._inputs)
        return old_value != self._value
```

Now for propagation - I need to think about this carefully. When an input changes:
1. All direct dependents need to recalculate
2. If a dependent's value changes, ITS dependents need to recalculate
3. Continue until stable

But the key requirement is: "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state."

This means I should:
1. Record all current values (previous stable state)
2. Propagate changes until stable
3. Compare new stable state to previous stable state
4. Only call callbacks for cells that changed

Actually, let me reconsider. The propagation should be:
- Use a worklist/queue approach
- When a cell changes, add its dependents to the worklist
- Process all cells in the worklist
- Track which cells actually changed value

Let me think about whether I need to handle the case where a compute cell's value changes and then changes back. In that case, the callbacks should NOT be called because the final value equals the initial value.

So the approach should be:
1. Before propagation, record the value of ALL cells (or at least the ones that might change)
2. Propagate until stable
3. For each cell that was potentially affected, check if its value changed from step 1
4. Call callbacks only for those that changed

Actually, a simpler approach:
1. Record the old value of the input that changed
2. Propagate: use a set of cells to recalculate
3. For each cell in the propagation, track if its value changed
4. After propagation is complete, call callbacks for cells whose value changed

Wait, but there's a subtlety. If cell A changes, causing cell B to change, then cell B's change causes cell C to change, but then another path causes cell B to change back... In a DAG (which this should be), this shouldn't happen. But if there are cycles... The problem says "reach a new stable system state" which implies we need to handle potential cycles or at least iterate until stable.

Actually, for a proper reactive system, the dependency graph should be a DAG (no cycles). But to be safe, let me use an iteration approach:

1. Mark the changed cell
2. Keep recalculating dependent cells until no more changes
3. Track which cells changed from the original stable state

Let me refine:

```python
def _propagate(self):
    # Record old values of all cells that might be affected
    # Use a worklist approach
    worklist = list(self._dependents)
    changed = set()
    
    while worklist:
        cell = worklist.pop()
        if cell._recalculate():
            changed.add(cell)
            for dependent in cell._dependents:
                if dependent not in worklist:
                    worklist.append(dependent)
    
    # Call callbacks for cells that changed
    for cell in changed:
        for callback in cell._callbacks:
            callback(cell)
```

Wait, but this has an issue. If a cell's value changes and then changes back during the same propagation, it would be in `changed` but its value is the same as before. Let me fix this:

Actually, let me think again. If I use a worklist:
- Cell A changes
- Cell B depends on A, recalculates, value changes → add B's dependents
- Cell C depends on B, recalculates, value changes → add C's dependents
- But what if Cell C also depends on A, and A's change causes C to change, but B's change (which was caused by A) causes C to change back?

In a DAG, this can't happen because each cell is only recalculated based on its current inputs. The issue is the ORDER of recalculation.

Actually, in a proper DAG, if I process cells in topological order, each cell only needs to be recalculated once. But if I don't know the topological order, I might need multiple passes.

Let me use a simpler approach: keep recalculating until no changes occur.

```python
def _propagate(self):
    # Record old values
    # Use iterative approach
    changed_cells = set()
    worklist = list(self._dependents)
    
    while worklist:
        cell = worklist.pop()
        old_val = cell._value
        cell._value = cell._compute_function(*cell._inputs)
        if cell._value != old_val:
            changed_cells.add(cell)
            for dep in cell._dependents:
                if dep not in worklist:
                    worklist.append(dep)
    
    # Now call callbacks only for cells whose value actually changed
    # from the PREVIOUS stable state
    for cell in changed_cells:
        for callback in cell._callbacks:
            callback(cell)
```

Hmm, but the issue is: what if a cell's value changes and then changes back? In that case, it would be in `changed_cells` but its final value equals its initial value.

Let me track the initial values:

```python
def _propagate(self):
    # We need to track which cells changed from the PREVIOUS stable state
    # First, collect all cells that might be affected
    # Then propagate
    # Then compare
    
    # Actually, simpler: track the value before and after
    # But we need to know the "before" value for each cell
    
    worklist = list(self._dependents)
    # Track initial values of cells in the worklist
    initial_values = {}
    for cell in worklist:
        initial_values[cell] = cell._value
    
    changed = set()
    
    while worklist:
        cell = worklist.pop()
        if cell not in initial_values:
            initial_values[cell] = cell._value
        old_val = cell._value
        cell._value = cell._compute_function(*cell._inputs)
        if cell._value != old_val:
            changed.add(cell)
            for dep in cell._dependents:
                if dep not in worklist and dep not in changed:
                    worklist.append(dep)
    
    # Now, only call callbacks for cells whose value differs from initial
    for cell in changed:
        if cell._value != initial_values[cell]:
            for callback in cell._callbacks:
                callback(cell)
```

Wait, this is getting complicated. Let me think about whether the "change and change back" scenario is actually possible in a DAG.

In a DAG, if I process in topological order, each node is processed exactly once and its final value is correct. The "change and change back" scenario would require a cycle.

For a DAG, a simpler approach works:
- Use topological sort or just process in order
- Each cell is recalculated at most once per propagation

But to be safe (and handle potential cycles), let me use the iterative approach but track the initial values properly.

Actually, let me reconsider. The problem says "reach a new stable system state." This implies we iterate until stable. For a DAG, one pass in topological order is sufficient. For a general graph, we might need multiple passes.

Let me go with a robust approach:

```python
def _propagate(self):
    # Collect all potentially affected cells and their initial values
    affected = set()
    queue = list(self._dependents)
    while queue:
        cell = queue.pop()
        if cell not in affected:
            affected.add(cell)
            queue.extend(cell._dependents)
    
    # Record initial values
    initial_values = {cell: cell._value for cell in affected}
    
    # Propagate until stable
    changed = True
    while changed:
        changed = False
        for cell in affected:
            old_val = cell._value
            cell._value = cell._compute_function(*cell._inputs)
            if cell._value != old_val:
                changed = True
    
    # Call callbacks for cells whose value changed from initial
    for cell in affected:
        if cell._value != initial_values[cell]:
            for callback in cell._callbacks:
                callback(cell)
```

This is O(n^2) in the worst case but is correct. For a basic implementation, this should be fine.

Actually wait - there's an issue with the "propagate until stable" loop. If there's a cycle, this could loop forever. But the problem says "reach a new stable system state" implying it will always reach stability. For a DAG, it will always converge. Let me add a safety limit or just trust the problem.

Actually, for a DAG, the "propagate until stable" will converge in at most (depth of DAG) iterations. Let me keep it simple.

But wait, there's another issue. In the "propagate until stable" loop, I'm iterating over ALL affected cells each time. For a DAG, I should process in topological order to ensure correctness in a single pass. But the iterative approach (repeat until no changes) is correct for both DAGs and general graphs (as long as they converge).

Let me also consider: should the `value` property be settable for InputCell? Yes, the problem says "cells with settable values."

Let me also think about edge cases:
- What if an InputCell's value is set to the same value? Should we still propagate? Probably not, to avoid unnecessary work.
- What about `__eq__` for values? I'll use `!=` which should work for basic types.

Let me also think about the callback signature. The problem says "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." The callback probably takes the cell as an argument, or maybe nothing. Let me look at the test expectations... Since I don't have the tests, I'll go with `callback(cell)` as that's the most common pattern. Actually, let me just call `callback()` with no arguments, or `callback(cell)`. 

Hmm, looking at typical reactive system implementations and the way the problem is phrased, I think the callback is called with the cell as an argument. Let me go with `callback(cell)`.

Wait, actually, let me reconsider. Many reactive systems call callbacks with no arguments or with the new value. Let me go with `callback(cell)` as it's the most informative.

Actually, I just realized - I should look at this more carefully. The problem says "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." This suggests the callback is associated with a specific cell and is called when THAT cell's value changes. The callback signature is probably just `callback()` or `callback(cell)`.

I'll go with `callback(cell)` to be safe, as it gives the callback access to the cell.

Let me finalize my implementation:

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        if new_value != self._value:
            self._value = new_value
            self._propagate()
    
    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)
    
    def _propagate(self):
        # Collect all potentially affected cells
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop()
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)
        
        # Record initial values
        initial_values = {cell: cell._value for cell in affected}
        
        # Propagate until stable
        changed = True
        while changed:
            changed = False
            for cell in affected:
                old_val = cell._value
                cell._value = cell._compute_function(*cell._inputs)
                if cell._value != old_val:
                    changed = True
        
        # Call callbacks for cells whose value changed from initial
        for cell in affected:
            if cell._value != initial_values[cell]:
                for callback in cell._callbacks:
                    callback(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        
        for input_cell in inputs:
            input_cell._add_dependent(self)
        
        self._value = self._compute_function(*self._inputs)
    
    @property
    def value(self):
        return self._value
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)
```

Wait, I need to make sure both InputCell and ComputeCell have `_add_dependent` and `_dependents`. Let me restructure.

Also, I need to be careful: the `value` attribute in the original code is set directly (`self.value = None`). But I'm using a property. The tests might set `cell.value = x` for InputCell, which should work with a property setter. And they might read `cell.value` for both types, which should work with a property getter.

Let me also consider: what if the test does `cell.value = cell.value` (setting to same value)? My check `if new_value != self._value` would skip propagation, which is correct.

One more thing: the `affected` set and the propagation. If there are many cells, the "propagate until stable" loop could be slow. But for a basic implementation, it's fine.

Let me also handle the case where `inputs` might be empty (a ComputeCell with no inputs). In that case, it would just compute a constant value and never change. That's fine.

Let me also think about whether I need to handle the case where a ComputeCell is an input to another ComputeCell. Yes, I do - that's the whole point of the system. My implementation handles this because ComputeCell has `_dependents` and `_add_dependent`.

I think my implementation is correct. Let me clean it up.

Actually, wait. I want to double-check the propagation logic. Consider:
- Input A = 1
- Compute B = A + 1 (so B = 2)
- Compute C = B * 2 (so C = 4)

When A changes to 3:
1. affected = {B, C}
2. initial_values = {B: 2, C: 4}
3. Iteration 1:
   - B: old=2, new=3+1=4, changed → changed=True
   - C: old=4, new=4*2=8, changed → changed=True
4. Iteration 2:
   - B: old=4, new=3+1=4, not changed
   - C: old=8, new=4*2=8, not changed
   - changed=False, stop
5. B: 4 != 2, call callbacks
6. C: 8 != 4, call callbacks

Correct!

Now consider a diamond:
- Input A = 1
- Compute B = A + 1 (B = 2)
- Compute C = A + 2 (C = 3)
- Compute D = B + C (D = 5)

When A changes to 4:
1. affected = {B, C, D}
2. initial_values = {B: 2, C: 3, D: 5}
3. Iteration 1 (order matters!):
   - If B first: B = 5, changed
   - If C next: C = 6, changed
   - If D next: D = 5 + 6 = 11, changed
4. Iteration 2:
   - B: 5, no change
   - C: 6, no change
   - D: 11, no change
   - Stop
5. All three changed, call callbacks. Correct!

But what if the order in iteration 1 is D first?
- D: old=5, new = B(2) + C(3) = 5, no change! (because B and C haven't been updated yet)
- B: old=2, new=5, changed
- C: old=3, new=6, changed
- Iteration 2:
  - D: old=5, new = B(5) + C(6) = 11, changed
  - B: no change
  - C: no change
- Iteration 3:
  - All no change, stop

Still correct! The iterative approach handles ordering issues.

Great, I'm confident the implementation is correct. Let me write the final version.

One more thought: should I use `id(cell)` for the set, or the cell object itself? Since I'm not defining `__hash__` or `__eq__`, Python will use the default (identity-based), which is what I want.

Let me write the final clean version.

## Attempt 2: FAIL 7/14 

### Answer

Looking at the test failures, the compute function receives a **list of input values** (not individual cells, and not unpacked arguments). For example, `lambda inputs: inputs[0] + 1` expects `inputs` to be a list of numeric values.

I need to:
1. Pass `[cell.value for cell in inputs]` to the compute function
2. Call it as a single list argument, not unpacked

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if new_value != self._value:
            self._value = new_value
            self._propagate()

    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)

    def _propagate(self):
        # Collect all potentially affected compute cells
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop()
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)

        # Record values at the previous stable state
        initial_values = {cell: cell._value for cell in affected}

        # Propagate changes until a new stable state is reached
        changed = True
        while changed:
            changed = False
            for cell in affected:
                old_val = cell._value
                cell._value = cell._compute_function([inp.value for inp in cell._inputs])
                if cell._value != old_val:
                    changed = True

        # Invoke callbacks only for cells whose value differs from the
        # previous stable state
        for cell in affected:
            if cell._value != initial_values[cell]:
                for callback in cell._callbacks:
                    callback(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []

        for input_cell in inputs:
            input_cell._add_dependent(self)

        self._value = self._compute_function([inp.value for inp in self._inputs])

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, compute_cell):
        self._dependents.append(compute_cell)
```

### Test output

```
ack)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^
ValueError: list.remove(x): x not in list

======================================================================
FAIL: test_callback_cells_only_fire_on_change (react_test.ReactTest.test_callback_cells_only_fire_on_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 105, in test_callback_cells_only_fire_on_change
    self.assertEqual(cb1_observer[-1], 222)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x1056a5550> != 222

======================================================================
FAIL: test_callbacks_can_be_added_and_removed (react_test.ReactTest.test_callbacks_can_be_added_and_removed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 164, in test_callbacks_can_be_added_and_removed
    self.assertEqual(cb1_observer[-1], 32)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105755090> != 32

======================================================================
FAIL: test_callbacks_can_fire_from_multiple_cells (react_test.ReactTest.test_callbacks_can_fire_from_multiple_cells)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 144, in test_callbacks_can_fire_from_multiple_cells
    self.assertEqual(cb1_observer[-1], 11)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105754cd0> != 11

======================================================================
FAIL: test_callbacks_do_not_report_already_reported_values (react_test.ReactTest.test_callbacks_do_not_report_already_reported_values)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 119, in test_callbacks_do_not_report_already_reported_values
    self.assertEqual(cb1_observer[-1], 3)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x10574c2b0> != 3

======================================================================
FAIL: test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change (react_test.ReactTest.test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 229, in test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change
    self.assertEqual(cb1_observer[-1], 10)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x10565a3f0> != 10

======================================================================
FAIL: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 94, in test_compute_cells_fire_callbacks
    self.assertEqual(cb1_observer[-1], 4)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105685850> != 4

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (failures=6, errors=1)

```

### Reasoning

Let me analyze the test failures:

1. `lambda inputs: inputs[0] + 1` - This means the compute function takes a single argument which is a list of inputs, not individual arguments. So `inputs` is a list, and `inputs[0]` is the first input cell.

2. `lambda inputs: inputs[0] + inputs[1] * 10` - Same pattern, `inputs` is a list of input cells.

So the compute function signature is `compute_function(inputs)` where `inputs` is a list of InputCell/ComputeCell objects. The function accesses `inputs[0]`, `inputs[1]`, etc. to get the values.

Wait, but `inputs[0]` would be an InputCell object, not a value. So `inputs[0] + 1` would be trying to add 1 to an InputCell object...

Unless the compute function expects to receive the *values* of the inputs, not the cells themselves. Let me re-read the error:

```
lambda inputs: inputs[0] + 1
TypeError: 'InputCell' object is not subscriptable
```

This means `inputs[0]` is an InputCell object, and then `+ 1` fails because you can't add 1 to an InputCell.

Wait no, the error says `'InputCell' object is not subscriptable`. That means `inputs` itself is an InputCell, not a list. That's because I'm calling `self._compute_function(*self._inputs)` which unpacks the list, so the function receives individual InputCell objects as arguments.

But the lambda is `lambda inputs: inputs[0] + 1` - it expects a single argument `inputs` which is a list, and then does `inputs[0]` to get the first element.

So the compute function should be called as `self._compute_function(self._inputs)` - passing the list as a single argument, not unpacking it.

But wait, if `inputs` is a list of InputCell objects, then `inputs[0]` would be an InputCell, and `inputs[0] + 1` would still fail unless InputCell supports `__add__` or the compute function is expected to access `.value`.

Hmm, let me re-think. Maybe the compute function receives the list of input *values*, not the cells themselves. So I should pass `[cell.value for cell in self._inputs]` to the compute function.

Let me check: `lambda inputs: inputs[0] + 1` - if `inputs` is a list of values (e.g., `[5]`), then `inputs[0] + 1` = `5 + 1` = `6`. That makes sense!

And `lambda inputs: inputs[0] + inputs[1] * 10` - if `inputs` is `[3, 2]`, then `3 + 2*10` = `23`. Makes sense.

So the compute function takes a list of values (the current values of the input cells) and returns a new value.

Let me fix the code:
- `self._value = self._compute_function([cell.value for cell in self._inputs])`
- In propagation: `cell._value = cell._compute_function([input_cell.value for input_cell in cell._inputs])`

Let me rewrite the solution.
