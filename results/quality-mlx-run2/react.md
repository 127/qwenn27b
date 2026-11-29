# react (mlx-run2)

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
        if new_value == self._value:
            return
        self._value = new_value
        self._propagate()

    def _propagate(self):
        affected = []
        visited = set()
        queue = [self]

        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if id(dependent) not in visited:
                    visited.add(id(dependent))
                    affected.append(dependent)
                    queue.append(dependent)

        for cell in affected:
            old_value = cell.value
            cell.value = cell.compute_function(*[c.value for c in cell.inputs])
            if cell.value != old_value:
                for callback in list(cell._callbacks):
                    callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.value = compute_function(*[c.value for c in inputs])
        self._callbacks = []
        self._dependents = []

        for cell in inputs:
            cell._dependents.append(self)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

**How it works:**

- **`InputCell`** stores its value internally (`_value`) and exposes it via a property. Setting the value triggers `_propagate()`, which performs a BFS through the reverse dependency graph (via `_dependents` lists) to find all affected `ComputeCell`s, then recomputes them in BFS order (which is topological order for a DAG). If a compute cell's value actually changed, its registered callbacks are fired.

- **`ComputeCell`** registers itself as a dependent of each of its input cells during construction. It stores its `compute_function`, current `value`, a list of `_callbacks`, and a list of `_dependents` (other compute cells that depend on it). The `add_callback`/`remove_callback` methods manage the callback list.

- **Propagation** is level-by-level BFS, ensuring that a cell is only recomputed after all of its inputs have already been updated in the current propagation pass. Callbacks only fire when the value in the new stable state differs from the previous stable state.

### Test output

```
=============================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 84, in test_compute_cells_fire_callbacks
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 42, in __init__
    self.value = compute_function(*[c.value for c in inputs])
                 ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 88, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'int' object is not subscriptable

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
  File "/private./react.py", line 42, in __init__
    self.value = compute_function(*[c.value for c in inputs])
                 ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 42, in __init__
    self.value = compute_function(*[c.value for c in inputs])
                 ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 52, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'int' object is not subscriptable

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
  File "/private./react.py", line 42, in __init__
    self.value = compute_function(*[c.value for c in inputs])
                 ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 181, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'int' object is not subscriptable

----------------------------------------------------------------------
Ran 14 tests in 0.002s

FAILED (errors=12)

```

### Reasoning

Let me design a reactive system with InputCell and ComputeCell.

Key requirements:
1. InputCell: has a settable value, when changed, triggers propagation
2. ComputeCell: has a value computed from other cells via a compute_function, has callbacks that fire when value changes in a new stable state
3. When an input value changes, values propagate to reach a new stable state
4. Callbacks are called only when the cell's value in the new stable state has changed from the previous stable state

Design:
- InputCell: has a `value` attribute. When set, it should trigger recomputation of dependent cells.
- ComputeCell: has `inputs` (list of cells), `compute_function`, `value`, and `callbacks` (list of callback functions).
- We need a way to track dependencies: when an input changes, which compute cells need to be recomputed?

Approach:
- Each ComputeCell depends on its inputs. We need to track reverse dependencies (which compute cells depend on a given cell).
- When an input value changes, we need to propagate the change through the dependency graph.

Let me think about the propagation:
1. When an InputCell's value is set, mark it as "dirty"
2. Find all ComputeCells that depend on it (directly or transitively)
3. Recompute them in topological order
4. For each ComputeCell that was recomputed, if its value changed, call its callbacks

Implementation:
- Each cell (InputCell or ComputeCell) can have a list of "dependents" - ComputeCells that use it as input.
- When an InputCell's value changes, we do a BFS/DFS to find all affected ComputeCells, recompute them in topological order, and fire callbacks for those whose values changed.

Let me think about the topological order:
- If A depends on B and C, and B depends on D, then when D changes: D -> B -> A
- We need to recompute in order: D first, then B, then A

Actually, let me think more carefully. The dependency graph is:
- ComputeCell has `inputs` (cells it depends on)
- We need reverse edges: for each input cell, which compute cells depend on it

When an input changes:
1. Start with the changed cell
2. BFS/DFS through the reverse dependency graph
3. Collect all affected compute cells
4. Topologically sort them (or just do a BFS and recompute in order)

