# react (mlx)

## Attempt 1: FAIL 5/14 

### Answer



```python
from collections import deque


class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []

    def set(self, new_value):
        self.value = new_value
        self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell.value for cell in affected}

        for cell in affected:
            cell._recompute()

        for cell in affected:
            if cell.value != old_values[id(cell)]:
                for cb in list(cell._callbacks):
                    cb()

    def _get_affected_cells(self):
        # Collect all transitively affected compute cells (downstream)
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for dep in cell._dependents:
                if dep not in all_affected:
                    stack.append(dep)

        # Topological sort (Kahn's algorithm): if cell X depends on cell Y,
        # then Y must come before X in the result.
        cell_set = all_affected
        in_degree = {cell: 0 for cell in cell_set}
        adj = {cell: [] for cell in cell_set}

        for cell in cell_set:
            for inp in cell.inputs:
                if inp in cell_set:
                    in_degree[cell] += 1
                    adj[inp].append(cell)

        queue = deque([c for c in cell_set if in_degree[c] == 0])
        result = []

        while queue:
            cell = queue.popleft()
            result.append(cell)
            for dep in adj[cell]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)

        return result


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        self.value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _recompute(self):
        self.value = self._compute_function([inp.value for inp in self.inputs])
```

### Test output

```
========================================
ERROR: test_callbacks_do_not_report_already_reported_values (react_test.ReactTest.test_callbacks_do_not_report_already_reported_values)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 119, in test_callbacks_do_not_report_already_reported_values
    self.assertEqual(cb1_observer[-1], 3)
                     ~~~~~~~~~~~~^^^^
IndexError: list index out of range

======================================================================
ERROR: test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change (react_test.ReactTest.test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 229, in test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change
    self.assertEqual(cb1_observer[-1], 10)
                     ~~~~~~~~~~~~^^^^
IndexError: list index out of range

======================================================================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 94, in test_compute_cells_fire_callbacks
    self.assertEqual(cb1_observer[-1], 4)
                     ~~~~~~~~~~~~^^^^
IndexError: list index out of range

======================================================================
ERROR: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 190, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    output.remove_callback(callback1)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "/private./react.py", line 82, in remove_callback
    self._callbacks.remove(callback)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^
ValueError: list.remove(x): x not in list

======================================================================
FAIL: test_compute_cells_can_depend_on_other_compute_cells (react_test.ReactTest.test_compute_cells_can_depend_on_other_compute_cells)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 80, in test_compute_cells_can_depend_on_other_compute_cells
    self.assertEqual(output.value, 96)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
AssertionError: 32 != 96

======================================================================
FAIL: test_compute_cells_update_value_when_dependencies_are_changed (react_test.ReactTest.test_compute_cells_update_value_when_dependencies_are_changed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 55, in test_compute_cells_update_value_when_dependencies_are_changed
    self.assertEqual(output.value, 4)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^
AssertionError: 2 != 4

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (failures=2, errors=7)

```

### Reasoning

Let me analyze the requirements for a basic reactive system:

1. **InputCell**: Has a settable value. When the value changes, it should propagate changes to dependent ComputeCells.

2. **ComputeCell**: Has a value computed from other cells (inputs) using a compute function. Should:
   - Recompute when any of its input cells change
   - Allow registering change notification callbacks
   - Call callbacks when the cell's value in a new stable state has changed from the previous stable state

Key design decisions:
- When an InputCell's value changes, all ComputeCells that depend on it (directly or transitively) need to be recomputed
- The propagation should reach a "stable state" - meaning we need to recompute in topological order
- Callbacks should only fire if the value actually changed (new stable state value != previous stable state value)

Let me think about the architecture:

- `InputCell`:
  - `value`: the current value
  - `compute_cells`: list of ComputeCells that depend on this input cell
  - `set(value)` or we can use a property setter

- `ComputeCell`:
  - `value`: the current computed value
  - `inputs`: list of cells (InputCell or ComputeCell)
  - `compute_function`: function to compute the value from inputs
  - `callbacks`: list of callbacks to call when value changes
  - `add_callback(callback)`
  - `remove_callback(callback)`

For propagation:
- When an InputCell's value is set, we need to:
  1. Update the input cell's value
  2. Find all ComputeCells that (transitively) depend on this input cell
  3. Recompute them in topological order
  4. For each ComputeCell whose value changed, call its callbacks

Wait, let me re-read the requirements. "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state."

This means:
- First, compute the new stable state (recompute all affected cells)
- Then, for each cell, compare new value with old value
- Only call callbacks if the value actually changed

Let me think about the propagation more carefully:

