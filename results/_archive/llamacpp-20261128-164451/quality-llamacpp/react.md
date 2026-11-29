# react (llamacpp)

## Answer

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = set()

    def set_value(self, new_value):
        self.value = new_value
        self._propagate()

    def _propagate(self):
        original_values = {}
        queue = [self]

        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if dependent not in original_values:
                    original_values[dependent] = dependent.value
                dependent._recompute()
                if dependent.value != original_values[dependent]:
                    queue.append(dependent)

        for cell, orig in original_values.items():
            if cell.value != orig:
                for cb in cell._callbacks:
                    cb()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = set()
        self._callbacks = []

        for cell in inputs:
            cell._dependents.add(self)

        self.value = compute_function(*[c.value for c in inputs])

    def add_callback(self, callback):
        self._callbacks.append(callback)

    def remove_callback(self, callback):
        self._callbacks.remove(callback)

    def _recompute(self):
        self.value = self._compute_function(*[c.value for c in self._inputs])
```

**How it works:**

1. **Dependency tracking:** Each cell maintains a `_dependents` set. When a `ComputeCell` is created, it registers itself as a dependent of each of its input cells.

2. **Propagation (`_propagate`):** When an `InputCell`'s value is set, a BFS traversal walks the dependency graph. For each dependent `ComputeCell` encountered, it:
   - Records the cell's value the first time it's seen (the "previous stable state" value).
   - Recomputes the cell using its current inputs.
   - If the recomputed value differs from the original, enqueues the cell so its own dependents will also be updated.

3. **Callbacks:** After the queue is fully drained (i.e., the system has reached a new stable state), callbacks are invoked only for cells whose final value differs from their value at the start of propagation. This correctly handles cases where intermediate recomputations might temporarily change a value but the final stable value ends up the same as before.

4. **Diamond dependencies:** A cell may be enqueued multiple times (e.g., when two parents both changed). Each recompute uses the latest values of all inputs, so the final value is always correct regardless of processing order.

## Reasoning

Let me think through this reactive system design:

1. **InputCell**: Has a settable value. When the value changes, it needs to trigger recomputation of dependent cells.

2. **ComputeCell**: Has a value computed from other cells using a compute_function. It needs to:
   - Recompute when any of its input cells change
   - Propagate changes to cells that depend on it
   - Support callbacks that are called when the value changes in a new stable state

Key design decisions:

- **Dependency tracking**: Each ComputeCell needs to know which cells it depends on (its inputs), and each cell needs to know which cells depend on it (its dependents/reverse dependencies).

- **Propagation strategy**: When an input changes, we need to recompute all affected compute cells in the right order (topological order). We need to handle the case where a compute cell's value doesn't actually change - in that case, we don't need to propagate further.

- **Stable state**: We need to propagate until no more values change. This means we should propagate in topological order, and only propagate further if the value actually changed.

- **Callbacks**: Called only when the value in the new stable state has changed from the previous stable state. So we should collect callbacks to fire, and only fire them if the value actually changed.

Let me think about the propagation algorithm:

1. When an InputCell's value is set, mark it as "dirty"
2. Propagate: for each dependent cell, recompute its value. If it changed, mark its dependents as dirty too.
3. After all propagation is done, fire callbacks for cells whose values actually changed.

Actually, let me think more carefully. The propagation should be:
- Start with the changed cell
- BFS/DFS through dependents
- For each compute cell reached, recompute its value
- If the value changed, continue propagating to its dependents
- If the value didn't change, stop propagating through that cell

For callbacks: we should only call them once at the end, and only if the value changed from the previous stable state.

Let me think about the data structures:

- Each cell (Input or Compute) has a `dependents` set - cells that depend on it
- Each ComputeCell has `inputs` - the cells it depends on
- Each ComputeCell has `callbacks` - list/set of callbacks

Algorithm for propagation when an input changes:
1. Set the input's value
2. Use a queue/stack starting with the input cell
3. For each cell in the queue, recompute (if it's a ComputeCell)
4. If the value changed, add its dependents to the queue
5. Track which cells had value changes
6. After propagation, fire callbacks for cells that changed

Wait, I need to be more careful. Let me re-read the requirements:

"Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state."

So callbacks are called after the system reaches a new stable state, and only for cells whose values actually changed.

Let me design this:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = set()  # ComputeCells that depend on this
    
    def set_value(self, new_value):
        self.value = new_value
        # Propagate changes
        self._propagate()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = set()
        self._callbacks = []
        
        # Register as dependent of all inputs
        for cell in inputs:
            cell._dependents.add(self)
        
        # Compute initial value
        self.value = compute_function(*[c.value for c in inputs])
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _recompute(self):
        old_value = self.value
        self.value = self._compute_function(*[c.value for c in self._inputs])
        return self.value != old_value
```

