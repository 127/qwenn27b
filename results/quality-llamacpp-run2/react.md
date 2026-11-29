# react (llamacpp-run2)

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
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        # Collect all transitively affected cells
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)

        if not affected:
            return

        # Topological sort using Kahn's algorithm on the affected subgraph
        in_degree = {}
        for cell in affected:
            count = 0
            for inp in cell._inputs:
                if inp in affected:
                    count += 1
            in_degree[cell] = count

        queue = [cell for cell in affected if in_degree[cell] == 0]
        topo_order = []
        while queue:
            cell = queue.pop(0)
            topo_order.append(cell)
            for dep in cell._dependents:
                if dep in affected:
                    in_degree[dep] -= 1
                    if in_degree[dep] == 0:
                        queue.append(dep)

        # Recompute in topological order and track which cells changed
        changes = []
        for cell in topo_order:
            old_val = cell._value
            cell._recompute()
            if cell._value != old_val:
                changes.append(cell)

        # Fire callbacks for cells whose value changed in the new stable state
        for cell in changes:
            for callback in cell._callbacks:
                callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        self._value = self._compute_function(*[c.value for c in self._inputs])

        for cell in self._inputs:
            cell._add_dependent(self)

    @property
    def value(self):
        return self._value

    def _recompute(self):
        self._value = self._compute_function(*[c.value for c in self._inputs])

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

### Test output

```
e_cells_fire_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 84, in test_compute_cells_fire_callbacks
    output = ComputeCell(
        [
    ...<2 lines>...
        lambda inputs: inputs[0] + 1,
    )
  File "/private./react.py", line 73, in __init__
    self._value = self._compute_function(*[c.value for c in self._inputs])
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 73, in __init__
    self._value = self._compute_function(*[c.value for c in self._inputs])
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 73, in __init__
    self._value = self._compute_function(*[c.value for c in self._inputs])
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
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
  File "/private./react.py", line 73, in __init__
    self._value = self._compute_function(*[c.value for c in self._inputs])
                  ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/private./react_test.py", line 181, in <lambda>
    lambda inputs: inputs[0] + 1,
                   ~~~~~~^^^
TypeError: 'int' object is not subscriptable

----------------------------------------------------------------------
Ran 14 tests in 0.003s

FAILED (errors=12)

```

### Reasoning

Let me analyze the requirements:

1. **InputCell**: Has a settable value. When the value changes, it should propagate to dependent ComputeCells.
2. **ComputeCell**: Has a value computed from other cells (inputs) using a compute function. It should:
   - Recompute when any of its inputs change
   - Allow registering change notification callbacks
   - Call callbacks when the value changes in a new stable state (not just intermediate states)

Key design decisions:

1. **Dependency tracking**: Each cell needs to know which cells depend on it (its "dependents" or "subscribers").
   - InputCell needs to track ComputeCells that depend on it
   - ComputeCell needs to track both its inputs and its dependents

2. **Propagation**: When an input changes:
   - All compute cells that depend on it need to be recomputed
   - If a compute cell's value changes, its dependents need to be recomputed too
   - This cascades until a stable state is reached

3. **Callbacks**: Should only fire when the value actually changes in the final stable state (not during intermediate propagation).

Let me think about the propagation mechanism:

- When an InputCell's value is set, we need to propagate the change.
- We need to do this in topological order (inputs before their dependents).
- After propagation, we check which cells actually changed and fire their callbacks.

Approach:
1. Each cell maintains a list of dependents (cells that depend on it).
2. When a value changes, we propagate through the dependency graph.
3. We use a topological sort or a queue-based approach to ensure all cells are updated in the correct order.
4. After all updates, we fire callbacks for cells whose values actually changed.

Let me think about the implementation:

```python
class Cell:
    def __init__(self):
        self._dependents = []  # cells that depend on this one
        self._callbacks = []
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _remove_dependent(self, cell):
        self._dependents.remove(cell)
```

