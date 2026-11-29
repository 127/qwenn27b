# react (mlx-run3)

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
            _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function(*self._inputs)
        self._dependents = []
        self._callbacks = []

        for cell in self._inputs:
            cell._dependents.append(self)

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)


def _propagate(source):
    # Collect all affected compute cells via BFS through the dependency graph
    affected = []
    visited = set()
    queue = list(source._dependents)

    while queue:
        cell = queue.pop(0)
        if id(cell) not in visited:
            visited.add(id(cell))
            affected.append(cell)
            queue.extend(cell._dependents)

    if not affected:
        return

    # Save the current (previous stable state) values
    old_values = {id(cell): cell._value for cell in affected}

    # Topological sort using Kahn's algorithm on the affected subgraph
    in_degree = {id(cell): 0 for cell in affected}
    for cell in affected:
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] += 1

    queue = [cell for cell in affected if in_degree[id(cell)] == 0]
    topo_order = []
    while queue:
        cell = queue.pop(0)
        topo_order.append(cell)
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] -= 1
                if in_degree[id(dep)] == 0:
                    queue.append(dep)

    # Recompute all affected cells in topological order
    for cell in topo_order:
        cell._value = cell._compute_function(*cell._inputs)

    # Fire callbacks only for cells whose value actually changed
    for cell in affected:
        if cell._value != old_values[id(cell)]:
            for callback in cell._callbacks:
                callback(cell)
```

### Test output

```
utCell' object is not subscriptable

======================================================================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 84, in test_compute_cells_fire_callbacks
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 21, in __init__
    self._value = compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 21, in __init__
    self._value = compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 21, in __init__
    self._value = compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 21, in __init__
    self._value = compute_function(*self._inputs)
                  ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 181, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'InputCell' object is not subscriptable

----------------------------------------------------------------------
Ran 14 tests in 0.002s

FAILED (errors=12)

```

### Reasoning

Let me design a reactive system with InputCell and ComputeCell.

Key requirements:
1. InputCell: has a settable value, when changed, triggers propagation
2. ComputeCell: computes value from other cells using a function, propagates changes
3. When input changes, values propagate to reach a new stable state
4. Compute cells have callbacks that are called when the cell's value changes between stable states

Design:
- InputCell needs to notify dependent ComputeCells when its value changes
- ComputeCell needs to know which cells it depends on (inputs)
- When a value changes, we need to propagate to all dependent cells
- We need to track "stable state" - only fire callbacks when the value actually changes from the previous stable state

Let me think about the propagation mechanism:
- When an InputCell's value is set, it needs to notify all ComputeCells that depend on it
- A ComputeCell, when notified, recomputes its value
- If the ComputeCell's value changes, it notifies its own dependent ComputeCells
- We need to avoid infinite loops and ensure we reach a stable state

For the "stable state" concept:
- We need to track the value at the last stable state
- When propagation completes, we compare current values to the last stable state values
- Only fire callbacks if the value actually changed

Let me think about the propagation more carefully:
- We need a topological sort or a worklist approach
- When an input changes, we add it to a worklist
- We process the worklist: recompute each cell, if it changed, add its dependents
- We need to handle the case where a cell might be in the worklist multiple times

Actually, let me think about this differently. The key insight is:
1. When an input value changes, we need to propagate changes
2. A compute cell's value is determined by its inputs
3. We need to recompute in the right order (topological order)

For the propagation:
- Maintain a dependency graph: each cell knows which cells depend on it (dependents)
- When a cell's value changes, schedule its dependents for recomputation
- Use a worklist/queue approach
- Track which cells have changed in this propagation cycle

For callbacks:
- Before propagation, save the current values (stable state)
- After propagation, compare new values to old values
- Fire callbacks for cells whose values changed

Let me think about the structure:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []  # ComputeCells that depend on this
    
    def set_value(self, new_value):
        # Change value and propagate
        self.value = new_value
        # Propagate to dependents
        propagate(self)
```

Wait, but the existing signature just has `__init__` with `initial_value` and `self.value = None`. The tests will likely set `cell.value = new_value` or call some method. Let me think about what the tests might look like.

Looking at the existing code:
- `InputCell.__init__(self, initial_value)` - sets `self.value = None` (should probably set to initial_value)
- `ComputeCell.__init__(self, inputs, compute_function)` - sets `self.value = None`
- `ComputeCell.add_callback(self, callback)` 
- `ComputeCell.remove_callback(self, callback)`