Now for propagation, I need a way to do this from any cell. Let me think about where to put the propagation logic.

Actually, let me make it so that when an InputCell's value is set, it triggers propagation. The propagation goes through the dependency graph.

```python
def _propagate(self):
    """Propagate changes from this cell through the dependency graph."""
    changed = {self}  # cells that have changed
    queue = [self]
    
    while queue:
        cell = queue.pop(0)
        for dependent in cell._dependents:
            if dependent._recompute():
                changed.add(dependent)
                queue.append(dependent)
    
    # Fire callbacks for changed compute cells
    for cell in changed:
        if isinstance(cell, ComputeCell):
            for callback in cell._callbacks:
                callback()
```

Wait, but what if a compute cell depends on two inputs, and both change? We might recompute it twice. That's fine - the first recompute might give a new value, the second might give the same value. But we need to be careful about the queue.

Actually, let me think about this differently. If input A changes, and compute cell C depends on A and B:
- A changes → C is in the queue
- C is recomputed (using A's new value and B's old value) → maybe changes
- B changes → C is in the queue again
- C is recomputed (using A's new value and B's new value) → maybe changes

But wait, in a single `set_value` call, only one input changes at a time. So the propagation from one input change should be complete before the next input change happens.

Hmm, but what if we have:
- Input A, Input B
- Compute C = A + B
- Compute D = C * 2

If A changes from 1 to 2:
- C goes from 3 to 4 (changed)
- D goes from 6 to 8 (changed)
- Fire callbacks for C and D

That seems right.

But what about:
- Input A, Input B
- Compute C = A + B
- Input A changes from 1 to 2, then back to 1 in the same "batch"?

No, each `set_value` is a separate operation. So we don't need to worry about that.

Let me also consider: what if a compute cell's value doesn't change after recomputation? Then we shouldn't propagate further, and we shouldn't fire its callbacks.

Let me also think about whether we need to handle the case where a compute cell is in the queue multiple times. If input A and input B both feed into C, and A changes first:
- A changes → C recomputed → C changes → propagate to C's dependents
- Then B changes → C recomputed → C might change or not

But since each set_value is a separate call, this is handled correctly.

Actually wait - what if we have a diamond dependency:
- Input A
- Compute B = A + 1
- Compute C = A + 2
- Compute D = B + C