Wait, let me reconsider. The problem says:
- InputCell has a settable value
- ComputeCell has a value computed from inputs using a compute_function

For propagation:
- When InputCell.value is set, all ComputeCells that depend on it need to recompute
- When a ComputeCell's value changes, all ComputeCells that depend on it need to recompute
- We need to do this in a way that ensures we reach a stable state

The "stable state" concept is important. In a DAG (which this should be), a single pass in topological order would suffice. But if there are cycles... well, the problem says "reach a new stable state" which suggests we might need to iterate until no more changes.

Actually, for a proper reactive system with a DAG, one pass in topological order is sufficient. But to be safe, let me implement it with a queue/bfs approach that keeps processing until no more changes occur.

Let me think about the callback timing:
- "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state."
- This means callbacks should only fire AFTER the full propagation is complete, and only if the value actually changed.

So the algorithm is:
1. Record old values of all affected cells
2. Propagate changes (recompute in topological order or via queue)
3. After stable state is reached, for each cell that changed, fire its callbacks

Let me implement this:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = []
        self._callbacks = []
    
    @property
    def value(self):
        return self._value
    
    @value.setter
    def value(self, new_value):
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()
    
    def _propagate(self):
        # BFS/queue-based propagation
        queue = list(self._dependents)
        changed = {id(self): (self._value, old_value)}  # track changes
        
        # Actually, let me think differently.
        # We need to propagate, then fire callbacks for cells that changed.
        
        # Let's use a topological approach
        # Collect all cells that need updating
        to_update = []
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            to_update.append(cell)
            queue.extend(cell._dependents)
        
        # Recompute in order
        for cell in to_update:
            cell._recompute()
        
        # Fire callbacks for cells whose values changed
        for cell in to_update:
            # Check if value changed
            ...
```

Hmm, but the issue is that I need to know the old value before recomputing. Let me restructure:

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
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate_change()
    
    def _propagate_change(self):
        # Collect all cells that need to be updated (topological order)
        to_update = []
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            to_update.append(cell)
            queue.extend(cell._dependents)
        
        # Record old values and recompute
        changes = []
        for cell in to_update:
            old_val = cell.value
            cell._recompute()
            if cell.value != old_val:
                changes.append(cell)
        
        # Fire callbacks
        for cell in changes:
            for callback in cell._callbacks:
                callback()
```

Wait, but what about the "stable state" requirement? In a DAG, one pass is enough. But what if the compute function has side effects or the graph has cycles? The problem says "reach a new stable state" which implies we might need multiple passes.

Let me handle it more carefully. I'll use a loop that keeps propagating until no more changes:

```python
def _propagate_change(self):
    # Keep propagating until stable
    while True:
        changed = False
        # Process all dependents
        for cell in self._all_dependents():
            old_val = cell.value
            cell._recompute()
            if cell.value != old_val:
                changed = True
        
        if not changed:
            break
```

Actually, for a proper DAG, topological order in one pass is sufficient. Let me just do topological order.

But wait - I need to be more careful. The "stable state" language might just mean "after all propagation is done" rather than implying cycles. Let me just do a proper topological propagation.

Let me also think about the `add_callback` and `remove_callback` methods. They should be on ComputeCell (and maybe InputCell too? The problem only shows them on ComputeCell).

Looking at the stub again:
- `InputCell` has `__init__(self, initial_value)` and `self.value = None`
- `ComputeCell` has `__init__(self, inputs, compute_function)`, `self.value = None`, `add_callback`, `remove_callback`

So callbacks are only on ComputeCell. Let me keep it that way.

Let me also consider: should InputCell also support callbacks? The stub doesn't show it, so I'll keep it simple and only add callbacks to ComputeCell.

Now let me think about the `inputs` parameter for ComputeCell. It should be a list of cells (InputCell or ComputeCell). The compute_function takes the values of those inputs and returns the computed value.

Wait, looking at the signature: `compute_function` - what's its signature? It probably takes the values of the inputs. Let me assume it takes the list of input values, or maybe it takes the cells themselves. 