The tests probably:
1. Create InputCells with initial values
2. Create ComputeCells with inputs and compute functions
3. Set input values (probably via `cell.value = new_value` or `cell.set_value(new_value)`)
4. Check that compute cells have updated values
5. Check that callbacks are called

Since the existing code has `self.value = None` in `__init__`, I think the tests might set `self.value` directly. But that won't trigger propagation unless we use a property.

Let me use a property for `value` in InputCell to trigger propagation when set.

Actually, let me reconsider. The problem says "cells with settable values". This suggests we set the value. Let me use a property setter.

For ComputeCell, the value is computed, so it shouldn't be directly settable. But we need to read it.

Let me design:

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
            _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._value = compute_function(*inputs)  # or compute_function(inputs)?
        self._dependents = []
        self._callbacks = []
        
        # Register as dependent of each input
        for cell in inputs:
            cell._dependents.append(self)
    
    @property
    def value(self):
        return self._value
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, the compute_function - what's its signature? It takes inputs. Let me assume it's `compute_function(*inputs)` or `compute_function(inputs)`. Looking at typical reactive programming exercises, it's usually `compute_function(*inputs)` where inputs is a list of cells.

Actually, let me reconsider. The inputs are cells, and the compute function probably takes the cells' values or the cells themselves. Let me assume it takes the cells: `compute_function(*inputs)` where each input is a cell, and the function accesses `.value` on them.

Now for propagation:

```python
def _propagate(source_cell):
    # We need to recompute all affected cells in topological order
    # Use a worklist approach
    
    # First, save the current stable state
    # Then propagate
    # Then fire callbacks for changed cells
    
    # Worklist: cells that need recomputation
    to_recompute = []
    to_recompute.append(source_cell)
    
    # Actually, we need to be more careful. Let me think...
    
    # When an input changes, all compute cells that depend on it need recomputation
    # When a compute cell changes, all compute cells that depend on it need recomputation
    
    # We need to process in topological order to ensure correctness
    
    # Approach: use a set of cells to recompute, process in order
    # A cell can be recomputed when all its inputs have been processed
    
    # Simpler approach: just keep a worklist, and when we recompute a cell,
    # if its value changed, add its dependents to the worklist
    
    # But we need to handle the case where multiple inputs change - we should
    # only recompute once after all inputs have been updated
    
    # Let me use a different approach:
    # 1. Collect all cells that might be affected
    # 2. Sort them topologically
    # 3. Recompute in order
    # 4. Fire callbacks for those that changed
    
    # Actually, the simplest correct approach for a general DAG:
    # Use a worklist. When a cell is added to the worklist, mark it.
    # Process: pop a cell, recompute it. If it changed, add its dependents.
    # The key issue: if a cell has two inputs that both changed, we want to
    # recompute it only once (after both inputs are updated).
    
    # Let me use the approach where we track "dirty" cells and only recompute
    # when all inputs are clean.
    
    pass
```

Hmm, let me think about this more carefully. 

Actually, for a simpler approach that works for most cases:
1. When an input value changes, start propagation
2. Use a worklist (queue) of cells to recompute
3. When processing a cell, recompute its value
4. If the value changed, add all its dependents to the worklist
5. To avoid redundant work, use a set of "pending" cells

But the issue is: if cell C depends on A and B, and both A and B change, we might recompute C twice. That's wasteful but correct. The first recompute might give an intermediate value, and the second gives the final value.

Actually wait - if we process A first, recompute C (using new A, old B), then process B, recompute C again (using new A, new B). The final value is correct. But we might fire callbacks for C based on the intermediate value.

To handle this properly, we should:
1. First, determine all cells that need recomputation (BFS/DFS from the changed cell)
2. Sort them topologically
3. Recompute all of them in topological order
4. Then fire callbacks

OR:
1. Use a worklist but don't fire callbacks during propagation
2. After propagation is complete, compare values to the pre-propagation state
3. Fire callbacks for cells that changed

Let me go with approach 2 - it's simpler and handles the "stable state" requirement.

Actually, let me reconsider the worklist approach:
- Add the source to a queue
- Also add all transitive dependents
- Process in topological order (or just use a set and keep going until stable)

Let me use this approach:
1. Save all current values (the "previous stable state")
2. Do the propagation (recompute cells in a worklist)
3. After propagation, for each compute cell, if its value differs from the saved value, fire callbacks
4. Update the "previous stable state" to the new values