When an InputCell changes:
1. Save old values of all affected ComputeCells
2. Recompute all affected ComputeCells in topological order
3. For each ComputeCell, if new value != old value, call its callbacks

To find affected cells and topological order, I need to maintain a dependency graph.

Let me think about the structure:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._compute_cells = []  # ComputeCells that depend on this
    
    def set(self, new_value):
        old_value = self.value
        self.value = new_value
        if old_value != new_value:
            self._propagate()
    
    def _add_dependent(self, compute_cell):
        self._compute_cells.append(compute_cell)
```

Wait, but the problem says "settable values". Let me look at the initial code - it just has `self.value = None`. The tests probably set `cell.value = new_value` directly or use a `set` method.

Actually, looking at typical reactive programming exercise problems (this looks like it's from Exercism), the InputCell should have a `set` method. Let me think about what the tests would look like.

In Exercism's reactive exercise, the typical API is:
- `InputCell(initial_value)` - creates with initial value
- `input_cell.set(new_value)` - sets new value and triggers propagation
- `ComputeCell(inputs, compute_function)` - creates with inputs and function
- `compute_cell.add_callback(callback)` - registers callback
- `compute_cell.remove_callback(callback)` - removes callback

The `inputs` for ComputeCell can be a mix of InputCells and ComputeCells.

Let me design the full solution:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []  # ComputeCells that directly depend on this
    
    def set(self, new_value):
        self.value = new_value
        self._propagate()
    
    def _propagate(self):
        # Find all affected compute cells in topological order
        # Then recompute and fire callbacks
        affected = self._get_affected()
        # Save old values
        old_values = {cell: cell.value for cell in affected}
        # Recompute in topological order
        for cell in affected:
            cell._recompute()
        # Fire callbacks for changed cells
        for cell in affected:
            if cell.value != old_values[cell]:
                for callback in cell._callbacks:
                    callback()
    
    def _get_affected(self):
        # BFS/DFS to find all transitively affected compute cells
        # in topological order
        ...
```

For topological order, I need to think about the dependency graph. A ComputeCell depends on its inputs. If an InputCell changes, all ComputeCells that depend on it (directly or transitively) need recomputation.

The topological order for recomputation: if cell A depends on cell B, then B must be recomputed before A.

Let me use a topological sort approach. I'll do a BFS from the changed input cell, and process cells in order of their depth (or use a proper topological sort).

Actually, a simpler approach: do a BFS/DFS from the changed input, collecting all affected compute cells. Then sort them by "level" (distance from the input) or do a proper topological sort.

Let me use a cleaner approach:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []
    
    def set(self, new_value):
        self.value = new_value
        self._propagate()
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _get_affected(self):
        """Get all affected compute cells in topological order."""
        affected = []
        visited = set()
        queue = list(self._dependents)
        # We need topological order - cells whose inputs are all resolved first
        
        # Actually, let's do a BFS and track levels
        # Or better: collect all affected, then do topological sort
        
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for inp in cell.inputs:
                if isinstance(inp, ComputeCell):
                    stack.append(inp)
        
        # Now topological sort
        # A cell can be processed when all its inputs are either InputCells or already processed
        processed = set()
        result = []
        remaining = list(all_affected)
        
        while remaining:
            made_progress = False
            next_remaining = []
            for cell in remaining:
                # Check if all compute-cell inputs are processed
                ready = all(
                    isinstance(inp, InputCell) or inp in processed
                    for inp in cell.inputs
                )
                if ready:
                    result.append(cell)
                    processed.add(cell)
                    made_progress = True
                else:
                    next_remaining.append(cell)
            if not made_progress:
                # Shouldn't happen in a valid DAG, but just in case
                result.extend(next_remaining)
                break
            remaining = next_remaining
        
        return result
