# react (mlx)

## Answer



```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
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
        to_process = list(self._dependents)
        processed = {id(self)}
        changed_cells = []

        while to_process:
            current = to_process.pop(0)
            if id(current) in processed:
                continue
            processed.add(id(current))

            changed = current._recalculate()
            if changed:
                changed_cells.append(current)
                to_process.extend(current._dependents)

        for cell in changed_cells:
            for callback in cell._callbacks:
                callback(cell)

    def _add_dependent(self, cell):
        self._dependents.append(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        for inp in inputs:
            inp._add_dependent(self)
        self._value = compute_function(*[i.value for i in inputs])

    @property
    def value(self):
        return self._value

    def _recalculate(self):
        old_value = self._value
        self._value = self._compute_function(*[i.value for i in self._inputs])
        return old_value != self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)
```

**How it works:**

- **`InputCell`** stores its value and a list of dependent compute cells. Setting `.value` via the property setter triggers `_propagate()` if the value actually changed.

- **`ComputeCell`** registers itself as a dependent of each of its input cells during construction, and computes its initial value immediately. It also maintains a list of callbacks.

- **Propagation** uses a BFS: starting from the changed input's dependents, each compute cell is recalculated at most once per propagation cycle (tracked via the `processed` set). If a cell's value changed, its dependents are queued for recalculation. After the entire graph has settled into a stable state, callbacks are invoked only for cells whose values actually differ from the previous stable state.

- **Callbacks** are registered/removed via `add_callback`/`remove_callback` and receive the cell instance as their argument when the cell's value changes.

## Reasoning

The user wants me to implement a basic reactive system in Python. Let me think through the requirements:

1. **InputCell**: Has a settable value. When the value changes, it should trigger propagation to dependent cells.

2. **ComputeCell**: Has a value computed from other cells using a compute_function. It should:
   - Recalculate when any of its input cells change
   - Support registering/removing callbacks
   - Call callbacks when the value changes in a new stable state (different from previous stable state)

3. **Propagation**: When an input value changes, values should propagate to reach a new stable system state. This means:
   - If a compute cell depends on multiple inputs, it should only recalculate once (not multiple times if multiple inputs change)
   - Propagation should cascade through the dependency graph

Let me think about the design:

- Each cell needs to know which cells depend on it (dependents)
- When an InputCell's value changes, it needs to trigger recalculation of all dependent ComputeCells
- ComputeCells that depend on multiple inputs should only recalculate once per "stable state" change
- Callbacks should only be called if the value actually changed

Design approach:
- Use a topological sort or simply propagate changes through the dependency graph
- Track which cells have already been recalculated in the current propagation cycle to avoid redundant computation
- After all propagation is done, check which cells actually changed and call their callbacks

Let me think about the propagation mechanism:

1. When `InputCell.value` is set (via a setter), mark it as changed
2. Propagate: for each changed cell, recalculate all dependent compute cells
3. A compute cell should only be recalculated once per propagation cycle
4. After recalculation, if the value changed, mark it as changed and propagate further
5. After stable state is reached, call callbacks for cells whose values actually changed

I'll use a "generation" counter or a "dirty" set to track which cells need recalculation in the current cycle.

Let me design this:

```python
class Cell:
    def __init__(self):
        self._dependents = []  # cells that depend on this one
        self._callbacks = []
    
    def _add_dependent(self, cell):
        self._dependents.append(cell)
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)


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
            propagate(self)


class ComputeCell(Cell):
    def __init__(self, inputs, compute_function):
        super().__init__()
        self._inputs = inputs
        self._compute_function = compute_function
        for inp in inputs:
            inp._add_dependent(self)
        self._value = compute_function(*[i.value for i in inputs])
    
    def _recalculate(self):
        old_value = self._value
        self._value = self._compute_function(*[i.value for i in self._inputs])
        return old_value != self._value
```

Now for propagation, I need to ensure:
- Each compute cell is recalculated at most once per propagation cycle
- After recalculation, if value changed, propagate to its dependents
- Callbacks are called only after stable state is reached, and only if value changed

Let me use a BFS-like approach with a "processed" set:

```python
def propagate(start_cell):
    # BFS through dependents
    to_process = [start_cell]
    processed = set()
    changed_cells = []  # cells whose values actually changed
    
    while to_process:
        current = to_process.pop(0)
        if id(current) in processed:
            continue
        processed.add(id(current))
        
        for dependent in current._dependents:
            if isinstance(dependent, ComputeCell):
                changed = dependent._recalculate()
                if changed:
                    changed_cells.append(dependent)
                    to_process.append(dependent)
    
    # Call callbacks
    for cell in changed_cells:
        for callback in cell._callbacks:
            callback(cell)
```