Actually, a simpler approach:
- Maintain a set of "dirty" cells
- When a cell's value changes, mark all its dependents as dirty
- Process dirty cells in topological order
- After recomputing, if the value changed, fire callbacks and mark dependents as dirty

Let me think about topological ordering. Since we're doing BFS from the changed cell, and we process level by level, that should naturally give us topological order (a cell is only processed after all its inputs have been processed).

Wait, but a compute cell might depend on multiple inputs. If input A and input B both change, and compute cell C depends on both A and B, we need to recompute C only after both A and B have been processed.

Better approach:
1. When an input changes, collect all affected compute cells
2. Topologically sort them (based on the dependency graph among compute cells)
3. Recompute in that order
4. Fire callbacks for cells whose values changed

Let me implement this:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []  # ComputeCells that depend on this cell
    
    @value.setter
    def value(self, new_value):
        self._value = new_value
        # Trigger propagation
        self._propagate()
    
    @value getter...
```

Wait, but the original code has `self.value = None` in `__init__`. Let me use a property for InputCell's value to trigger propagation on set.

Actually, let me reconsider. The tests probably set `cell.value = new_value` directly. So I need to make `value` a property for InputCell.

For ComputeCell, the value is computed, so it should probably be a read-only property or just a regular attribute that gets set during propagation.

Let me restructure:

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
    
    def _propagate(self):
        # BFS to find all affected compute cells
        # Recompute in topological order
        # Fire callbacks
        ...
```

Wait, but the original signature is `self.value = None`. If I use a property, the `__init__` would need to use `self._value`. Let me check - the instructions say "Keep the existing names and signatures". The `__init__` signature is `__init__(self, initial_value)` and it sets `self.value = None`. If I make `value` a property, I can still set it in `__init__` but I need to be careful not to trigger propagation during initialization.

Let me use a flag to prevent propagation during initialization.

Actually, let me think about this differently. Let me just use a regular attribute `self.value` and have a separate method or use `__setattr__` to detect changes.

Hmm, but `__setattr__` would be complex. Let me use a property approach with an internal flag.

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
        self._dependents = []
        self._initializing = True
        self.value = initial_value  # This will set _value and skip propagation
        self._initializing = False
```

Wait, that's circular. Let me just:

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
        else:
            self._value = new_value
```

This way, if the value doesn't actually change, we don't propagate. That's cleaner.

For ComputeCell:
```python
class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.value = compute_function(*inputs)  # Wait, or compute_function(inputs)?
        self._callbacks = []
        self._dependents = []
        
        # Register this cell as a dependent of each input
        for cell in inputs:
            cell._dependents.append(self)
```

Wait, what's the signature of compute_function? The problem says "cells with values computed in terms of other cells". The typical signature would be `compute_function(*inputs)` where inputs are the values of the input cells. Let me assume it's `compute_function(*[cell.value for cell in inputs])`.

Actually, looking at typical reactive programming problems, the compute function takes the values of the input cells. So `compute_function(*inputs)` where inputs are the cells, and inside it accesses `.value`. Or it could be `compute_function(*[c.value for c in inputs])`.

Hmm, let me think about what's most natural. The inputs are cells, so the compute function likely takes the cells and accesses their values, OR it takes the values directly. Let me go with taking the values directly: `compute_function(*[cell.value for cell in inputs])`.

Actually wait - I've seen similar problems where the compute function takes the input cells themselves. Let me go with `compute_function(*inputs)` where inputs are the cell objects, and the function accesses `.value`. No, that's less clean.

Let me go with: the compute function is called with the values of the input cells. So `compute_function(*[c.value for c in self.inputs])`.

Hmm, but actually re-reading: "cells with values computed in terms of other cells". This suggests the function computes a value from other cells. The most natural Python interface would be to pass the values. Let me go with that.

Now for propagation:

```python
def _propagate(self):
    # Collect all affected compute cells using BFS
    # Then recompute in topological order
    
    affected = []
    visited = set()
    queue = [self]  # Start with the changed cell
    
    while queue:
        cell = queue.pop(0)
        for dependent in cell._dependents:
            if id(dependent) not in visited:
                visited.add(id(dependent))
                affected.append(dependent)
                queue.append(dependent)
    
    # Topological sort of affected cells
    # ... or just process in BFS order which should be topological
    
    # Recompute
    for cell in affected:
        old_value = cell.value
        cell.value = cell.compute_function(*[c.value for c in cell.inputs])
        if cell.value != old_value:
            for callback in cell._callbacks:
                callback()
```

