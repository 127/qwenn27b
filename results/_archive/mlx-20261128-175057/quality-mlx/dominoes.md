# dominoes (mlx)

## Answer



Looking at this problem, I need to find a valid domino chain that forms a loop. This is equivalent to finding an **Eulerian circuit** in an undirected multigraph where:
- Each distinct number is a node
- Each domino `[a|b]` is an edge between nodes `a` and `b`

For an Eulerian circuit to exist: all nodes must have even degree, and the graph must be connected. I'll use **Hierholzer's algorithm** to find the circuit.

```python
def can_chain(dominoes):
    if not dominoes:
        return []

    from collections import defaultdict

    # Build adjacency list (undirected multigraph)
    adj = defaultdict(list)
    nodes = set()
    for a, b in dominoes:
        adj[a].append(b)
        adj[b].append(a)
        nodes.add(a)
        nodes.add(b)

    # Check all nodes have even degree (necessary for Eulerian circuit)
    for node in nodes:
        if len(adj[node]) % 2 != 0:
            return []

    # Check connectivity (only among nodes that have edges)
    start = next(iter(nodes))
    visited = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        for neighbor in adj[node]:
            if neighbor not in visited:
                stack.append(neighbor)

    if len(visited) != len(nodes):
        return []

    # Hierholzer's algorithm to find the Eulerian circuit
    stack = [start]
    circuit = []

    while stack:
        node = stack[-1]
        if adj[node]:
            neighbor = adj[node].pop()
            adj[neighbor].remove(node)
            stack.append(neighbor)
        else:
            circuit.append(stack.pop())

    circuit.reverse()

    # Verify we used all edges
    if len(circuit) != len(dominoes) + 1:
        return []

    # Convert node sequence back to dominoes
    result = []
    for i in range(len(circuit) - 1):
        result.append([circuit[i], circuit[i + 1]])

    return result
```

**How it works:**

1. **Graph construction**: Each domino `(a, b)` adds `b` to `adj[a]` and `a` to `adj[b]`, creating an undirected multigraph.

2. **Eulerian circuit checks**: 
   - All nodes must have even degree (necessary condition)
   - The graph must be connected (BFS/DFS from any node with edges)

3. **Hierholzer's algorithm**: Walk along edges, removing them as we go. When stuck, the current path is a completed cycle. The final circuit is built by splicing cycles together (handled naturally by the stack-based approach).

4. **Conversion**: The resulting node sequence `[n₀, n₁, ..., nₖ]` (where `n₀ == nₖ`) becomes dominoes `[n₀|n₁], [n₁|n₂], ..., [nₖ₋₁|nₖ]`, which automatically satisfies the loop condition since `n₀ == nₖ`.

## Reasoning

Let me think about this problem carefully.

We need to find a chain of dominoes where:
1. All dominoes are used exactly once
2. The chain is "correct" - adjacent dominoes match (the right half of one matches the left half of the next)
3. The chain is a "loop" - the first number equals the last number

This is essentially finding an Eulerian circuit in a multigraph where:
- Each unique number is a node
- Each domino [a|b] is an edge between nodes a and b
- We need to find an Eulerian circuit (a trail that uses every edge exactly once and returns to the starting node)

For an Eulerian circuit to exist:
1. The graph must be connected (considering only nodes with edges)
2. Every node must have even degree

The algorithm:
1. Build the graph from dominoes
2. Check if an Eulerian circuit exists (all nodes have even degree, graph is connected)
3. Use Hierholzer's algorithm to find the Eulerian circuit
4. Convert the circuit back to dominoes (with proper orientation)

Let me think about the implementation:

- Build adjacency list: for each domino (a, b), add b to adj[a] and a to adj[b]
- Check connectivity: BFS/DFS from a node with edges, make sure all nodes with edges are visited
- Check all degrees are even
- Use Hierholzer's algorithm to find the circuit
- Convert the circuit (sequence of nodes) back to dominoes

Wait, but dominoes are undirected edges. The domino [1|2] can be placed as [1|2] or [2|1]. So the graph is undirected.

For Hierholzer's algorithm:
- Start at any node with edges
- Follow edges, removing them as we go
- When we get stuck, we've found a cycle
- Splice cycles together

Let me think about the implementation more carefully:

```python
def can_chain(dominoes):
    if not dominoes:
        return []
    
    # Build graph
    from collections import defaultdict
    adj = defaultdict(list)
    nodes = set()
    for a, b in dominoes:
        adj[a].append(b)
        adj[b].append(a)
        nodes.add(a)
        nodes.add(b)
    
    # Check all degrees are even
    for node in nodes:
        if len(adj[node]) % 2 != 0:
            return []
    
    # Check connectivity
    start = next(iter(nodes))
    visited = set()
    stack = [start]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        for neighbor in adj[node]:
            if neighbor not in visited:
                stack.append(neighbor)
    
    if len(visited) != len(nodes):
        return []
    
    # Hierholzer's algorithm
    # We need to track which edges we've used
    # Since dominoes can be duplicates, we need to track them individually
    
    # Actually, let me use a different approach. I'll track edges by index.
    
    # For Hierholzer's, I'll use the adjacency list but pop edges as I use them.
    # The issue is that dominoes are undirected, so each domino contributes to both adj[a] and adj[b].
    
    # Let me use a different representation. I'll keep a list of available neighbors for each node.
    # When I traverse from a to b, I remove b from adj[a] and a from adj[b].
    
    # But with duplicates, I need to be careful. Let me just use the list and pop.
    
    # Actually, let me think again. Each domino (a, b) adds b to adj[a] and a to adj[b].
    # When I traverse edge from a to b, I need to remove b from adj[a] AND a from adj[b].
    # But if there are duplicate dominoes, I can't just remove one - I need to remove the specific one.
    
    # Hmm, this is tricky. Let me use a different approach.
    
    # I'll keep a list of edges and track which ones are used.
    
    # Actually, for Hierholzer's algorithm with multigraphs, I can just use the adjacency list and pop elements. Since each domino adds one entry to adj[a] and one to adj[b], when I pop from adj[a] I get a neighbor, and I should also pop from adj[neighbor]. But the issue is that with duplicates, popping might not correspond to the right edge.
    
    # Wait, actually it does work. If I have dominoes [1|2] and [1|2], then adj[1] = [2, 2] and adj[2] = [1, 1]. When I go from 1 to 2, I pop 2 from adj[1] and pop 1 from adj[2]. The order doesn't matter for correctness - I'm just using one of the parallel edges.
    
    # Let me implement Hierholzer's:
    
    stack = [start]
    circuit = []
    
    while stack:
        node = stack[-1]
        if adj[node]:  # still has edges
            neighbor = adj[node].pop()
            adj[neighbor].remove(node)
            stack.append(neighbor)
        else:
            circuit.append(stack.pop())
    
    circuit.reverse()
    
    # Now circuit is a sequence of nodes: [n0, n1, n2, ..., nk] where n0 == nk
    # The dominoes are [n0|n1], [n1|n2], ..., [n(k-1)|nk]
    
    if len(circuit) != len(dominoes) + 1:
        return []
    
    result = []
    for i in range(len(circuit) - 1):
        result.append([circuit[i], circuit[i+1]])
    
    return result
```

Wait, there's a problem with `adj[neighbor].remove(node)`. If there are multiple edges between the same pair, `remove` will remove the first occurrence, which should be fine since they're all the same value.

Actually wait - `list.remove(value)` removes the first occurrence of the value. Since all occurrences of `node` in `adj[neighbor]` are the same value, it doesn't matter which one we remove. So this should work.

Let me trace through an example:
- Dominoes: [(2,1), (2,3), (1,3)]
- adj[2] = [1, 3], adj[1] = [2, 3], adj[3] = [2, 1]
- All degrees: 2, 2, 2 - all even ✓
- Connected ✓

Hierholzer's:
- stack = [2], circuit = []
- node = 2, adj[2] = [1, 3], pop 3, adj[3].remove(2) -> adj[3] = [1], stack = [2, 3]
- node = 3, adj[3] = [1], pop 1, adj[1].remove(3) -> adj[1] = [2], stack = [2, 3, 1]
- node = 1, adj[1] = [2], pop 2, adj[2].remove(1) -> adj[2] = [], stack = [2, 3, 1, 2]
- node = 2, adj[2] = [], circuit = [2], stack = [2, 3, 1]
- node = 1, adj[1] = [], circuit = [2, 1], stack = [2, 3]
- node = 3, adj[3] = [], circuit = [2, 1, 3], stack = [2]
- node = 2, adj[2] = [], circuit = [2, 1, 3, 2], stack = []

circuit = [2, 1, 3, 2]
result = [[2,1], [1,3], [3,2]]

Check: 2=1? No. Wait, the chain is [2|1] [1|3] [3|2]. First number is 2, last number is 2. ✓
Adjacent: 1=1 ✓, 3=3 ✓. 

Now let me also handle the edge case where dominoes is empty - return [].

Let me also consider: what if there's only one domino [a|b]? For it to form a valid chain (loop), we need a == b. So [1|1] is valid, [1|2] is not.

With my algorithm:
- adj[1] = [2], adj[2] = [1] (or adj[1] = [1, 1] if [1|1])
- For [1|2]: degrees are 1 and 1, both odd -> return [] ✓
- For [1|1]: adj[1] = [1, 1], degree 2 (even) ✓
  - stack = [1], pop 1 from adj[1] -> adj[1] = [1], adj[1].remove(1) -> adj[1] = [], stack = [1, 1]
  - node = 1, adj[1] = [], circuit = [1], stack = [1]
  - node = 1, adj[1] = [], circuit = [1, 1], stack = []
  - result = [[1, 1]] ✓

Looks good. Let me also make sure the connectivity check handles the case properly.

Actually, I realize there might be an issue with the connectivity check. If a node has degree 0 (no edges), it shouldn't be in our `nodes` set. But in my code, I add nodes from dominoes, so all nodes in `nodes` have at least one edge. Good.

Wait, actually there's a subtle issue. What if we have dominoes like [(1,2), (2,3), (3,1), (1,1)]? Node 1 has degree 4, node 2 has degree 2, node 3 has degree 2. All even. Connected. Should work.

Let me also think about whether the `adj[neighbor].remove(node)` approach could fail. If I have adj[1] = [2, 2, 3] and I'm at node 1, I pop 2. Then I do adj[2].remove(1). This removes the first 1 from adj[2]. This is correct because we're saying "we used one edge between 1 and 2". The specific edge doesn't matter since they're all the same.

I think the solution is correct. Let me write the final version.

One more thing - I should handle the case where dominoes is empty by returning [].

Let me also double-check: the problem says "the dots on the halves of the stones which don't have a neighbor (the first and last stone) match each other." So the first element of the first domino must equal the last element of the last domino. In my circuit [n0, n1, ..., nk], the first domino is [n0, n1] and the last is [n(k-1), nk]. We need n0 == nk. Since it's an Eulerian circuit, this is guaranteed.

I'm confident in my solution. Let me write it up cleanly.