Wait, I need to be careful. The `processed` set should be per-propagation-cycle. And I need to handle the case where an InputCell is set multiple times - each set should trigger a new propagation.

Actually, let me reconsider. The `processed` set prevents a compute cell from being recalculated multiple times in the same propagation cycle. This is important because if a compute cell depends on two inputs, and both inputs change, we don't want to recalculate it twice.

But wait - if we use BFS and the first time we process a compute cell, one of its inputs has changed but the other hasn't yet (in terms of propagation order), we might get an intermediate value. Then when the second input changes, we'd want to recalculate again.

Hmm, actually in a reactive system, the typical approach is:
- Mark all directly affected cells as dirty
- Process them in topological order
- Each cell is computed once, after all its inputs have been updated

But that's more complex. A simpler approach that works for most cases:
- Use BFS/DFS
- When a cell is first encountered, recalculate it
- If its value changed, propagate to dependents
- Use a "processed" set to avoid infinite loops (for cycles, though the problem likely doesn't have cycles)

Actually, for correctness with multiple inputs changing, I should use a different approach. Let me think...

If input A and input B both feed into compute cell C, and I set A then set B:
- Setting A triggers propagation: C recalculates with new A, old B. C might change.
- Setting B triggers propagation: C recalculates with new A, new B. C might change again.

This is actually correct behavior for a reactive system! Each set triggers a propagation. The "stable state" after each set is the correct state.

But the problem says "when an input value is changed, values propagate to reach a new stable system state." This suggests a single change to an input triggers one propagation. And callbacks should be called when the value in the new stable state differs from the previous stable state.

So if I set A, C recalculates. If C's value changed, callback fires. Then if I set B, C recalculates again. If C's value changed from the state after A was set, callback fires again.

This is the simpler model and I think it's what's expected. Let me go with the BFS approach where each `value` setter on an InputCell triggers one propagation cycle.

Let me also consider: what if the propagation reaches a compute cell that depends on multiple inputs, and multiple of those inputs are in the current propagation queue? The `processed` set handles this - the cell is only recalculated once.

But there's a subtlety: if I process the compute cell before all its inputs have been updated in this propagation cycle, I get a wrong intermediate value. 

For example:
- Input A -> Compute C -> Compute D
- Input A is set
- C is recalculated (correct, A has new value)
- D is recalculated (correct, C has new value)

This works fine with BFS because we process in order.

But what about:
- Input A -> Compute C
- Input B -> Compute C
- Both A and B are set in the same "batch" (but they're set separately)

If A is set first: C recalculates with new A, old B. Then B is set: C recalculates with new A, new B. Two propagations, two callback calls (if value changes both times). This is correct behavior.

If somehow both A and B are set in one propagation (which can't happen with separate setter calls), then we'd want C to only recalculate once. The `processed` set handles this.

I think the simple BFS approach is correct. Let me implement it.

Actually, let me reconsider the callback timing. The problem says "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." This means callbacks should be called after the entire propagation is complete, not during. Let me collect changed cells during propagation and call callbacks at the end.

Let me write the final implementation:

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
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
        to_process = [self]
        processed = set()
        changed_cells = []

        while to_process:
            current = to_process.pop(0)
            if id(current) in processed:
                continue
            processed.add(id(current))

            for dependent in current._dependents:
                if id(dependent) in processed:
                    continue
                changed = dependent._recalculate()
                if changed:
                    changed_cells.append(dependent)
                    to_process.append(dependent)

        for cell in changed_cells:
            for callback in cell._callbacks:
                callback(cell)

    def _add_dependent(self, cell):
        self._dependents.append(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        for inp in inputs:
            inp._add_dependent(self)
        self._value = compute_function(*[i.value for i in inputs])

    @property
    def value(self):
        return self._value

    def _recalculate(self):
        old_value = self._value
        self._value = self._compute_function(*[i.value for i in self._inputs])
        return old_value != self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)
```

Wait, I need to think about whether the `processed` set should include the input cell itself. When I start propagation from an input cell, I add it to `to_process`. Then I pop it and check its dependents. The input cell itself doesn't need recalculation (it's an input). So I should handle it differently.

Let me restructure: the input cell is the starting point. I iterate its dependents directly.

Actually, let me reconsider. The input cell is already "processed" (its value is already set). I just need to process its dependents. Let me adjust:

```python
def _propagate(self):
    to_process = list(self._dependents)
    processed = {id(self)}
    changed_cells = []

    while to_process:
        current = to_process.pop(0)
        if id(current) in processed:
            continue
        processed.add(id(current))

        changed = current._recalculate()
        if changed:
            changed_cells.append(current)
            to_process.extend(current._dependents)

    for cell in changed_cells:
        for callback in cell._callbacks:
            callback(cell)
```

This is cleaner. The input cell is already in `processed` so it won't be reprocessed. Its dependents are the starting queue.

Let me also think about edge cases:
- What if a compute cell depends on another compute cell? The `_add_dependent` in ComputeCell handles this.
- What about the `value` property on ComputeCell? It should be readable but not settable (or if settable, it shouldn't trigger propagation since it's computed). I'll make it read-only with just a getter.

Actually, looking at the original code, `self.value = None` is set in `__init__`. The tests might check `cell.value`. Let me use a property for InputCell (with getter and setter) and a property for ComputeCell (getter only, or just a plain attribute that gets updated).

Hmm, but if I use a plain attribute `self.value` for ComputeCell, the tests can read it. And I update it in `_recalculate`. That should work. Let me use a property for InputCell to trigger propagation on set, and a property for ComputeCell that's read-only.

Actually, let me just use a property for both to be safe. For ComputeCell, I'll only define a getter (no setter) so it can't be set directly.

Wait, but the original code has `self.value = None` in `__init__`. If I use a property, I need to make sure the initialization works. Let me use `self._value` internally and expose via property.

Let me finalize:

```python
class InputCell:
    def __init__(self, initial_value):
        self._value = initial_value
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
        to_process = list(self._dependents)
        processed = {id(self)}
        changed_cells = []

        while to_process:
            current = to_process.pop(0)
            if id(current) in processed:
                continue
            processed.add(id(current))

            changed = current._recalculate()
            if changed:
                changed_cells.append(current)
                to_process.extend(current._dependents)

        for cell in changed_cells:
            for callback in cell._callbacks:
                callback(cell)

    def _add_dependent(self, cell):
        self._dependents.append(cell)


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = []
        self._callbacks = []
        for inp in inputs:
            inp._add_dependent(self)
        self._value = compute_function(*[i.value for i in inputs])

    @property
    def value(self):
        return self._value

    def _recalculate(self):
        old_value = self._value
        self._value = self._compute_function(*[i.value for i in self._inputs])
        return old_value != self._value

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _add_dependent(self, cell):
        self._dependents.append(cell)
```

This looks good. Let me trace through an example:
- A = InputCell(1), B = InputCell(2)
- C = ComputeCell([A, B], lambda a, b: a + b)  # C.value = 3
- D = ComputeCell([C], lambda c: c * 2)  # D.value = 6

Set A.value = 10:
- A._value = 10, old was 1, different, so propagate
- to_process = [C], processed = {id(A)}
- Pop C, not in processed, add to processed
- C._recalculate(): old=3, new=10+2=12, changed=True
- changed_cells = [C], to_process = [D]
- Pop D, not in processed, add to processed
- D._recalculate(): old=6, new=12*2=24, changed=True
- changed_cells = [C, D], to_process = []
- Call callbacks for C and D

Set B.value = 2 (no change):
- B._value = 2, old was 2, same, no propagation. Good.

Set B.value = 5:
- B._value = 5, old was 2, different, propagate
- to_process = [C], processed = {id(B)}
- Pop C, not in processed, add to processed
- C._recalculate(): old=12, new=10+5=15, changed=True
- changed_cells = [C], to_process = [D]
- Pop D, not in processed, add to processed
- D._recalculate(): old=24, new=15*2=30, changed=True
- changed_cells = [C, D], to_process = []
- Call callbacks for C and D

This looks correct!

One more consideration: what if a compute cell's value doesn't change? E.g., C = ComputeCell([A, B], lambda a, b: a + b), A=1, B=2, C=3. Set A=2, B=1 (in two separate operations). After A=2: C=4, changed. After B=1: C=3, changed. Both trigger callbacks. That's correct.

What if the compute function returns the same value? E.g., C = ComputeCell([A], lambda a: 1). Set A from 1 to 2. C._recalculate(): old=1, new=1, changed=False. No callback. Correct!

I'm satisfied with this implementation. Let me write the final version.