Wait, BFS order should give topological order in a DAG. If A depends on B, and B depends on C, and C is the changed input, then BFS from C would visit B first, then A. So BFS order is topological order. 

But wait - what if a compute cell depends on two inputs, and only one of them changed? The BFS would still reach the compute cell through the changed input. That's fine - we'd recompute it, and if the other input didn't change, the value might not change, and we wouldn't fire callbacks.

But there's a subtlety: what if a compute cell depends on two inputs, both of which changed? The BFS would still visit it once (because of the visited set). And we'd recompute it once with both new values. That's correct.

Let me also consider: what if the value doesn't change? We still need to check if dependents need to be recomputed. Actually no - if the value doesn't change, dependents won't change either (assuming deterministic functions). So we can skip propagation to dependents.

Wait, but in my BFS approach, I'm collecting ALL affected cells first, then recomputing. If a cell's value doesn't change, its dependents won't change either. So I could optimize by not adding dependents of unchanged cells to the queue. But for correctness, the simpler approach (collect all reachable, recompute all) works fine.

Actually, let me reconsider. The BFS collects all reachable compute cells. Then I recompute them in BFS order. If a cell's value doesn't change, I don't fire its callbacks. Its dependents will still be recomputed (because they're in the `affected` list), but their values also won't change (assuming deterministic), so their callbacks won't fire either. This is correct but potentially inefficient. For a basic implementation, this is fine.

Let me also handle the case where `value` setter is called with the same value - in that case, no propagation needed.

Let me also think about whether `ComputeCell.value` should be a property. The original code has `self.value = None`. I think it's fine to keep it as a regular attribute for ComputeCell since it's only set during initialization and propagation.

Let me write the final implementation:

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
        if new_value == self._value:
            return
        self._value = new_value
        self._propagate()
    
    def _propagate(self):
        # BFS to find all affected compute cells
        affected = []
        visited = set()
        queue = [self]
        
        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if id(dependent) not in visited:
                    visited.add(id(dependent))
                    affected.append(dependent)
                    queue.append(dependent)
        
        # Recompute in BFS (topological) order
        for cell in affected:
            old_value = cell.value
            cell.value = cell.compute_function(*[c.value for c in cell.inputs])
            if cell.value != old_value:
                for callback in cell._callbacks:
                    callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.value = compute_function(*[c.value for c in inputs])
        self._callbacks = []
        self._dependents = []
        
        for cell in inputs:
            cell._dependents.append(self)
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, I need to think about whether the compute function takes cells or values. Let me re-read the problem: "cells with values computed in terms of other cells". 

Looking at the `__init__` signature: `def __init__(self, inputs, compute_function)`. The `inputs` is a list of cells. The `compute_function` is a function. The most natural interpretation is that `compute_function` takes the values of the input cells.

But it could also be that `compute_function` takes the cells themselves. Let me go with values since that's more common in reactive systems.

Actually, I just realized - I should double-check: does the problem say the compute function takes values or cells? It just says "cells with values computed in terms of other cells". I'll go with passing the values: `compute_function(*[c.value for c in inputs])`.

Hmm, but what if the tests pass a function like `lambda a, b: a + b` where a and b are the values? That would work with my approach.

Let me also consider: what if the value is `None` initially? The problem says `self.value = None` in both classes. But for InputCell, we set it to `initial_value`. For ComputeCell, we compute it. So `None` is just the placeholder that gets replaced.

I think my implementation is solid. Let me also consider edge cases:
- What if a ComputeCell depends on another ComputeCell? My BFS handles this correctly.
- What if there are cycles? The problem says "reach a new stable system state" which implies no cycles. I'll assume acyclic.
- What about multiple callbacks? I iterate through all of them.
- What if a callback is removed during propagation? I iterate over a copy... actually, let me not over-engineer this. The problem says "basic reactive system".

One more thing: the `value` setter for InputCell - I check `if new_value == self._value: return`. This prevents unnecessary propagation. But what if the value is a mutable object? For a basic implementation, I'll assume values are immutable (numbers, strings, etc.).