For the worklist, I'll use a simple approach:
- Start with the changed cell
- Use a set to track cells that have been scheduled
- Process: pop a cell, recompute, if changed, schedule dependents

But to ensure topological order, I could:
- Collect all affected cells first (BFS)
- Topologically sort them
- Recompute in order

Let me go with collecting all affected cells and topologically sorting:

```python
def _propagate(source):
    # Collect all affected compute cells
    affected = set()
    queue = [source]
    while queue:
        cell = queue.pop(0)
        for dep in cell._dependents:
            if dep not in affected:
                affected.add(dep)
                queue.append(dep)
    
    # Topological sort
    # ... (Kahn's algorithm or DFS)
    
    # Recompute in topological order
    for cell in topo_order:
        old_value = cell._value
        cell._value = cell._compute_function(*cell._inputs)
        # Don't fire callbacks yet
    
    # Fire callbacks
    for cell in affected:
        if cell._value != old_values[cell]:
            for callback in cell._callbacks:
                callback(cell)
```

Wait, but I need to save old values before recomputing. Let me refine:

```python
def _propagate(source):
    # Save current values of all compute cells
    # Actually, I only need to save values of affected cells
    
    # Collect all affected compute cells
    affected = []
    visited = set()
    queue = list(source._dependents)
    while queue:
        cell = queue.pop(0)
        if id(cell) not in visited:
            visited.add(id(cell))
            affected.append(cell)
            queue.extend(cell._dependents)
    
    # Topological sort of affected cells
    # Build the subgraph
    # ...
    
    # Save old values
    old_values = {id(cell): cell._value for cell in affected}
    
    # Recompute in topological order
    for cell in topo_sorted_affected:
        cell._value = cell._compute_function(*cell._inputs)
    
    # Fire callbacks for cells whose values changed
    for cell in affected:
        if cell._value != old_values[id(cell)]:
            for callback in cell._callbacks:
                callback(cell)
```

For topological sort, I'll use Kahn's algorithm on the affected subgraph.

Actually, let me think about whether I need a full topological sort or if a worklist approach suffices.

The issue with a simple worklist: if C depends on A and B, and both change, processing A might cause C to be recomputed with new A but old B. Then processing B causes C to be recomputed again. This is correct but potentially wasteful. More importantly, if we fire callbacks during propagation, we might fire them for intermediate values.

Since I'm saving old values and only firing callbacks after all propagation is done, the worklist approach works fine - the final value will be correct regardless of order, as long as we process until no more changes. But actually, we need to process in an order where when we recompute a cell, all its inputs have already been updated. Otherwise we get wrong intermediate values that might not be caught.

Wait no - if we process in any order and keep going until stable, we'll eventually get the right answer. But it could take many iterations. For a DAG (no cycles), a single topological pass suffices.

Let me just do a proper topological sort. For the affected subgraph:

```python
def _topo_sort(cells, dependents_map):
    # cells: set of affected cells
    # dependents_map: for each cell, its dependents (within the affected set)
    
    in_degree = {id(c): 0 for c in cells}
    for c in cells:
        for dep in c._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] += 1
    
    queue = [c for c in cells if in_degree[id(c)] == 0]
    result = []
    while queue:
        c = queue.pop(0)
        result.append(c)
        for dep in c._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] -= 1
                if in_degree[id(dep)] == 0:
                    queue.append(dep)
    
    return result
```

Hmm, this is getting complex. Let me simplify.

Actually, for the inputs of a ComputeCell, they can be either InputCells or other ComputeCells. The `_dependents` list on each cell contains the ComputeCells that depend on it.

Let me restructure:

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []  # list of ComputeCells
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        self._value = new_value
        _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function(*self._inputs)
        self._dependents = []
        self._callbacks = []
        
        for cell in self._inputs:
            cell._dependents.append(self)
    
    @property
    def value(self):
        return self._value
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, but the problem says `self.value = None` in the original. The tests might check `cell.value` initially. Let me make sure the initial value is set correctly.

For InputCell: `self.value = initial_value` (via the property, but we need to set it without triggering propagation on init)
For ComputeCell: `self.value = compute_function(*inputs)` (computed on init)

I'll set `self._value` directly in `__init__` to avoid triggering propagation.

Now, one issue: when we set `self._value` in `__init__` of InputCell, we don't want to trigger propagation. So I'll set `self._value` directly (bypassing the property) in `__init__`.

Let me also consider: what if the compute function takes the cells themselves (and accesses .value)? That's the most common pattern. `compute_function(*inputs)` where inputs are cell objects.