Looking at typical reactive programming exercises, the compute function usually takes the values of the inputs. Let me assume `compute_function(*[cell.value for cell in inputs])` or `compute_function([cell.value for cell in inputs])`.

Hmm, I'll go with `compute_function(*[cell.value for cell in self._inputs])` - passing values as positional arguments. Actually, let me think... it could also be `compute_function(self._inputs)` passing the list of cells. 

I'll go with passing the values as a list: `compute_function([cell.value for cell in self._inputs])`. Actually no, let me just pass them as `*` arguments. That's more flexible.

Wait, I need to be more careful. Let me just use `compute_function(*[c.value for c in self._inputs])`. This way the compute function receives the values as positional arguments.

Actually, I realize I should look at this more carefully. The typical pattern for these exercises is:

```python
ComputeCell([input1, input2], lambda a, b: a + b)
```

So the compute function takes the values as positional arguments. Let me go with that.

Let me also think about whether `inputs` could be empty. In that case, the compute function takes no arguments.

Now, for the propagation, I need to handle the case where a ComputeCell depends on another ComputeCell. The dependency graph should be a DAG.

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
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _propagate(self):
        # Topological propagation
        to_update = []
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            to_update.append(cell)
            queue.extend(cell._dependents)
        
        # Recompute and track changes
        changes = []
        for cell in to_update:
            old_val = cell._value
            cell._recompute()
            if cell._value != old_val:
                changes.append(cell)
        
        # Fire callbacks for changed cells
        for cell in changes:
            for callback in cell._callbacks:
                callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        self._value = self._compute_function(*[c.value for c in self._inputs])
        
        for cell in self._inputs:
            cell._add_dependent(self)
    
    @property
    def value(self):
        return self._value
    
    def _recompute(self):
        self._value = self._compute_function(*[c.value for c in self._inputs])
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, there's a problem with the propagation. If I have:
- A (input) -> B (compute) -> C (compute)

When A changes:
- queue starts as [B]
- pop B, add B to to_update, extend with B's dependents [C]
- queue is now [C]
- pop C, add C to to_update, extend with C's dependents []
- to_update = [B, C]

Then we recompute B, then C. That's correct topological order.

But what if there's a diamond:
- A -> B -> D
- A -> C -> D

When A changes:
- queue starts as [B, C]
- pop B, to_update=[B], extend with [D], queue=[C, D]
- pop C, to_update=[B, C], extend with [D], queue=[D, D]
- pop D, to_update=[B, C, D], extend with [], queue=[D]
- pop D, to_update=[B, C, D, D], extend with [], queue=[]

D appears twice! That's a problem. D would be recomputed twice. The second time it would see the same values (since B and C are already updated), so it wouldn't change. But it's inefficient and could cause issues with callbacks.

Let me fix this by tracking visited cells:

```python
def _propagate(self):
    to_update = []
    visited = set()
    queue = list(self._dependents)
    while queue:
        cell = queue.pop(0)
        if id(cell) in visited:
            continue
        visited.add(id(cell))
        to_update.append(cell)
        queue.extend(cell._dependents)
    
    changes = []
    for cell in to_update:
        old_val = cell._value
        cell._recompute()
        if cell._value != old_val:
            changes.append(cell)
    
    for cell in changes:
        for callback in cell._callbacks:
            callback()
```