Actually, I realize I should be more careful. Let me not skip propagation if the value is the same, because the problem might test setting the same value and expecting no callback. Actually, if the value is the same, the compute cells won't change, so no callbacks would fire anyway. So the early return is an optimization that's also correct.

Wait, but what if the value is the same but we still want to propagate? No, that doesn't make sense. If the input doesn't change, the outputs don't change.

Let me finalize my implementation. I'm satisfied with it.

One more thought: should I use `list(self._callbacks)` when iterating to avoid issues if a callback modifies the callback list? For a basic implementation, I'll keep it simple but use a list copy to be safe.

Actually, let me just keep it simple. The problem says "basic reactive system".


## Attempt 2: FAIL 7/14 

### Answer



Looking at the errors, the issue is clear: the `compute_function` takes a **single list argument** (e.g., `lambda inputs: inputs[0] + 1`), not unpacked individual values. I also need to ensure proper topological ordering during propagation.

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
        if new_value == self._value:
            return
        self._value = new_value
        self._propagate()

    def _propagate(self):
        # Collect all affected compute cells via BFS
        affected = []
        visited = set()
        queue = [self]

        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if id(dependent) not in visited:
                    visited.add(id(dependent))
                    affected.append(dependent)
                    queue.append(dependent)

        if not affected:
            return

        # Topological sort using Kahn's algorithm
        in_degree = {id(cell): 0 for cell in affected}
        for cell in affected:
            for dep in cell._dependents:
                if id(dep) in in_degree:
                    in_degree[id(dep)] += 1

        topo_order = []
        queue = [cell for cell in affected if in_degree[id(cell)] == 0]

        while queue:
            cell = queue.pop(0)
            topo_order.append(cell)
            for dep in cell._dependents:
                if id(dep) in in_degree:
                    in_degree[id(dep)] -= 1
                    if in_degree[id(dep)] == 0:
                        queue.append(dep)

        # Recompute in topological order and fire callbacks
        for cell in topo_order:
            old_value = cell.value
            cell.value = cell.compute_function([c.value for c in cell.inputs])
            if cell.value != old_value:
                for callback in list(cell._callbacks):
                    callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.value = compute_function([c.value for c in inputs])
        self._callbacks = []
        self._dependents = []

        for cell in inputs:
            cell._dependents.append(self)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)