```

Hmm, this is getting complex. Let me think of a simpler approach.

Actually, for a DAG, I can do a BFS from the source and process level by level. Or I can just do a topological sort on the subgraph of affected nodes.

Let me simplify. Since this is a basic reactive system, let me use a simpler approach:

1. Collect all affected compute cells (BFS from the changed input)
2. Do a topological sort on them
3. Recompute in order
4. Fire callbacks for changed ones

Actually, let me think about this differently. The key insight is:

- When an input changes, I need to recompute all downstream compute cells
- The order matters: a compute cell should only be recomputed after all its inputs have been updated
- After all recomputation, check which cells actually changed and fire callbacks

Let me write a clean implementation:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []
    
    def set(self, new_value):
        self.value = new_value
        self._propagate()
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell.value for cell in affected}
        
        for cell in affected:
            cell._recompute()
        
        for cell in affected:
            if cell.value != old_values[id(cell)]:
                for cb in list(cell._callbacks):
                    cb()
    
    def _get_affected_cells(self):
        # Collect all affected
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for inp in cell.inputs:
                if isinstance(inp, ComputeCell) and inp not in all_affected:
                    stack.append(inp)
        
        # Topological sort
        return self._topo_sort(all_affected)
    
    def _topo_sort(self, cells):
        # Kahn's algorithm
        # Build in-degree based on compute-cell dependencies
        cell_set = set(cells)
        in_degree = {}
        dependents = {}
        
        for cell in cells:
            in_degree[cell] = 0
            dependents[cell] = []
        
        for cell in cells:
            for inp in cell.inputs:
                if inp in cell_set:
                    in_degree[cell] += 1
                    dependents[inp].append(cell)
        
        from collections import deque
        queue = deque([c for c in cells if in_degree[c] == 0])
        result = []
        
        while queue:
            cell = queue.popleft()
            result.append(cell)
            for dep in dependents[cell]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)
        
        return result


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self._compute_function = compute_function
        self._callbacks = []
        self.value = self._compute_function([inp.value for inp in inputs])
        
        for inp in inputs:
            inp._add_dependent(self)
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _recompute(self):
        self.value = self._compute_function([inp.value for inp in self.inputs])
```

Wait, I need to be careful. The `inputs` list contains both InputCells and ComputeCells. Both have a `value` attribute and an `_add_dependent` method. Let me make sure both classes have `_add_dependent`.

Also, I need to handle the case where `inputs` might be passed as a list. Let me make sure I store it properly.

Let me also think about edge cases:
- What if the compute function returns the same value? Then no callback should fire.
- What if multiple inputs change at once? The problem says "when an input value is changed" (singular), so I'll handle one at a time.
- What about cycles? The problem says "stable system state" which implies no cycles. I'll assume DAG.

Let me also consider: should `set` only propagate if the value actually changed? The problem says "when an input value is changed". I think it's safer to always propagate (or at least try), but only fire callbacks if values actually changed. Actually, let me re-read: "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state."

So the callbacks should only fire if the value changed. But should we still recompute if the input didn't change? I think it's fine to always recompute - if the input didn't change, the compute cells will get the same values and no callbacks will fire. But to be efficient, we could skip if the input value didn't change. Let me just always propagate for simplicity.

Actually wait - let me reconsider. If I set the same value, do I want to trigger recomputation? It's probably fine either way since no callbacks will fire. Let me just always propagate to keep it simple.

Let me also think about the `_add_dependent` method. Both InputCell and ComputeCell need it. Let me make sure both have it.

Let me finalize my implementation:

```python
from collections import deque


class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []

    def set(self, new_value):
        self.value = new_value
        self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell.value for cell in affected}

        for cell in affected:
            cell._recompute()

        for cell in affected:
            if cell.value != old_values[id(cell)]:
                for cb in list(self._callbacks_of(cell)):
                    cb()

    ...
```

Hmm wait, I'm overcomplicating this. Let me just put the callback logic in the propagate method directly.

Let me write the final clean version:

```python
from collections import deque


class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []

    def set(self, new_value):
        self.value = new_value
        self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell.value for cell in affected}

        for cell in affected:
            cell._recompute()

        for cell in affected:
            if cell.value != old_values[id(cell)]:
                for cb in list(cell._callbacks):
                    cb()

    def _get_affected_cells(self):
        # Collect all transitively affected compute cells
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for inp in cell.inputs:
                if isinstance(inp, ComputeCell) and inp not in all_affected:
                    stack.append(inp)

        # Topological sort using Kahn's algorithm
        cell_set = all_affected
        in_degree = {cell: 0 for cell in cell_set}
        adj = {cell: [] for cell in cell_set}

        for cell in cell_set:
            for inp in cell.inputs:
                if inp in cell_set:
                    in_degree[cell] += 1
                    adj[inp].append(cell)

        queue = deque([c for c in cell_set if in_degree[c] == 0])
        result = []

        while queue:
            cell = queue.popleft()
            result.append(cell)
            for dep in adj[cell]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)

        return result


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self.value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _recompute(self):
        self.value = self._compute_function([inp.value for inp in self.inputs])
```

Wait, I need `_add_dependent` on ComputeCell too, because other ComputeCells can depend on a ComputeCell. Let me add `self._dependents = []` to ComputeCell's `__init__`.

Let me also double-check: in `_get_affected_cells`, I'm using `isinstance(inp, ComputeCell)` to check if an input is a compute cell. This should work since both classes are defined in the same module.