Let me also handle the edge case where setting a value to the same value shouldn't trigger propagation (or should it? The problem says "when an input value is changed" - so only when it actually changes).

Actually, re-reading: "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." So we only fire callbacks if the value actually changed. But we should still propagate even if the input value is the same? No, I think we should only propagate when the value actually changes.

Let me write the full solution:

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
            _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function(*self._inputs)
        self._dependents = []
        self._callbacks = []
        
        for cell in self._inputs:
            cell._dependents.append(self)
    
    @property
    def value(self):
        return self._value
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)


def _propagate(source):
    # Collect all affected compute cells (BFS through dependents)
    affected = []
    visited = set()
    queue = list(source._dependents)
    
    while queue:
        cell = queue.pop(0)
        if id(cell) not in visited:
            visited.add(id(cell))
            affected.append(cell)
            queue.extend(cell._dependents)
    
    if not affected:
        return
    
    # Save old values
    old_values = {id(cell): cell._value for cell in affected}
    
    # Topological sort
    # Build in-degree for affected cells
    in_degree = {id(cell): 0 for cell in affected}
    for cell in affected:
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] += 1
    
    # Kahn's algorithm
    queue = [cell for cell in affected if in_degree[id(cell)] == 0]
    topo_order = []
    while queue:
        cell = queue.pop(0)
        topo_order.append(cell)
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] -= 1
                if in_degree[id(dep)] == 0:
                    queue.append(dep)
    
    # Recompute in topological order
    for cell in topo_order:
        cell._value = cell._compute_function(*cell._inputs)
    
    # Fire callbacks for cells whose values changed
    for cell in affected:
        if cell._value != old_values[id(cell)]:
            for callback in cell._callbacks:
                callback(cell)
```

Wait, I need to think about whether the callback receives the cell as an argument or not. The problem says "Call a cell's callbacks when the cell's value..." - I'll pass the cell to the callback.

Let me also think about edge cases:
- What if a ComputeCell's inputs include another ComputeCell? The `_dependents` on the input cell would include this ComputeCell.
- What about diamond dependencies? A -> B, A -> C, B -> D, C -> D. If A changes, we need to recompute B and C before D. The topological sort handles this.

I think this solution is correct. Let me also make sure the `value` property works for reading in ComputeCell.

One more thing: the problem says the initial `self.value = None`. But I'm using `self._value` internally. The property `value` will return `self._value`. In `__init__`, I set `self._value` directly. This should be fine.

Let me also consider: should I handle the case where `new_value == self._value` in the setter? I'll skip propagation if the value hasn't changed. This is a reasonable optimization and matches the "when an input value is changed" language.

Actually wait - what if the value is the same but we still need to propagate? No, if the value is the same, no dependent cells will change, so no propagation needed.

Let me finalize the solution. I'll also make sure to handle the `inputs` parameter correctly - it could be a list of cells.

One more consideration: the compute_function. What's its signature? I'll assume it takes the input cells as arguments: `compute_function(cell1, cell2, ...)` and the function accesses `.value` on them. This is the most natural pattern.

Let me write the final solution.


## Attempt 2: FAIL 7/14 

### Answer



Looking at the error, the compute function receives a single list of input values (not unpacked arguments). The test uses `lambda inputs: inputs[0] + 1` where `inputs` is a list. I need to call `compute_function([cell.value for cell in self._inputs])` instead of `compute_function(*self._inputs)`.

Also, `remove_callback` should handle being called multiple times safely.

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
            _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function([cell.value for cell in self._inputs])
        self._dependents = []
        self._callbacks = []

        for cell in self._inputs:
            cell._dependents.append(self)

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)


def _propagate(source):
    affected = []
    visited = set()
    queue = list(source._dependents)

    while queue:
        cell = queue.pop(0)
        if id(cell) not in visited:
            visited.add(id(cell))
            affected.append(cell)
            queue.extend(cell._dependents)

    if not affected:
        return

    old_values = {id(cell): cell._value for cell in affected}

    # Topological sort using Kahn's algorithm
    in_degree = {id(cell): 0 for cell in affected}
    for cell in affected:
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] += 1

    queue = [cell for cell in affected if in_degree[id(cell)] == 0]
    topo_order = []
    while queue:
        cell = queue.pop(0)
        topo_order.append(cell)
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] -= 1
                if in_degree[id(dep)] == 0:
                    queue.append(dep)

    # Recompute in topological order
    for cell in topo_order:
        cell._value = cell._compute_function([inp.value for inp in cell._inputs])

    # Fire callbacks only for cells whose value actually changed
    for cell in affected:
        if cell._value != old_values[id(cell)]:
            for callback in cell._callbacks:
                callback(cell)
```