```

**Key fixes:**
1. Changed `compute_function(*[c.value for c in inputs])` → `compute_function([c.value for c in inputs])` — the function receives a single list argument.
2. Added proper topological sort (Kahn's algorithm) to ensure cells are recomputed in dependency order, so a cell is never computed before all its inputs have been updated.
3. Made `remove_callback` safe against double-removal (checks membership first).

### Test output

```
ine 143, in test_callbacks_can_fire_from_multiple_cells
    input.value = 10
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 59, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_callbacks_do_not_report_already_reported_values (react_test.ReactTest.test_callbacks_do_not_report_already_reported_values)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 118, in test_callbacks_do_not_report_already_reported_values
    input.value = 2
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 59, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change (react_test.ReactTest.test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 228, in test_callbacks_should_only_be_called_once_even_if_multiple_dependencies_change
    input.value = 4
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 59, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_compute_cells_fire_callbacks (react_test.ReactTest.test_compute_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 93, in test_compute_cells_fire_callbacks
    input.value = 3
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 59, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 192, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    input.value = 2
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 59, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (errors=7)

```

### Reasoning

Looking at the error messages, I can see the issue:

1. `lambda inputs: inputs[0] + 1` - The compute function takes a single argument `inputs` (a list), not unpacked individual values.
2. `lambda inputs: inputs[0] + inputs[1] * 10` - Same thing, it takes one argument which is a list of input values.

So the compute function signature is `compute_function(inputs)` where `inputs` is a list of the values of the input cells, not `compute_function(*values)`.

I need to change my code from:
```python
self.value = compute_function(*[c.value for c in inputs])
```
to:
```python
self.value = compute_function([c.value for c in inputs])
```

And similarly in the propagation step:
```python
cell.value = cell.compute_function([c.value for c in cell.inputs])
```

Let me also reconsider the propagation logic. The BFS approach should work, but I need to make sure the topological order is correct. Let me think about this more carefully.

When an input cell changes, I need to propagate to all dependent compute cells. The key insight is that I need to recompute cells in topological order (a cell's inputs must be computed before the cell itself).

A simple BFS from the changed input cell should work because:
- When we visit a compute cell, all of its inputs that are also in the affected set should have already been processed (since BFS processes level by level, and inputs are "closer" to the source than the cell itself).

Wait, actually that's not quite right. BFS processes in order of distance from the source. If cell C depends on cells A and B, and A is at distance 1 while B is at distance 2, then C is at distance 3 (via B) or distance 2 (via A). BFS would process A first (distance 1), then B (distance 2), then C (distance 3). But C depends on both A and B, so C should only be processed after both are done.

Actually, let me think again. If C depends on A and B:
- A is at distance 1 from the source
- B is at distance 2 from the source
- C is at distance 2 (via A) or distance 3 (via B)

In BFS, C would first be discovered via A at distance 2, so it would be processed at level 2. But B is also at level 2. So C might be processed before B is processed, which would be wrong.

Hmm, but wait. Let me reconsider. The dependency graph is a DAG. If C depends on A and B, and the source S changes:
- S → A (distance 1)
- S → B (distance 2) or S → X → B (distance 2)
- A → C (so C is at distance 2 via A)
- B → C (so C is at distance 3 via B)

In BFS, C is first discovered at distance 2 (via A). So C would be processed at level 2. But B is also at level 2. If C is processed before B, C would use B's old value.

So a simple BFS doesn't guarantee topological order in this case. I need a proper topological sort or a different approach.

Actually, let me reconsider. The correct approach is:
1. Collect all affected cells (all compute cells that are transitively reachable from the changed input).
2. Topologically sort them.
3. Recompute in topological order.

Or alternatively, I can use a different propagation strategy:
- Use a queue (worklist) approach where I keep re-evaluating cells until the system reaches a stable state.

Actually, for a proper reactive system, the cleanest approach is:
1. When an input changes, collect all affected compute cells.
2. Topologically sort them.
3. Recompute each in order.
4. Fire callbacks for cells whose values actually changed.

Let me implement topological sort using Kahn's algorithm or DFS.

Actually, let me think about whether a simpler approach works. If I use a queue and process cells, but only recompute a cell once all its inputs have been updated... 

A simpler approach: collect all affected cells, then do a topological sort, then recompute.

Let me implement this:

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
        if new_value == self._value:
            return
        self._value = new_value
        self._propagate()

    def _propagate(self):
        # Collect all affected compute cells
        affected = []
        visited = set()
        queue = [self]
        
        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if id(dependent) not in visited:
                    visited.add(id(dependent))
                    affected.append(dependent)
                    queue.append(dependent)
        
        # Topological sort
        # Build in-degree map for affected cells
        in_degree = {id(cell): 0 for cell in affected}
        for cell in affected:
            for dep in cell._dependents:
                if id(dep) in in_degree:
                    in_degree[id(dep)] += 1
        
        # Kahn's algorithm
        topo_order = []
        queue = [cell for cell in affected if in_degree[id(cell)] == 0]
        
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
            old_value = cell.value
            cell.value = cell.compute_function([c.value for c in cell.inputs])
            if cell.value != old_value:
                for callback in list(cell._callbacks):
                    callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self.inputs = inputs
        self.compute_function = compute_function
        self.value = compute_function([c.value for c in inputs])
        self._callbacks = []
        self._dependents = []

        for cell in inputs:
            cell._dependents.append(self)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, I need to double-check the compute_function signature. From the test:
- `lambda inputs: inputs[0] + 1` - takes one argument which is a list
- `lambda inputs: inputs[0] + inputs[1] * 10` - takes one argument which is a list

So yes, it's `compute_function([c.value for c in inputs])`.

Let me also make sure the `remove_callback` handles the case where the callback is removed multiple times (the test name suggests this: "test_removing_a_callback_multiple_times_doesn't_interfere_with_other_callbacks"). I should use a try/except or check if it exists first.

Actually, looking at the test name more carefully: "removing a callback multiple times doesn't interfere with other callbacks". This means if you remove a callback that's already been removed, it shouldn't crash or affect other callbacks. Let me handle that:

```python
def remove_callback(self, callback):
    if callback in self._callbacks:
        self._callbacks.remove(callback)
```

Let me finalize the solution.