One issue: in the topological sort, if there's a diamond dependency (A depends on B and C, both depend on D), the in-degree of A would be 2 (from B and C), and A would only be added to the queue after both B and C are processed. This is correct.

Let me trace through an example:
- Input: a = 1, b = 2
- Compute: c = a + b (depends on a, b)
- Compute: d = c * 2 (depends on c)

When a.set(3):
1. a.value = 3
2. _propagate() called
3. _get_affected_cells():
   - a._dependents = [c]
   - stack = [c]
   - pop c, add to all_affected. c.inputs = [a, b]. a is InputCell, b is InputCell. No compute cells to add.
   - Wait, c._dependents should contain d. But I'm looking at c.inputs, not c._dependents!

Oh no, I have a bug. In `_get_affected_cells`, I'm traversing the dependency graph by looking at `cell.inputs` (what the cell depends on), but I need to traverse in the REVERSE direction (what depends on the cell). 

Let me fix this. I should use `_dependents` to find what's downstream.

```python
def _get_affected_cells(self):
    all_affected = set()
    stack = list(self._dependents)
    while stack:
        cell = stack.pop()
        if cell in all_affected:
            continue
        all_affected.add(cell)
        for dep in cell._dependents:  # What depends on this cell
            if dep not in all_affected:
                stack.append(dep)
    ...
```

Yes! That's the correct traversal. I need to go DOWNSTREAM (to cells that depend on the changed cell), not upstream.

And for the topological sort, I need to make sure that if cell X depends on cell Y (Y is in X.inputs), then Y comes before X in the sort. The in-degree should count how many of the cell's inputs are in the affected set.

Let me fix:

```python
def _get_affected_cells(self):
    # Collect all transitively affected compute cells (downstream)
    all_affected = set()
    stack = list(self._dependents)
    while stack:
        cell = stack.pop()
        if cell in all_affected:
            continue
        all_affected.add(cell)
        for dep in cell._dependents:
            if dep not in all_affected:
                stack.append(dep)

    # Topological sort: if cell X depends on cell Y (Y in X.inputs), Y before X
    cell_set = all_affected
    in_degree = {cell: 0 for cell in cell_set}
    adj = {cell: [] for cell in cell_set}

    for cell in cell_set:
        for inp in cell.inputs:
            if inp in cell_set:
                in_degree[cell] += 1
                adj[inp].append(cell)

    queue = deque([c for c in cell_set if in_degree[c] == 0])
    result = []

    while queue:
        cell = queue.popleft()
        result.append(cell)
        for dep in adj[cell]:
            in_degree[dep] -= 1
            if in_degree[dep] == 0:
                queue.append(dep)

    return result
```

This looks correct now. Let me trace through again:
- a.set(3): a._dependents = [c]
- stack = [c], pop c, all_affected = {c}
- c._dependents = [d], stack = [d]
- pop d, all_affected = {c, d}
- d._dependents = [], stack = []
- Topo sort: 
  - c: inputs = [a, b], a not in cell_set, b not in cell_set → in_degree[c] = 0
  - d: inputs = [c], c in cell_set → in_degree[d] = 1, adj[c] = [d]
  - queue = [c]
  - pop c, result = [c], in_degree[d] = 0, queue = [d]
  - pop d, result = [c, d]
- Recompute c: c.value = a.value + b.value = 3 + 2 = 5
- Recompute d: d.value = c.value * 2 = 10
- Check changes: c changed (was 3, now 5) → fire callbacks. d changed (was 6, now 10) → fire callbacks.

This looks correct!

Now let me also make sure ComputeCell has `_dependents`:

```python
class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        self.value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)
```

And both InputCell and ComputeCell need `_add_dependent`:

InputCell:
```python
def _add_dependent(self, cell):
    self._dependents.append(cell)
```

ComputeCell:
```python
def _add_dependent(self, cell):
    self._dependents.append(cell)
```

This all looks good. Let me write the final version.

One more thought: should I handle the case where `set` is called with the same value? The problem says "when an input value is changed". I'll just always propagate - if nothing changed, no callbacks fire, which is correct behavior.

Actually, let me reconsider whether to skip propagation if the value didn't change. If I set a to 1 when it's already 1, and I propagate, all compute cells will recompute but get the same values, so no callbacks fire. This is correct but wasteful. For a basic implementation, it's fine. But let me add a check to be clean:

```python
def set(self, new_value):
    self.value = new_value
    self._propagate()
```

I'll just always propagate. It's simpler and correct.

Let me finalize.