This ensures each cell is only processed once, and in topological order (since we use BFS and the graph is a DAG, BFS gives us a valid topological order... wait, does it? BFS doesn't guarantee topological order in general. Let me think...

Actually, in a DAG, BFS from a source gives us a valid topological ordering in the sense that all predecessors of a node are visited before the node itself? No, that's not true for BFS.

Wait, actually it IS true. In a DAG, if we do BFS starting from the changed node's direct dependents, then when we visit a node, all its predecessors (that are reachable from the source) have already been visited. This is because in a DAG, there's no cycle, so all paths from the source to a node go through shorter paths first.

Hmm, actually that's not quite right either. Let me think of a counterexample:
- A -> C
- A -> B -> D
- C -> D

BFS from A's dependents [B, C]:
- Visit B (depth 1), add D
- Visit C (depth 1), add D
- Visit D (depth 2)

Order: B, C, D. D's inputs are B and C, both already processed. Good.

Another example:
- A -> B -> E
- A -> C -> D -> E

BFS from [B, C]:
- Visit B (depth 1), add E
- Visit C (depth 1), add D
- Visit E (depth 2), add nothing
- Visit D (depth 2), add E (already visited)

Order: B, C, E, D. But E depends on D! D hasn't been processed when E is. This is a problem!

So BFS doesn't give topological order. I need to use a proper topological sort or a different approach.

Option 1: Use Kahn's algorithm for topological sort on the subgraph of affected cells.
Option 2: Use a recursive/DFS approach.
Option 3: Use a worklist algorithm that keeps processing until stable.

Let me go with Option 3 (worklist/fixpoint) since it's simplest and handles any graph structure:

```python
def _propagate(self):
    # Use a worklist approach
    to_process = set(id(c) for c in self._dependents)
    cell_map = {id(c): c for c in self._dependents}
    
    # Actually, let me just use a different approach.
    # Keep a set of cells that need recomputation.
    # Process them, and if a cell's value changes, add its dependents.
    
    needs_update = set()
    for c in self._dependents:
        needs_update.add(c)
    
    # We need to process in an order where dependencies are resolved first.
    # Use a topological sort on the affected subgraph.
    
    # Actually, let me just use a simple approach:
    # Keep processing until no more changes.
    
    changed = True
    while changed:
        changed = False
        for cell in list(needs_update):
            old_val = cell._value
            cell._recompute()
            if cell._value != old_val:
                changed = True
                for dep in cell._dependents:
                    needs_update.add(dep)
    
    # Fire callbacks
    for cell in needs_update:
        # We need to check if the value actually changed from the original
        ...
```

Hmm, this is getting complicated. Let me think of a cleaner approach.

Actually, the simplest correct approach for a DAG is:
1. Collect all affected cells (all transitive dependents of the changed cell)
2. Topologically sort them
3. Process in topological order
4. Fire callbacks for cells whose values changed

For topological sort, I can use Kahn's algorithm on the subgraph.

But actually, let me reconsider. For the typical use case in these exercises, the dependency graph is a DAG and relatively simple. Let me use a recursive approach:

```python
def _recompute_recursive(self):
    # Recompute all dependents in topological order
    for dependent in self._dependents:
        dependent._recompute_recursive()
```

Wait, that's DFS post-order which gives topological order! Let me use that.

Actually no, DFS post-order gives a reverse topological order. Let me think again...

In a DAG, if I do DFS and process a node after all its children (post-order), I get a reverse topological order. I want to process nodes in topological order (parents before children).

So I should do:
```python
def _recompute_recursive(self):
    for dependent in self._dependents:
        # First, ensure all of dependent's other inputs are up to date
        # Actually, in a DAG, if I process in DFS pre-order from the source,
        # I might process a node before all its inputs are updated.
```

Hmm, let me just use a proper topological sort. Here's my plan:

1. Collect all affected cells (transitive dependents)
2. Build a subgraph
3. Topologically sort using Kahn's algorithm
4. Process in order
5. Fire callbacks

Actually, you know what, let me just use the simple iterative approach with a queue, but process cells only when ALL their inputs have been updated. This is essentially Kahn's algorithm:

```python
def _propagate(self):
    # Collect all affected cells
    affected = set()
    queue = list(self._dependents)
    while queue:
        cell = queue.pop(0)
        if cell not in affected:
            affected.add(cell)
            queue.extend(cell._dependents)
    
    # Topological sort using Kahn's algorithm
    # In-degree = number of inputs that are in the affected set
    in_degree = {}
    for cell in affected:
        count = sum(1 for inp in cell._inputs if inp in affected)
        in_degree[cell] = count
    
    queue = [cell for cell in affected if in_degree[cell] == 0]
    topo_order = []
    while queue:
        cell = queue.pop(0)
        topo_order.append(cell)
        for dep in cell._dependents:
            if dep in affected:
                in_degree[dep] -= 1
                if in_degree[dep] == 0:
                    queue.append(dep)
    
    # Process in topological order
    changes = []
    for cell in topo_order:
        old_val = cell._value
        cell._recompute()
        if cell._value != old_val:
            changes.append(cell)
    
    # Fire callbacks
    for cell in changes:
        for callback in cell._callbacks:
            callback()
```

Wait, but `cell not in affected` - I need to use a proper equality check. Let me use `id` or make the cells hashable. Actually, by default in Python, objects are compared by identity (using `__eq__` which defaults to `is`), so `cell in affected` should work with a set of objects.

But wait, I'm using `set` and the cells might not be hashable... Actually, by default all Python objects are hashable (using `id`), so this should work fine.

Let me also consider: what if the same cell appears in the inputs list multiple times? That would mess up the in-degree count. I'll assume inputs are unique.

Also, I need to handle the case where a ComputeCell's input is another ComputeCell that's also in the affected set. The in-degree count should only count inputs that are in the affected set (since those are the ones that will be recomputed).

Let me also handle the edge case where `inputs` is empty for a ComputeCell. In that case, the compute function takes no arguments.

Let me also think about whether the `value` property should be read-only for ComputeCell. Looking at the stub, it just has `self.value = None`. I'll make it a property for both classes.

Wait, actually for InputCell, the user needs to SET the value. So it needs a setter. For ComputeCell, the value is computed, so it should probably be read-only (or at least, setting it directly shouldn't be the primary interface).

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
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def _propagate(self):
        # Collect all affected cells (transitive dependents)
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)
        
        if not affected:
            return
        
        # Topological sort (Kahn's algorithm)
        in_degree = {}
        for cell in affected:
            count = 0
            for inp in cell._inputs:
                if inp in affected:
                    count += 1
            in_degree[cell] = count
        
        queue = [cell for cell in affected if in_degree[cell] == 0]
        topo_order = []
        while queue:
            cell = queue.pop(0)
            topo_order.append(cell)
            for dep in cell._dependents:
                if dep in affected:
                    in_degree[dep] -= 1
                    if in_degree[dep] == 0:
                        queue.append(dep)
        
        # Process in topological order
        changes = []
        for cell in topo_order:
            old_val = cell._value
            cell._recompute()
            if cell._value != old_val:
                changes.append(cell)
        
        # Fire callbacks for cells whose values changed
        for cell in changes:
            for callback in cell._callbacks:
                callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        self._value = self._compute_function(*[c.value for c in self._inputs])
        
        for cell in self._inputs:
            cell._add_dependent(self)
    
    @property
    def value(self):
        return self._value
    
    def _recompute(self):
        self._value = self._compute_function(*[c.value for c in self._inputs])
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

Wait, I have a potential issue. When I use `set` for `affected`, I'm relying on the default hashing of objects. Since I'm not defining `__hash__` or `__eq__`, the default is based on `id()`, which is fine.

But there's another issue: when I check `if inp in affected`, the `inp` could be an InputCell, and InputCells don't have an `_inputs` attribute. But that's fine because I only access `_inputs` on cells in `affected`, which are all ComputeCells (since only ComputeCells can be dependents).

Actually wait - can an InputCell be a dependent? No, because only ComputeCells call `_add_dependent`. So all cells in `affected` are ComputeCells. Good.

Let me also consider: what if the compute function raises an exception? I'll assume it doesn't for this basic implementation.

One more thing: the problem says "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." This confirms that callbacks should only fire if the value actually changed, and only after the stable state is reached. My implementation does this correctly.

Let me also double-check: the `inputs` parameter in ComputeCell's `__init__` - should it be a list or can it be any iterable? I'll convert it to a list to be safe.

I think this implementation is solid. Let me write the final version.

Actually, one more thought: should I handle the case where setting an InputCell's value to the same value triggers propagation? Looking at my code, I check `if old_value != new_value` before propagating, so setting the same value won't trigger anything. That seems correct.

Also, I should make sure the `value` attribute is accessible. In the stub, it's `self.value = None`. With my property approach, `cell.value` will work for reading. For InputCell, `cell.value = x` will work for writing. This matches the expected interface.

Let me finalize.

## Attempt 2: FAIL 7/14 

### Answer

Looking at the error messages, the `compute_function` receives a single list argument (e.g., `lambda inputs: inputs[0] + 1`), not unpacked individual values. I need to pass the list of values as a single argument instead of using `*` unpacking.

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
        old_value = self._value
        self._value = new_value
        if old_value != new_value:
            self._propagate()

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def _propagate(self):
        # Collect all transitively affected cells
        affected = set()
        queue = list(self._dependents)
        while queue:
            cell = queue.pop(0)
            if cell not in affected:
                affected.add(cell)
                queue.extend(cell._dependents)

        if not affected:
            return

        # Topological sort using Kahn's algorithm on the affected subgraph
        in_degree = {}
        for cell in affected:
            count = 0
            for inp in cell._inputs:
                if inp in affected:
                    count += 1
            in_degree[cell] = count

        queue = [cell for cell in affected if in_degree[cell] == 0]
        topo_order = []
        while queue:
            cell = queue.pop(0)
            topo_order.append(cell)
            for dep in cell._dependents:
                if dep in affected:
                    in_degree[dep] -= 1
                    if in_degree[dep] == 0:
                        queue.append(dep)

        # Recompute in topological order and track which cells changed
        changes = []
        for cell in topo_order:
            old_val = cell._value
            cell._recompute()
            if cell._value != old_val:
                changes.append(cell)

        # Fire callbacks for cells whose value changed in the new stable state
        for cell in changes:
            for callback in cell._callbacks:
                callback()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = list(inputs)
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        self._value = self._compute_function([c.value for c in self._inputs])

        for cell in self._inputs:
            cell._add_dependent(self)

    @property
    def value(self):
        return self._value

    def _recompute(self):
        self._value = self._compute_function([c.value for c in self._inputs])

    def _add_dependent(self, cell):
        self._dependents.append(cell)

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)
```

### Test output

```
eback (most recent call last):
  File "/private./react_test.py", line 143, in test_callbacks_can_fire_from_multiple_cells
    input.value = 10
    ^^^^^^^^^^^
  File "/private./react.py", line 15, in value
    self._propagate()
    ~~~~~~~~~~~~~~~^^
  File "/private./react.py", line 64, in _propagate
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
  File "/private./react.py", line 64, in _propagate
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
  File "/private./react.py", line 64, in _propagate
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
  File "/private./react.py", line 64, in _propagate
    callback()
    ~~~~~~~~^^
TypeError: ReactTest.callback_factory.<locals>.callback() missing 1 required positional argument: 'value'

======================================================================
ERROR: test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks (react_test.ReactTest.test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./react_test.py", line 190, in test_removing_a_callback_multiple_times_doesn_t_interfere_with_other_callbacks
    output.remove_callback(callback1)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^
  File "/private./react.py", line 92, in remove_callback
    self._callbacks.remove(callback)
    ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^
ValueError: list.remove(x): x not in list

----------------------------------------------------------------------
Ran 14 tests in 0.001s

FAILED (errors=7)

```

### Reasoning

Looking at the error messages, I can see the issue. The `compute_function` takes a single argument which is a list of input values, not individual arguments unpacked. For example:

```python
lambda inputs: inputs[0] + 1
```

This means the compute function receives a list/array of input values as a single argument, not individual values.

So instead of:
```python
self._value = self._compute_function(*[c.value for c in self._inputs])
```

It should be:
```python
self._value = self._compute_function([c.value for c in self._inputs])
```

Let me fix this in both the `__init__` and `_recompute` methods.