### Test output

```
======================================================
FAIL: test_callbacks_can_be_added_and_removed (react_test.ReactTest.test_callbacks_can_be_added_and_removed)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 164, in test_callbacks_can_be_added_and_removed
    self.assertEqual(cb1_observer[-1], 32)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105bd1310> != 32

======================================================================
FAIL: test_callbacks_can_fire_from_multiple_cells (react_test.ReactTest.test_callbacks_can_fire_from_multiple_cells)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 144, in test_callbacks_can_fire_from_multiple_cells
    self.assertEqual(cb1_observer[-1], 11)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105bd0f50> != 11

======================================================================
FAIL: test_callbacks_do_not_report_already_reported_values (react_test.ReactTest.test_callbacks_do_not_report_already_reported_values)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 119, in test_callbacks_do_not_report_already_reported_values
    self.assertEqual(cb1_observer[-1], 3)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105bd8180> != 3

======================================================================
FAIL: test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change (react_test.ReactTest.test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 229, in test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change
    self.assertEqual(cb1_observer[-1], 10)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105ade3f0> != 10

======================================================================
FAIL: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 94, in test_compute_cells_fire_callbacks
    self.assertEqual(cb1_observer[-1], 4)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105b09850> != 4

======================================================================
FAIL: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 194, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    self.assertEqual(cb2_observer[-1], 3)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^
AssertionError: <react.ComputeCell object at 0x105b64f50> != 3

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (failures=7)

```

### Reasoning

The error is clear: the compute function receives a single argument (the list of input values), not unpacked values. Looking at the test:

```python
lambda inputs: inputs[0] + 1
```

So `compute_function` is called with the list of input values as a single argument, not with `*` unpacking. The function takes one parameter `inputs` which is a list/tuple of the values of the input cells.

So I need to call `compute_function([cell.value for cell in self._inputs])` instead of `compute_function(*self._inputs)`.

Let me also reconsider the propagation logic. When an input cell changes, I need to:
1. Find all affected compute cells
2. Recompute them in topological order
3. Fire callbacks for cells whose values actually changed

Let me also think about the `value` property. The tests likely access `cell.value` directly. Let me make sure that works.

Looking at the test more carefully:
- `lambda inputs: inputs[0] + 1` - takes a single list argument
- `lambda inputs: inputs[0] + inputs[1] * 10` - takes a single list argument

So the compute function signature is `compute_function(values_list)` where `values_list` is a list of the current values of the input cells.

Let me rewrite:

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
            _propagate(self)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._value = compute_function([cell.value for cell in self._inputs])
        self._dependents = []
        self._callbacks = []

        for cell in self._inputs:
            cell._dependents.append(self)

    @property
    def value(self):
        return self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)


def _propagate(source):
    affected = []
    visited = set()
    queue = list(source._dependents)

    while queue:
        cell = queue.pop(0)
        if id(cell) not in visited:
            visited.add(id(cell))
            affected.append(cell)
            queue.extend(cell._dependents)

    if not affected:
        return

    old_values = {id(cell): cell._value for cell in affected}

    # Topological sort
    in_degree = {id(cell): 0 for cell in affected}
    for cell in affected:
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] += 1

    queue = [cell for cell in affected if in_degree[id(cell)] == 0]
    topo_order = []
    while queue:
        cell = queue.pop(0)
        topo_order.append(cell)
        for dep in cell._dependents:
            if id(dep) in in_degree:
                in_degree[id(dep)] -= 1
                if in_degree[id(dep)] == 0:
                    queue.append(dep)

    for cell in topo_order:
        cell._value = cell._compute_function([inp.value for inp in cell._inputs])

    for cell in affected:
        if cell._value != old_values[id(cell)]:
            for callback in cell._callbacks:
                callback(cell)
```

Wait, I need to be careful. The `remove_callback` method - if the callback is removed multiple times, it shouldn't error. Let me check: "test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks". The test name suggests removing a callback multiple times should not interfere. So I should handle the case where the callback is not in the list (already removed).

Let me use a try/except or check if it's in the list first:

```python
def remove_callback(self, callback):
    if callback in self._callbacks:
        self._callbacks.remove(callback)
```

This should handle the "remove multiple times" case gracefully.

Let me finalize the solution.