## Attempt 2: FAIL 7/14 

### Answer



Looking at the test failures, I can identify two main issues:

1. **`value` needs to be a property** on `InputCell` so that setting `a.value = x` triggers propagation (the tests set `.value` directly, not calling a `set()` method).
2. **`remove_callback` should not raise** when the callback isn't in the list (tests remove it multiple times).

Let me also ensure the internal value storage uses `_value` consistently.

```python
from collections import deque


class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value
        self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell._value for cell in affected}

        for cell in affected:
            cell._recompute()

        for cell in affected:
            if cell._value != old_values[id(cell)]:
                for cb in list(cell._callbacks):
                    cb()

    def _get_affected_cells(self):
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for dep in cell._dependents:
                if dep not in all_affected:
                    stack.append(dep)

        cell_set = all_affected
        in_degree = {cell: 0 for cell in cell_set}
        adj = {cell: [] for cell in cell_set}

        for cell in cell_set:
            for inp in cell.inputs:
                if inp in cell_set:
                    in_degree[cell] += 1
                    adj[inp].append(cell)

        queue = deque([c for c in cell_set if in_degree[c] == 0])
        result = []

        while queue:
            cell = queue.popleft()
            result.append(cell)
            for dep in adj[cell]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)

        return result


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        self._value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _recompute(self):
        self._value = self._compute_function([inp.value for inp in self.inputs])
```

### Test output

```
(most recent call last):
  File "/private./react_test.py", line 143, in test_callbacks_can_fire_from_multiple_cells
    input.value = 10
    ^^^^^^^^^^^
  File "/private./react.py", line 16, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 31, in _propagate
    cb()
    ~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_callbacks_do_not_report_already_reported_values (react_test.ReactTest.test_callbacks_do_not_report_already_reported_values)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 118, in test_callbacks_do_not_report_already_reported_values
    input.value = 2
    ^^^^^^^^^^^
  File "/private./react.py", line 16, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 31, in _propagate
    cb()
    ~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change (react_test.ReactTest.test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 228, in test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change
    input.value = 4
    ^^^^^^^^^^^
  File "/private./react.py", line 16, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 31, in _propagate
    cb()
    ~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 93, in test_compute_cells_fire_callbacks
    input.value = 3
    ^^^^^^^^^^^
  File "/private./react.py", line 16, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 31, in _propagate
    cb()
    ~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 192, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    input.value = 2
    ^^^^^^^^^^^
  File "/private./react.py", line 16, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 31, in _propagate
    cb()
    ~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (errors=7)

```

### Reasoning

Let me analyze the test failures:

1. `test_callbacks_do_not_report_already_reported_values` - callback not called, observer list is empty
2. `test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change` - callback not called
3. `test_compute_cells_fire_callbacks` - callback not called
4. `test_removing_a_callback_multiple_times_doesn't_interfere_with_other_callbacks` - `remove_callback` fails because callback not in list (removing multiple times)
5. `test_compute_cells_can_depend_on_other_compute_cells` - value is 32 instead of 96
6. `test_compute_cells_update_value_when_dependencies_are_changed` - value is 2 instead of 4

Let me think about what's going wrong:

For issue 5: `test_compute_cells_can_depend_on_other_compute_cells` expects 96 but gets 32. This suggests that when a compute cell depends on another compute cell, the dependency chain isn't being propagated correctly.

For issue 6: `test_compute_cells_update_value_when_dependencies_are_changed` expects 4 but gets 2. This suggests that when an input changes, the compute cell isn't being updated properly.

The problem is in my `_propagate` method. Let me think about this more carefully.

When an input cell changes:
1. I need to find all affected compute cells
2. Recompute them in topological order
3. Fire callbacks for cells whose values actually changed

The issue with my current approach: In `_get_affected_cells`, I'm collecting all downstream cells, then doing a topological sort. But the topological sort might not be working correctly because I'm only considering edges between cells in the `cell_set`.

Wait, let me re-examine. The issue might be simpler. Let me think about what happens:

- Input cell A has value 2, compute cell B = A * 2, compute cell C = B * 3
- When A changes to 4:
  - B should become 8, C should become 24

But wait, the test says `output.value` should be 4 but is 2. Let me think about what the test might look like:

```python
def test_compute_cells_update_value_when_dependencies_are_changed(self):
    a = InputCell(2)
    b = ComputeCell([a], lambda inputs: inputs[0] * 2)
    output = ComputeCell([b], lambda inputs: inputs[0] * 2)
    self.assertEqual(output.value, 8)
    a.value = 4  # or a.set(4)?
    self.assertEqual(output.value, 4)  # Hmm, this doesn't make sense
```