When A changes:
- B is recomputed, changes
- C is recomputed, changes
- D is recomputed (from B's new value), changes
- D is recomputed again (from C's new value)? 

No wait, D depends on B and C. When we process B's change, D is added to the queue. When we process C's change, D is added to the queue again. So D would be recomputed twice. The first time uses B's new value but C's old value. The second time uses both new values.

Hmm, that's a problem. Let me think...

Actually, if we use a BFS approach where we process level by level, this would be fine. But with a simple queue, we might process D before C has been recomputed.

Let me trace through:
- Queue: [A]
- Pop A, recompute dependents: B and C
  - B: recompute, value changes. Add B to queue.
  - C: recompute, value changes. Add C to queue.
- Queue: [B, C]
- Pop B, recompute dependents: D
  - D: recompute using B's new value and C's old value. Value might change. Add D to queue.
- Queue: [C, D]
- Pop C, recompute dependents: D
  - D: recompute using B's new value and C's new value. Value might change. Add D to queue.
- Queue: [D, D]
- Pop D, no dependents.
- Pop D, no dependents.

So D gets recomputed twice. The first recomputation might give a wrong intermediate value. But since we only fire callbacks at the end based on the final value vs the original value, this should be okay as long as we track the original value.

Wait, but what if D's value after the first recompute is the same as the original, but after the second recompute it's different? Then we'd miss the callback.

Let me reconsider. I should track the value at the start of propagation and compare at the end.

Actually, let me think about this more carefully. The issue is:
- Original: A=1, B=2, C=3, D=5
- A changes to 2
- B recomputes to 3 (changed)
- C recomputes to 4 (changed)
- D recomputes (B=3, C=3) → 6 (changed from 5)
- D recomputes (B=3, C=4) → 7 (changed from 6)

Final: D=7, which is different from original 5. Callback should fire.

But in my algorithm, when D is first recomputed to 6, it's "changed" (from 5). Then when D is recomputed to 7, it's "changed" (from 6). So D would be in the `changed` set. That's correct.

But what about this case:
- Original: A=1, B=2, C=3, D=5
- A changes to 3
- B recomputes to 4 (changed)
- C recomputes to 5 (changed)
- D recomputes (B=4, C=3) → 7 (changed from 5)
- D recomputes (B=4, C=5) → 9 (changed from 7)

Final: D=9, different from 5. Callback fires. Correct.

What about:
- Original: A=1, B=2, C=3, D=5
- A changes to 2
- B recomputes to 3 (changed)
- C recomputes to 4 (changed)
- D recomputes (B=3, C=3) → 6 (changed from 5)
- D recomputes (B=3, C=4) → 7 (changed from 6)

Final: D=7, different from 5. Callback fires. Correct.

What about a case where intermediate value is same as original:
- D = B * C / 3 (just for example)
- Original: B=3, C=3, D=3
- B changes to 6, C changes to 6
- D recomputes (B=6, C=3) → 6 (changed from 3)
- D recomputes (B=6, C=6) → 12 (changed from 6)

Still works because we track changes.

What about:
- D = B - C
- Original: B=3, C=3, D=0
- B changes to 5, C changes to 5
- D recomputes (B=5, C=3) → 2 (changed from 0)
- D recomputes (B=5, C=5) → 0 (changed from 2, but same as original!)

In this case, D's final value (0) is the same as its original value (0). Should the callback fire? The requirement says "when the cell's value in a new stable state has changed from the previous stable state." So NO, the callback should NOT fire.

In my algorithm, D would be in the `changed` set because it changed during propagation. But its final value is the same as the original. So I need to compare the final value with the value at the start of propagation.

Let me revise: I'll save the old value before propagation, and at the end, only fire callbacks if the current value differs from the saved old value.

```python
def _propagate(self):
    # Save old values
    old_values = {}
    queue = [self]
    visited_in_propagation = set()
    
    while queue:
        cell = queue.pop(0)
        for dependent in cell._dependents:
            old_values[dependent] = dependent.value  # Save before recompute
            dependent._recompute()
            if dependent.value != old_values[dependent]:
                # Value changed, propagate further
                for d in dependent._dependents:
                    if d not in visited_in_propagation:
                        queue.append(d)
                        visited_in_propagation.add(d)
    
    # Fire callbacks
    for cell, old_val in old_values.items():
        if cell.value != old_val:
            for callback in cell._callbacks:
                callback()
```

Hmm wait, this is getting complicated. Let me think of a cleaner approach.

Actually, I think the simplest correct approach is:

1. Save the old value of every cell that might be affected.
2. Propagate changes (recompute in some order).
3. After all propagation, compare final values to old values and fire callbacks.

But how do I know which cells to save old values for? I could just save for all cells in the graph, but that's expensive. Alternatively, I can save old values as I discover cells during propagation.

Let me try a different approach:

```python
def _propagate(self):
    changed_cells = []
    queue = [self]
    processed = set()
    
    while queue:
        cell = queue.pop(0)
        if cell in processed:
            continue
        processed.add(cell)
        
        for dependent in cell._dependents:
            old_value = dependent.value
            dependent._recompute()
            if dependent.value != old_value:
                changed_cells.append(dependent)
                queue.append(dependent)
    
    # Fire callbacks for cells whose value actually changed
    for cell in changed_cells:
        # But wait, we need to check if the FINAL value is different from the ORIGINAL value
        pass
```

The problem is that a cell might be recomputed multiple times. Let me track the original value separately.

```python
def _propagate(self):
    original_values = {}
    queue = [self]
    
    while queue:
        cell = queue.pop(0)
        for dependent in cell._dependents:
            if dependent not in original_values:
                original_values[dependent] = dependent.value
            dependent._recompute()
            if dependent.value != original_values[dependent]:
                # This is a simplification - we propagate if value differs from original
                # But actually we should propagate if value changed from last computation
                pass
```

Hmm, let me think about this differently. The key insight is:

- We need to propagate a change to a dependent if the dependent's inputs have changed.
- We don't need to propagate if the dependent's value hasn't changed (because its dependents won't be affected).

But the problem with the diamond case is that we might recompute a cell before all its inputs have been updated.

One clean solution: process in topological order. But that's complex.

Another solution: just use a worklist algorithm where we keep recomputing until nothing changes (fixed point). But that could be expensive.

Actually, for the diamond case, let me reconsider. If I use a simple BFS:

Queue starts with the changed input.
- Pop input, for each dependent compute cell, recompute it.
  - If it changed, add to queue.
- Continue until queue is empty.

The issue is that in the diamond case, D might be added to the queue before C is processed. So D gets recomputed with B's new value but C's old value. Then when C is processed, D gets recomputed again with both new values.

This is actually fine! The final state will be correct because D will be recomputed with the latest values of all its inputs. The only issue is efficiency (extra recomputations), not correctness.

For callbacks, I need to compare the final value with the value before propagation started. So let me save the original value when I first encounter a cell.

Let me write the final solution:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = set()
    
    def set_value(self, new_value):
        self.value = new_value
        self._propagate()

    def _propagate(self):
        original_values = {}
        queue = [self]
        
        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if dependent not in original_values:
                    original_values[dependent] = dependent.value
                dependent._recompute()
                if dependent.value != original_values[dependent]:
                    queue.append(dependent)
        
        for cell, orig in original_values.items():
            if cell.value != orig:
                for cb in cell._callbacks:
                    cb()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = set()
        self._callbacks = []
        
        for cell in inputs:
            cell._dependents.add(self)
        
        self.value = compute_function(*[c.value for c in inputs])
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _recompute(self):
        self.value = self._compute_function(*[c.value for c in self._inputs])
```

Wait, there's a problem with the propagation. If D is added to the queue, and then C is also added to the queue, D might be processed before C. When D is processed, it recomputes with B's new value and C's old value. Then C is processed, and C's dependents (including D) are recomputed again.

But in my code, when C is processed, I check `if dependent not in original_values` - D is already in original_values, so I don't update it. Then I recompute D. If D's new value != original_values[D], I add D to the queue again.

Let me trace through the diamond example:
- A changes from 1 to 2
- B = A + 1, C = A + 2, D = B + C
- Original: A=1, B=2, C=3, D=5

Propagation:
- queue = [A]
- Pop A, dependents = {B, C}
  - B: original_values[B] = 2, recompute → B = 3. 3 != 2, add B to queue.
  - C: original_values[C] = 3, recompute → C = 4. 4 != 3, add C to queue.
- queue = [B, C]
- Pop B, dependents = {D}
  - D: original_values[D] = 5, recompute → D = 3 + 3 = 6. 6 != 5, add D to queue.
- queue = [C, D]
- Pop C, dependents = {D}
  - D: already in original_values (5), recompute → D = 3 + 4 = 7. 7 != 5, add D to queue.
- queue = [D, D]
- Pop D, dependents = {} (nothing)
- Pop D, dependents = {} (nothing)

Final: D = 7, original was 5. Callback fires. Correct!

Now the case where final value equals original:
- D = B - C
- Original: A=1, B=2, C=1, D=1 (where B=A+1, C=A, D=B-C)

Wait let me make a better example:
- A=1, B=A+1=2, C=A+3=4, D=B+C=6
- A changes to 3
- B=4, C=6, D should be 10

- queue = [A]
- Pop A: B: orig=2, recompute→4, 4≠2, add B. C: orig=4, recompute→6, 6≠4, add C.
- queue = [B, C]
- Pop B: D: orig=6, recompute→4+4=8, 8≠6, add D.
- queue = [C, D]
- Pop C: D: orig=6, recompute→4+6=10, 10≠6, add D.
- queue = [D, D]
- Pop D: no dependents.
- Pop D: no dependents.

Final: D=10, orig=6. Callback fires. Correct.

Now the tricky case:
- D = B - C
- A=1, B=A+1=2, C=A=1, D=B-C=1
- A changes to 3
- B=4, C=3, D should be 1

- queue = [A]
- Pop A: B: orig=2, recompute→4, 4≠2, add B. C: orig=1, recompute→3, 3≠1, add C.
- queue = [B, C]
- Pop B: D: orig=1, recompute→4-1=3, 3≠1, add D.
- queue = [C, D]
- Pop C: D: orig=1, recompute→4-3=1, 1==1, don't add D.
- queue = [D]
- Pop D: no dependents.

Final: D=1, orig=1. Callback does NOT fire. Correct!

But wait, D was added to the queue and processed. When D is popped, it has no dependents so nothing happens. But D was in the queue with value 3 at one point, then got recomputed to 1. The final value is 1 which equals original. So no callback. 

But there's a subtle issue: D was added to the queue when its value was 3 (different from original 1). Then when C is processed, D is recomputed to 1. D is in the queue but when it's processed, it just propagates to its dependents (which is nothing in this case). If D had dependents, they would be recomputed using D's current value (1), which is correct.

Actually wait, I see a potential issue. When D is in the queue and gets popped, I iterate over D's dependents and recompute them. But D's value at that point is 1 (the final correct value). So its dependents would be recomputed correctly. Good.

But what if D's value was 3 when it was added to the queue, and then before D is popped, something else changes D's value? In this algorithm, only the propagation from the initial change modifies values, so that's fine.

I think the algorithm is correct. Let me also handle the edge case where a cell appears in the queue multiple times - that's fine, we just recompute it again (which is a no-op if nothing changed).

Actually, I realize there might be an issue with the `if dependent.value != original_values[dependent]` check for adding to queue. Consider:

- A=1, B=A=1, C=A+2=3, D=B+C=4
- A changes to 2
- B should be 2, C should be 4, D should be 6

- queue = [A]
- Pop A: B: orig=1, recompute→2, 2≠1, add B. C: orig=3, recompute→4, 4≠3, add C.
- queue = [B, C]
- Pop B: D: orig=4, recompute→2+3=5, 5≠4, add D.
- queue = [C, D]
- Pop C: D: orig=4, recompute→2+4=6, 6≠4, add D.
- queue = [D, D]
- Pop D: no dependents.
- Pop D: no dependents.

Final: D=6, orig=4. Correct.

Another edge case - what if the value goes back to original during propagation?
- A=1, B=A=1, D=B*0=0
- A changes to 2
- B=2, D=0

- queue = [A]
- Pop A: B: orig=1, recompute→2, 2≠1, add B.
- queue = [B]
- Pop B: D: orig=0, recompute→2*0=0, 0==0, don't add D.
- queue = []

Final: D=0, orig=0. No callback. Correct!

I'm satisfied the algorithm is correct. Let me also make sure the `set_value` method works properly. Looking at the original code, `InputCell` has `self.value = None` in `__init__`. I'll set it to `initial_value`.

Let me also consider: should `set_value` trigger propagation even if the value doesn't change? I think it's safer to always propagate, but we could optimize by checking. Let me just always propagate - the algorithm will handle it correctly (no cells will actually change, so no callbacks will fire).

Actually, let me add a check: if the new value equals the old value, don't propagate. This is an optimization.

Wait, but what if someone sets the same value? The requirement says "when an input value is changed". So if the value doesn't change, we don't need to propagate. Let me add that check.

Hmm, but actually it might be safer to always propagate in case there's some edge case I'm not thinking of. Let me just always propagate.

Let me finalize the code:

```python
class InputCell:
    def __init__(self, initial_value):
        self.value = initial_value
        self._dependents = set()
    
    def set_value(self, new_value):
        self.value = new_value
        self._propagate()
    
    def _propagate(self):
        original_values = {}
        queue = [self]
        
        while queue:
            cell = queue.pop(0)
            for dependent in cell._dependents:
                if dependent not in original_values:
                    original_values[dependent] = dependent.value
                dependent._recompute()
                if dependent.value != original_values[dependent]:
                    queue.append(dependent)
        
        for cell, orig in original_values.items():
            if cell.value != orig:
                for cb in cell._callbacks:
                    cb()


class ComputeCell:
    def __init__(self, inputs, compute_function):
        self._inputs = inputs
        self._compute_function = compute_function
        self._dependents = set()
        self._callbacks = []
        
        for cell in inputs:
            cell._dependents.add(self)
        
        self.value = compute_function(*[c.value for c in inputs])
    
    def add_callback(self, callback):
        self._callbacks.append(callback)
    
    def remove_callback(self, callback):
        self._callbacks.remove(callback)
    
    def _recompute(self):
        self.value = self._compute_function(*[c.value for c in self._inputs])
```

Wait, I need to double-check: the problem says "Call a cell's callbacks when the cell's value in a new stable state has changed from the previous stable state." This confirms that callbacks should only fire if the final value differs from the initial value.

I think my solution is correct. Let me also consider thread safety - the problem doesn't mention threads, so I'll skip that.

One more thing: the `remove_callback` method. If a callback is not in the list, should it raise an error? I'll use `list.remove` which raises ValueError if not found. That seems reasonable.

Actually, let me reconsider whether to use a list or set for callbacks. If someone adds the same callback twice, should it be called twice? I'll use a list to preserve order and allow duplicates.

I think this solution is complete and correct. Let me write the final version.
