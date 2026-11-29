# dominoes (llamacpp)

## Attempt 1: PASS 13/13 

### Answer

Looking at this problem, I need to find a cycle that uses every domino exactly once where adjacent halves match. This is exactly the **Eulerian circuit** problem in a multigraph where:
- Each unique number is a node
- Each domino is an edge
- We need a circuit (cycle) using every edge exactly once

I'll use **Hierholzer's algorithm** to find the circuit, with checks for existence (all even degrees + connectivity).

```python
def can_chain(dominoes):
    if not dominoes:
        return []

    from collections import defaultdict

    graph = defaultdict(list)
    nodes = set()

    for i, (a, b) in enumerate(dominoes):
        graph[a].append((b, i))
        graph[b].append((a, i))
        nodes.add(a)
        nodes.add(b)

    # Check all nodes have even degree (necessary for Eulerian circuit)
    for node in nodes:
        if len(graph[node]) % 2 != 0:
            return None

    # Check connectivity of the graph (only nodes with edges)
    if nodes:
        visited = set()
        stack = [next(iter(nodes))]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            for neighbor, _ in graph[node]:
                if neighbor not in visited:
                    stack.append(neighbor)
        if len(visited) != len(nodes):
            return None

    # Hierholzer's algorithm to find the Eulerian circuit
    used = [False] * len(dominoes)
    ptr = {node: 0 for node in nodes}

    start = next(iter(nodes))
    stack = [start]
    circuit = []

    while stack:
        node = stack[-1]
        advanced = False
        while ptr[node] < len(graph[node]):
            neighbor, edge_idx = graph[node][ptr[node]]
            ptr[node] += 1
            if not used[edge_idx]:
                used[edge_idx] = True
                stack.append(neighbor)
                advanced = True
                break
        if not advanced:
            circuit.append(stack.pop())

    circuit.reverse()

    # Convert node sequence to list of dominoes
    result = []
    for i in range(len(circuit) - 1):
        result.append((circuit[i], circuit[i + 1]))

    return result
```

**How it works:**

1. **Build the graph**: Each domino `(a, b)` creates two directed adjacency entries (since dominoes can be flipped), indexed by their position to handle duplicates.

2. **Validate**: An Eulerian circuit exists only if every node has even degree and the graph is connected. If either fails, return `None`.

3. **Hierholzer's algorithm**: Walk along unused edges. When stuck at a node (no unused edges), backtrack and add to the circuit. The pointer optimization ensures each edge is examined at most twice, giving O(V + E) complexity.

4. **Convert**: The resulting node sequence (e.g., `[1, 2, 3, 1]`) becomes dominoes `[(1,2), (2,3), (3,1)]` where the first and last values match.

### Test output

```
.............
----------------------------------------------------------------------
Ran 13 tests in 0.000s

OK

```

### Reasoning

Let me analyze this problem:

1. We need to find a chain of dominoes where:
   - Each domino is used exactly once (but duplicate stones can exist in the input)
   - Adjacent dominoes match (right side of one equals left side of next)
   - The first number of the first domino equals the last number of the last domino (it's a cycle)

2. Each domino can be flipped (so [1|2] can be used as [2|1])

This is essentially finding an Eulerian circuit in a multigraph where:
- Each unique number is a node
- Each domino is an edge between two nodes
- We need to find a cycle that uses every edge exactly once

Wait, but the problem says "Some test cases may use duplicate stones in a chain solution, assume that multiple Domino sets are being used." This means if there are duplicate dominoes in the input, we need to use each one (they're distinct stones even if they have the same values).

So this is finding an Eulerian circuit in a multigraph.

For an Eulerian circuit to exist:
- The graph must be connected (considering only nodes with edges)
- Every node must have even degree

If these conditions aren't met, we return None (or an empty list? Let me check what makes sense).

Looking at the problem, it says "Compute a way to order..." - if no valid chain exists, we should probably return None or an empty list. Let me think about what the tests expect... I'll return None if no valid chain exists, or an empty list if the input is empty.

Actually, let me reconsider. The problem says the chain should form a cycle (first and last match). This is exactly an Eulerian circuit.

Let me implement this using Hierholzer's algorithm:

1. Build the graph (adjacency list) from dominoes
2. Check if an Eulerian circuit exists (all nodes have even degree, graph is connected)
3. Use Hierholzer's algorithm to find the circuit

Let me think about the implementation:

- Each domino is an edge. We need to track which edges we've used.
- Since there can be duplicate edges, I'll represent edges with indices.

Here's my approach:

```python
def can_chain(dominoes):
    if not dominoes:
        return []
    
    # Build adjacency list with edge indices
    from collections import defaultdict
    
    graph = defaultdict(list)
    nodes = set()
    
    for i, (a, b) in enumerate(dominoes):
        graph[a].append((b, i))
        graph[b].append((a, i))
        nodes.add(a)
        nodes.add(b)
    
    # Check all nodes have even degree
    for node in nodes:
        if len(graph[node]) % 2 != 0:
            return None
    
    # Check connectivity (BFS/DFS from any node)
    if len(nodes) > 0:
        visited = set()
        stack = [list(nodes)[0]]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            for neighbor, _ in graph[node]:
                if neighbor not in visited:
                    stack.append(neighbor)
        
        if len(visited) != len(nodes):
            return None
    
    # Hierholzer's algorithm
    # Use edge indices to track used edges
    used = [False] * len(dominoes)
    
    # Start from any node
    start = list(nodes)[0]
    
    # We need to find the Eulerian circuit
    # Hierholzer's: do a DFS, when we get stuck, backtrack and add to circuit
    
    stack = [start]
    circuit = []
    
    while stack:
        node = stack[-1]
        # Find an unused edge from this node
        found = False
        for i, (neighbor, edge_idx) in enumerate(graph[node]):
            if not used[edge_idx]:
                used[edge_idx] = True
                stack.append(neighbor)
                found = True
                break
        if not found:
            circuit.append(stack.pop())
    
    circuit.reverse()
    
    # Convert circuit to dominoes
    # circuit is a sequence of nodes: n0, n1, n2, ..., n0
    # Dominoes are (n0,n1), (n1,n2), ..., (n_{k-1}, n_k)
    
    # But we need to match the original dominoes (with their orientation)
    # Actually, we just need to return the chain of dominoes
    # Each consecutive pair in the circuit gives us a domino
    
    result = []
    for i in range(len(circuit) - 1):
        result.append((circuit[i], circuit[i+1]))
    
    return result
```

Wait, let me verify: the circuit from Hierholzer's algorithm gives us a sequence of nodes where consecutive nodes are connected by an edge. The circuit should be a cycle (first node = last node). The number of edges in the circuit should equal the number of dominoes.

Let me trace through the example:
- Dominoes: [2|1], [2|3], [1|3]
- Graph: 1: [(2,0), (3,2)], 2: [(1,0), (3,1)], 3: [(2,1), (1,2)]
- All degrees are 2 (even) ✓
- Connected ✓
- Start at 1 (say)
- Stack: [1]
- From 1, take edge 0 to 2: used[0]=True, Stack: [1, 2]
- From 2, take edge 1 to 3: used[1]=True, Stack: [1, 2, 3]
- From 3, take edge 2 to 1: used[2]=True, Stack: [1, 2, 3, 1]
- From 1, no unused edges: circuit=[1], Stack: [1, 2, 3]
- From 3, no unused edges: circuit=[1, 3], Stack: [1, 2]
- From 2, no unused edges: circuit=[1, 3, 2], Stack: [1]
- From 1, no unused edges: circuit=[1, 3, 2, 1], Stack: []
- Reverse: [1, 2, 3, 1]
- Result: [(1,2), (2,3), (3,1)]

That's correct! The first is 1 and the last is 1. ✓

Let me also handle the edge case where dominoes is empty - return [].

What about a single domino like [1|1]? 
- Graph: 1: [(1,0), (1,0)]
- Degree of 1 is 2 (even) ✓
- Start at 1
- Stack: [1]
- From 1, take edge 0 to 1: used[0]=True, Stack: [1, 1]
- From 1, no unused edges (edge 0 is used): circuit=[1], Stack: [1]
- From 1, no unused edges: circuit=[1, 1], Stack: []
- Reverse: [1, 1]
- Result: [(1, 1)]

That's correct!

What about [1|2] alone?
- Graph: 1: [(2,0)], 2: [(1,0)]
- Degree of 1 is 1 (odd) → return None

That's correct since we can't form a cycle with a single non-double domino.

Let me also think about whether the problem expects `None` or something else when no chain is possible. Looking at the problem statement again: "Compute a way to order a given set of dominoes in such a way that they form a correct domino chain". If no such way exists, returning `None` seems appropriate.

Actually, wait. Let me re-read: "the dots on the halves of the stones which don't have a neighbor (the first and last stone) match each other." This confirms it's a cycle.

I think my solution is correct. Let me also make sure the performance is reasonable. The naive approach of scanning the adjacency list for each node could be O(E^2) in the worst case. For the test cases this should be fine.

One optimization: instead of scanning from the beginning each time, I could use a pointer. But for correctness and simplicity, let me keep it as is.

Actually, let me reconsider the performance. For each node in the stack, we scan its adjacency list. In the worst case, we might scan the entire list many times. A better approach would be to use a pointer for each node:

```python
def can_chain(dominoes):
    if not dominoes:
        return []
    
    from collections import defaultdict
    
    graph = defaultdict(list)
    nodes = set()
    
    for i, (a, b) in enumerate(dominoes):
        graph[a].append((b, i))
        graph[b].append((a, i))
        nodes.add(a)
        nodes.add(b)
    
    # Check all nodes have even degree
    for node in nodes:
        if len(graph[node]) % 2 != 0:
            return None
    
    # Check connectivity
    if nodes:
        visited = set()
        stack = [next(iter(nodes))]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            for neighbor, _ in graph[node]:
                if neighbor not in visited:
                    stack.append(neighbor)
        if len(visited) != len(nodes):
            return None
    
    # Hierholzer's algorithm with pointer optimization
    used = [False] * len(dominoes)
    ptr = {node: 0 for node in nodes}
    
    start = next(iter(nodes))
    stack = [start]
    circuit = []
    
    while stack:
        node = stack[-1]
        advanced = False
        while ptr[node] < len(graph[node]):
            neighbor, edge_idx = graph[node][ptr[node]]
            ptr[node] += 1
            if not used[edge_idx]:
                used[edge_idx] = True
                stack.append(neighbor)
                advanced = True
                break
        if not advanced:
            circuit.append(stack.pop())
    
    circuit.reverse()
    
    result = []
    for i in range(len(circuit) - 1):
        result.append((circuit[i], circuit[i+1]))
    
    return result
```

This should be O(V + E) time which is optimal.

Let me double-check with the second example:
- Dominoes: [1|2], [4|1], [2|3]
- Graph: 1: [(2,0), (4,1)], 2: [(1,0), (3,2)], 4: [(1,1)], 3: [(2,2)]
- Degree of 4 is 1 (odd) → return None ✓

Great, this correctly identifies that no valid chain exists.

I'm satisfied with this solution. Let me write the final version.