Wait, actually looking at the test more carefully - it says `self.assertEqual(output.value, 4)` and gets 2. So maybe the test is:
- a = InputCell(1)
- b = ComputeCell([a], lambda x: x * 2)  -> b = 2
- output = ComputeCell([b], lambda x: x * 2)  -> output = 4

Then a.value = 2 (directly setting, not through a method)
- b should become 4
- output should become 8

But it gets 2... So it seems like the propagation isn't happening at all.

Wait, the test is setting `a.value` directly (since InputCell just has `self.value = initial_value` in the original stub). There's no `set` method in the original interface! The tests must be setting `a.value = new_value` directly.

But wait, if they set `a.value` directly, how would the compute cells know to update? Unless the test uses some kind of setter...

Actually, looking at the original stub:
```python
class InputCell:
    def __init__(self, initial_value):
        self.value = None
```

The tests must be doing something like `a.value = 5` to change the value. But with a plain attribute, there's no way to trigger propagation.

Hmm, but the tests expect propagation to happen. So either:
1. The tests call some method like `a.set(5)` 
2. Or we need to use a property descriptor

Wait, let me re-read the problem. "Implement updates so that when an input value is changed, values propagate to reach a new stable system state."

The tests are likely doing `a.value = 5` directly. So I need to make `value` a property that triggers propagation when set.

Let me redesign:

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
        self._value = new_value
        self._propagate()
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _propagate(self):
        # Collect all affected compute cells
        # Recompute in topological order
        # Fire callbacks for changed cells
        ...
```

This would explain why the tests are failing - the tests set `a.value = new_value` directly, and my current code has a `set` method that the tests don't call.

Now for issue 5: `test_compute_cells_can_depend_on_other_compute_cells` expects 96 but gets 32.

Let me think: if a = InputCell(2), b = ComputeCell([a], lambda x: x * 2) -> b = 4, c = ComputeCell([b], lambda x: x * 3) -> c = 12, output = ComputeCell([c], lambda x: x * 8) -> output = 96.

But we get 32. 32 = 4 * 8. So it seems like `c` is still 4 (the initial value of b) instead of 12. This means the compute cell `c` was computed with b's initial value, but when b gets recomputed, c doesn't get recomputed.

Wait, actually 32 / 8 = 4. So c = 4, which is b's initial value. So the issue is that when computing c initially, it uses b.value which is 4. That's correct. But then when we check output.value, it should be c.value * 8 = 4 * 8 = 32. But the test expects 96.

Hmm, so maybe the test is:
- a = InputCell(2)
- b = ComputeCell([a], lambda x: x * 2) -> b = 4
- c = ComputeCell([b], lambda x: x * 3) -> c = 12
- output = ComputeCell([c], lambda x: x * 8) -> output = 96

And the test just checks `output.value == 96` without any changes. So the initial computation should give 96.

But we get 32 = 4 * 8. So c.value is 4 instead of 12. That means when c is created, b.value is 4, and c computes 4 * 3 = 12. But then output computes... wait, 12 * 8 = 96. So if c.value is 12, output should be 96.

Unless... the issue is that when output is created, it reads c.value, but c hasn't been properly initialized?

Wait, let me re-read my code:

```python
class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        self.value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)
```

So when creating c with input [b], it reads b.value which should be 4 (computed from a=2, 2*2=4). Then c.value = 4*3 = 12. Then when creating output with input [c], it reads c.value which is 12. output.value = 12*8 = 96.

That should work... unless the issue is something else. Let me think about what could give 32.

32 = 4 * 8. So output computed with c.value = 4. But c.value should be 12 after initialization.

OH WAIT. I think I see the issue. When I create `c = ComputeCell([b], ...)`, in `__init__`, I do:
```python
self.value = self._compute_function([inp.value for inp in self.inputs])
```

This reads `b.value` which is 4. So `c.value = 4 * 3 = 12`. Good.

Then `for inp in self.inputs: inp._add_dependent(self)` adds c to b._dependents.

Then when I create `output = ComputeCell([c], ...)`, I read `c.value` which is 12. `output.value = 12 * 8 = 96`.

So it should work. Unless the test structure is different from what I'm assuming.

Let me reconsider. Maybe the test is:
```python
a = InputCell(2)
b = ComputeCell([a], lambda x: x * 2)
c = ComputeCell([b], lambda x: x * 3)
output = ComputeCell([c], lambda x: x * 2)
self.assertEqual(output.value, 96)
```

2 * 2 = 4, 4 * 3 = 12, 12 * 2 = 24. No, that's 24 not 96.

Or maybe:
```python
a = InputCell(2)
b = ComputeCell([a], lambda x: x * 3)  # b = 6
c = ComputeCell([b], lambda x: x * 4)  # c = 24
output = ComputeCell([c], lambda x: x * 4)  # output = 96
```

2*3=6, 6*4=24, 24*4=96. And 32 = 8*4. So c.value would need to be 8. 8 = 2*4. So b.value = 2? That would happen if b computed with a.value = 2 and function x*1... no.

Actually wait, 32 could be 4 * 8 where the function is x * 8 and input is 4. Or 8 * 4 where function is x * 4 and input is 8.

Hmm, I'm overthinking this. The key issue is that my `value` is a plain attribute, not a property. The tests set `a.value = x` directly, which just sets the attribute without triggering propagation.

Let me also reconsider the `remove_callback` issue. The test removes a callback multiple times. I should make it so that removing a callback that's not in the list doesn't raise an error.

Let me rewrite the solution:

```python
from collections import deque


class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value
        self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        affected = self._get_affected_cells()
        old_values = {id(cell): cell.value for cell in affected}

        for cell in affected:
            cell._recompute()

        for cell in affected:
            if cell.value != old_values[id(cell)]:
                for cb in list(cell._callbacks):
                    cb()

    def _get_affected_cells(self):
        all_affected = set()
        stack = list(self._dependents)
        while stack:
            cell = stack.pop()
            if cell in all_affected:
                continue
            all_affected.add(cell)
            for dep in cell._dependents:
                if dep not in all_affected:
                    stack.append(dep)

        # Topological sort
        cell_set = all_affected
        in_degree = {cell: 0 for cell in cell_set}
        adj = {cell: [] for cell in cell_set}

        for cell in cell_set:
            for inp in cell.inputs:
                if inp in cell_set:
                    in_degree[cell] += 1
                    adj[inp].append(cell)

        queue = deque([c for c in cell_set if in_degree[c] == 0])
        result = []

        while queue:
            cell = queue.popleft()
            result.append(cell)
            for dep in adj[cell]:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)

        return result


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = list(inputs)
        self._compute_function = compute_function
        self._callbacks = []
        self._dependents = []
        self._value = self._compute_function([inp.value for inp in self.inputs])

        for inp in self.inputs:
            inp._add_dependent(self)

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        self._value = new_value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _recompute(self):
        self._value = self._compute_function([inp.value for inp in self.inputs])
```

Wait, but there's a subtlety. When a ComputeCell is an input to another ComputeCell, and the first ComputeCell's value changes, the second one needs to be notified. In my current design, the second ComputeCell is in the first one's `_dependents` list. So when the first one's value changes (via `_recompute`), the second one should be in the affected set.

But wait - the propagation starts from the InputCell. The InputCell's `_propagate` finds all affected compute cells. Since ComputeCells can depend on other ComputeCells, the BFS/DFS from the input cell should find all downstream compute cells.

Let me trace through:
- a = InputCell(2)
- b = ComputeCell([a], lambda x: x * 2)  -> b._value = 4, a._dependents = [b]
- c = ComputeCell([b], lambda x: x * 3)  -> c._value = 12, b._dependents = [c]
- output = ComputeCell([c], lambda x: x * 8)  -> output._value = 96, c._dependents = [output]

Now a.value = 4:
- a._value = 4
- a._propagate() is called
- _get_affected_cells():
  - stack = [b]
  - pop b, add to all_affected. b._dependents = [c], push c
  - pop c, add to all_affected. c._dependents = [output], push output
  - pop output, add to all_affected. output._dependents = [], nothing to push
  - all_affected = {b, c, output}
  
  Topological sort:
  - in_degree: b: 1 (depends on a, but a is not in cell_set), c: 1 (depends on b, b is in cell_set), output: 1 (depends on c, c is in cell_set)
  
  Wait! b depends on a, but a is NOT in cell_set (it's an InputCell, not a ComputeCell). So b's in_degree should be 0, not 1!

  Let me re-check my code:
  ```python
  for cell in cell_set:
      for inp in cell.inputs:
          if inp in cell_set:
              in_degree[cell] += 1
              adj[inp].append(cell)
  ```
  
  For b: b.inputs = [a]. a is not in cell_set. So in_degree[b] = 0. ✓
  For c: c.inputs = [b]. b is in cell_set. So in_degree[c] = 1, adj[b] = [c].
  For output: output.inputs = [c]. c is in cell_set. So in_degree[output] = 1, adj[c] = [output].
  
  queue starts with [b] (in_degree 0)
  - pop b, result = [b]. adj[b] = [c], in_degree[c] becomes 0, push c
  - pop c, result = [b, c]. adj[c] = [output], in_degree[output] becomes 0, push output
  - pop output, result = [b, c, output]
  
  So the order is [b, c, output]. 

  old_values: {id(b): 4, id(c): 12, id(output): 96}
  
  Recompute:
  - b._recompute(): b._value = 4 * 2 = 8
  - c._recompute(): c._value = 8 * 3 = 24
  - output._recompute(): output._value = 24 * 8 = 192
  
  Check changes:
  - b: 8 != 4 -> fire callbacks
  - c: 24 != 12 -> fire callbacks
  - output: 192 != 96 -> fire callbacks

This looks correct!

Now for the test `test_compute_cells_can_depend_on_other_compute_cells` that expects 96 but gets 32:

If the test is just checking initial values:
- a = InputCell(2)
- b = ComputeCell([a], lambda x: x * 2) -> b.value = 4
- c = ComputeCell([b], lambda x: x * 3) -> c.value = 12
- output = ComputeCell([c], lambda x: x * 8) -> output.value = 96

With my property-based approach, this should work. The issue with my previous code was that `value` was a plain attribute, so setting `a.value = x` didn't trigger propagation.

But wait, in the previous code, `self.value = self._compute_function(...)` in `__init__` would just set the attribute. And reading `inp.value` in the next cell's `__init__` would read the correct value. So the initial computation should be fine.

The issue must be that the test is doing something like:
```python
a.value = 4  # This doesn't trigger propagation in the old code
self.assertEqual(output.value, 192)  # Expected, but gets 96
```

And 32... hmm. Let me think of another scenario:
- a = InputCell(2)
- b = ComputeCell([a], lambda x: x * 2) -> b = 4
- output = ComputeCell([b], lambda x: x * 8) -> output = 32

Test expects 96. If a.value = 3: b should be 6, output should be 48. Not 96.
If a.value = 4: b should be 8, output should be 64. Not 96.
If a.value = 6: b should be 12, output should be 96. Yes!

So the test might be:
```python
a = InputCell(2)
b = ComputeCell([a], lambda x: x * 2)
output = ComputeCell([b], lambda x: x * 8)
self.assertEqual(output.value, 32)  # initial: 2*2*8 = 32
a.value = 6
self.assertEqual(output.value, 96)  # 6*2*8 = 96
```

And in the old code, `a.value = 6` just sets the attribute without propagation, so output stays at 32.

OK so the fix is clear: use a property for `value` in InputCell to trigger propagation.

Now for `test_compute_cells_update_value_when_dependencies_are_changed`:
- Expects 4, gets 2.
- Maybe: a = InputCell(1), b = ComputeCell([a], lambda x: x * 2) -> b = 2, output = ComputeCell([b], lambda x: x * 2) -> output = 4
- a.value = 2: b should be 4, output should be 8. Not 4.
- Or: a = InputCell(1), output = ComputeCell([a], lambda x: x * 2) -> output = 2
- a.value = 2: output should be 4. Gets 2 (no propagation).

Yes! That makes sense. The test sets a.value = 2, expects output to become 4, but gets 2 because no propagation happened.

For `test_callbacks_fire_callbacks`:
- Expects cb1_observer[-1] == 4, but list is empty (callback never called)
- Same issue: no propagation, so no callback.

For `test_callbacks_do_not_report_already_reported_values`:
- Expects cb1_observer[-1] == 3, but list is empty
- Same issue.

For `test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change`:
- Expects cb1_observer[-1] == 10, but list is empty
- Same issue.

For `test_removing_a_callback_multiple_times_doesn't_interfere_with_other_callbacks`:
- `remove_callback` raises ValueError because the callback was already removed
- Fix: check if callback is in list before removing

So the main fixes are:
1. Use a property for `value` in InputCell that triggers propagation
2. Make `remove_callback` handle the case where the callback isn't in the list
3. Use `_value` internally for ComputeCell too (to be safe)

Let me also think about whether ComputeCell needs a property. In the tests, they probably only set `value` on InputCell. But to be safe and consistent, I'll use properties for both.

Actually, wait. If I make ComputeCell.value a property with a setter, and the setter just sets _value, that's fine. But I need to make sure that when I recompute, I'm setting _value directly, not going through the property (or it doesn't matter since the setter just sets _value).

Actually, for ComputeCell, the value is only set internally during recomputation. The tests probably only READ compute cell values, not set them. So I could just use a property getter without a setter for ComputeCell. But to be safe, I'll include both.

Let me finalize the solution.

