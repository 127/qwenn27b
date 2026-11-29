# sgf-parsing (mlx)

## Answer



```python
class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        for key, value in self.properties.items():
            if key not in other.properties:
                return False
            if other.properties[key] != value:
                return False
        for key in other.properties.keys():
            if key not in self.properties:
                return False
        if len(self.children) != len(other.children):
            return False
        for child, other_child in zip(self.children, other.children):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")
    if input_string[0] != '(' or input_string[-1] != ')':
        raise ValueError("tree missing")

    tree, pos = _parse_tree(input_string, 0)
    if pos != len(input_string):
        raise ValueError("tree missing")
    return tree


def _parse_tree(s, i):
    """Parse a tree starting at position i (s[i] must be '(').
    Returns (SgfTree, new_i) where new_i is the index after the closing ')'."""
    i += 1  # skip '('

    if i >= len(s) or s[i] != ';':
        raise ValueError("tree with no nodes")

    i += 1  # skip ';'

    props, sub_children, i = _parse_node_content(s, i)

    root = SgfTree(props, sub_children)
    current = root

    while i < len(s) and s[i] != ')':
        if s[i] == ';':
            i += 1
            props, sub_children, i = _parse_node_content(s, i)
            new_node = SgfTree(props, sub_children)
            current.children.append(new_node)
            current = new_node
        elif s[i] == '(':
            child_tree, i = _parse_tree(s, i)
            current.children.append(child_tree)
        else:
            raise ValueError("properties without delimiter")

    if i >= len(s) or s[i] != ')':
        raise ValueError("tree missing")
    i += 1  # skip ')'

    return root, i


def _parse_node_content(s, i):
    """Parse the content of a node (after the ';').
    Returns (properties_dict, children_list, new_i)."""
    properties = {}
    children = []

    while i < len(s) and s[i] not in (';', ')'):
        if s[i] == '(':
            child_tree, i = _parse_tree(s, i)
            children.append(child_tree)
        elif s[i].isalpha():
            key, i = _parse_key(s, i)
            if i >= len(s) or s[i] != '[':
                raise ValueError("properties without delimiter")
            values = []
            while i < len(s) and s[i] == '[':
                i += 1  # skip '['
                value, i = _parse_text(s, i)
                values.append(value)
            properties[key] = values
        else:
            raise ValueError("properties without delimiter")

    return properties, children, i


def _parse_key(s, i):
    """Parse a property key starting at position i.
    Returns (key_string, new_i)."""
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        raise ValueError("properties without delimiter")
    key = s[start:i]
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    return key, i


def _parse_text(s, i):
    """Parse a text value starting at position i (first char after '[').
    Returns (text_string, new_i) where new_i is the index after the closing ']'."""
    result = []
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == '\n':
                # Backslash followed by newline: remove both
                i += 2
            elif next_c.isspace():
                # Backslash followed by other whitespace: convert to space
                result.append(' ')
                i += 2
            else:
                # Backslash followed by non-whitespace: insert as-is
                result.append(next_c)
                i += 2
        elif c == ']':
            i += 1
            break
        elif c == '\n':
            result.append('\n')
            i += 1
        elif c.isspace():
            result.append(' ')
            i += 1
        else:
            result.append(c)
            i += 1
    return ''.join(result), i
```

## Reasoning

Let me analyze the SGF parsing problem carefully.

SGF format:
- A tree is enclosed in parentheses: `(;node1;node2;...;nodeN)`
- A node starts with `;`
- Properties are `KEY[VALUE]` pairs
- A key can have multiple values: `KEY[VALUE1][VALUE2][VALUE3]`
- Variations: `(;FF[4](;B[aa];W[ab])(;B[dd];W[ee]))`

Text type rules:
- Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines.
- All whitespace characters other than newline are converted to spaces.
- `\` is the escape character.
  - Any non-whitespace character after `\` is inserted as-is.
  - Any whitespace character after `\` follows the above rules.
  - SGF does NOT have escape sequences for whitespace characters such as `\t` or `\n`.

Wait, let me re-read the text type rules more carefully:

- Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines.
- All whitespace characters other than newline are converted to spaces.
- `\` is the escape character.
  - Any non-whitespace character after `\` is inserted as-is.
  - Any whitespace character after `\` follows the above rules.

So the rules are:
1. If we see `\` followed by a non-whitespace character, the result is that character (the backslash is consumed).
2. If we see `\` followed by a newline, the newline is removed (the backslash and newline are both consumed, nothing is added).
3. If we see `\` followed by another whitespace character (space, tab, etc.), that whitespace is converted to a space (the backslash is consumed, the whitespace becomes a space).
4. If we see a newline (not after backslash), it remains as a newline.
5. If we see another whitespace character (space, tab, etc.) not after backslash, it's converted to a space.
6. Any other character is kept as-is.

Wait, let me re-read: "Any whitespace character after `\` follows the above rules." The "above rules" being:
- Newlines are removed if they come immediately after a `\`
- All whitespace characters other than newline are converted to spaces.

So:
- `\` + newline → remove both (newline is removed)
- `\` + space/tab/etc → space (whitespace converted to space)
- `\` + non-whitespace → that character as-is
- newline (not after \) → newline
- space/tab/etc (not after \) → space
- other → as-is

Now for the parser:

1. The input must start with `(` and end with `)`.
2. Inside, we have nodes separated by `;`.
3. Each node contains properties.
4. Properties are `KEY[VALUE]` where KEY is uppercase.
5. A key can appear only once per node but can have multiple values.
6. Nested trees (variations) are `(...)` within a node.

Let me think about the parsing approach:

I'll use a recursive descent parser or an index-based parser.

Let me think about the structure:
- `parse(input_string)` → returns an `SgfTree`
- The input should be like `(;FF[4]C[root]SZ[19];B[aa];W[ab])`

Parsing steps:
1. Check input starts with `(` and ends with `)`. If not, raise ValueError("tree missing").
2. Inside the parentheses, parse nodes.
3. A node starts with `;`. If there's no `;`, raise ValueError("tree with no nodes").
4. Each node has properties and possibly child trees.
5. Properties: `KEY[VALUE]` where KEY is one or more uppercase letters.
6. If KEY is not uppercase, raise ValueError("property must be in uppercase").
7. If we encounter something that's not a property or a tree, raise ValueError("properties without delimiter").

Let me think about the text parsing for values:

When parsing a value (inside `[...]`):
- Read characters until we hit `]` (accounting for escaped characters)
- Apply the text type rules

Wait, actually I need to be careful. The `]` that terminates the value - if it's escaped, it's part of the value. Let me think...

Actually in SGF, the text type is: the value is everything between `[` and `]`, with the text type transformations applied. But `]` terminates the value unless it's escaped.

Let me re-read the SGF spec for text type:
- The text type is a sequence of characters.
- `]` terminates the text unless preceded by `\`.
- Actually, I think in SGF, `\]` means a literal `]` in the text.

Let me look at this more carefully. The SGF spec says:
- Text: A sequence of characters. The text is terminated by `]`.
- `\` is the escape character.
- `\]` means a literal `]` character.
- `\` followed by newline: the newline is removed.
- `\` followed by other whitespace: converted to space.
- `\` followed by non-whitespace: that character.

So when parsing, I need to:
1. Read characters until unescaped `]`
2. Apply text type transformations

Let me code this up:

```python
def parse_text(s, i):
    """Parse text type starting at position i (after the '[').
    Returns (text, new_i) where new_i is the position after ']'."""
    result = []
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == ']':
                result.append(']')
                i += 2
            elif next_c == '\n':
                # newline after backslash: remove both
                i += 2
            elif next_c in ' \t\r\x0c\x0b':  # other whitespace
                result.append(' ')
                i += 2
            else:
                # non-whitespace after backslash: insert as-is
                result.append(next_c)
                i += 2
        elif c == ']':
            i += 1
            break
        elif c == '\n':
            result.append('\n')
            i += 1
        elif c in ' \t\r\x0c\x0b':
            result.append(' ')
            i += 1
        else:
            result.append(c)
            i += 1
    return ''.join(result), i
```

Wait, I need to be more careful about what counts as whitespace. The problem says "All whitespace characters other than newline are converted to spaces." In Python, whitespace characters include space, tab, newline, carriage return, form feed, vertical tab. Since the problem says no `\r` or `\r\n` in tests, I'll handle space, tab, form feed, vertical tab as "other whitespace".

Actually, let me use `c.isspace()` and `c != '\n'` to check for "whitespace other than newline". But I also need to handle the case where `\` is followed by a non-printable character that's not whitespace.

Let me reconsider. The problem says:
- "Any non-whitespace character after `\` is inserted as-is."
- "Any whitespace character after `\` follows the above rules."

So the check is: is the character after `\` a whitespace character? If yes, apply whitespace rules. If no, insert as-is.

In Python, `str.isspace()` returns True for space, tab, newline, carriage return, form feed, vertical tab.

Now let me think about the overall parser structure:

```python
def parse(input_string):
    if not input_string or input_string[0] != '(' or input_string[-1] != ')':
        raise ValueError("tree missing")
    
    # Parse the content between the outer parentheses
    tree, pos = parse_tree(input_string, 0)
    # After parsing, pos should be at the end
    if pos != len(input_string):
        raise ValueError("tree missing")  # or some other error
    return tree
```

Actually, let me think about this differently. I'll use an index-based approach:

```python
def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")
    if input_string[0] != '(' or input_string[-1] != ')':
        raise ValueError("tree missing")
    
    tree, pos = parse_tree(input_string, 0)
    if pos != len(input_string):
        raise ValueError("tree missing")
    return tree
```

For `parse_tree`, I expect to be at position of `(`:
```python
def parse_tree(s, i):
    # s[i] should be '('
    if s[i] != '(':
        raise ValueError("tree missing")
    i += 1  # skip '('
    
    properties = {}
    children = []
    
    # Parse nodes
    while i < len(s) and s[i] != ')':
        if s[i] == ';':
            i += 1
            props, children, i = parse_node(s, i)
            # This node's properties go into the tree
            # But wait, in SGF, a tree is a sequence of nodes
            # The tree's properties are from the first node
            # Actually no - let me re-think
            
        elif s[i] == '(':
            # nested tree (variation)
            child_tree, i = parse_tree(s, i)
            children.append(child_tree)
        else:
            raise ValueError("properties without delimiter")
    
    # s[i] should be ')'
    i += 1  # skip ')'
    
    return SgfTree(properties, children), i
```

Hmm, wait. Let me re-think the structure. In SGF:
- A tree is `(` nodes `)` where nodes are `;` properties
- A node is `;` properties
- Properties include both key-value pairs and sub-trees (variations)

So the tree structure is:
- The root node's properties become the tree's properties
- Sub-trees become children
- Subsequent nodes in the same tree become... children? 

Wait, let me re-read the example:
```
(;FF[4]C[root]SZ[19];B[aa];W[ab])
```

This is a tree with three nodes:
- Root: FF[4], C[root], SZ[19]
- Child 1: B[aa]
- Child 2: W[ab] (child of B[aa])

So the tree structure is:
- Root (FF, C, SZ) → [Child1 (B)] → [Child2 (W)]

So in a tree `(;A;B;C)`:
- A is the root properties
- B is a child of A
- C is a child of B

So each subsequent node in a tree becomes a child of the previous node.

And variations `(;FF[4](;B[aa];W[ab])(;B[dd];W[ee]))`:
- Root: FF[4]
- Child 1: tree with B[aa] → W[ab]
- Child 2: tree with B[dd] → W[ee]

So the structure is:
- Root (FF) → [Tree1 (B→W), Tree2 (B→W)]

Let me restructure:

```python
def parse_tree(s, i):
    # s[i] == '('
    i += 1  # skip '('
    
    properties = {}
    children = []
    
    # First, we need to parse the first node to get the root properties
    # Then subsequent nodes/children build the tree
    
    # Actually, let me think of it differently:
    # A tree is: ( node* )
    # A node is: ; property*
    # A property is: KEY[VALUE] or a sub-tree
    
    # The tree's properties come from the first node
    # The tree's children are: sub-trees from the first node + subsequent nodes wrapped in SgfTree
    
    # Wait, let me look at this more carefully.
    
    # In (;FF[4];B[aa];W[ab]):
    # The tree has one "level" of nodes: FF[4], B[aa], W[ab]
    # But the tree structure is: root(FF) -> child(B) -> child(W)
    
    # So the first node's properties are the tree's properties
    # The second node becomes a child
    # The third node becomes a child of the second node
    
    # In (;FF[4](;B[aa];W[ab])(;B[dd];W[ee])):
    # Root: FF[4]
    # Children: two sub-trees
    
    # So I think the approach is:
    # 1. Parse the first node (after ;) to get properties
    # 2. For subsequent items in the tree:
    #    - If it's a node (;...), it becomes a child of the last "current" node
    #    - If it's a sub-tree, it becomes a child of the current node
    
    # Actually, I think the simplest way is:
    # - Parse all nodes in sequence
    # - The first node's properties are the tree's properties
    # - Each subsequent node becomes a child of the previous node
    # - Sub-trees within a node become children of that node
    
    # Let me think of it as: we're building a chain of nodes
    # and sub-trees are added as children
    
    # Let me use a different approach:
    # - Track the "current node" (as an SgfTree)
    # - The first node sets the root properties
    # - Subsequent nodes become children of the current node, and become the new current node
    # - Sub-trees become children of the current node
    
    if i >= len(s) or s[i] != ';':
        raise ValueError("tree with no nodes")
    
    i += 1  # skip ';'
    
    # Parse the first node
    props, sub_children, i = parse_node_content(s, i)
    
    root = SgfTree(props, [])
    current = root
    current.children.extend(sub_children)
    
    while i < len(s) and s[i] != ')':
        if s[i] == ';':
            i += 1
            props, sub_children, i = parse_node_content(s, i)
            new_node = SgfTree(props, sub_children)
            current.children.append(new_node)
            current = new_node
        elif s[i] == '(':
            child_tree, i = parse_tree(s, i)
            current.children.append(child_tree)
        else:
            raise ValueError("properties without delimiter")
    
    if i >= len(s) or s[i] != ')':
        raise ValueError("tree missing")
    i += 1  # skip ')'
    
    return root, i
```

Wait, but there's an issue. If we have `(;FF[4];B[aa])`, the root has properties {FF: "4"} and one child with properties {B: "aa"}. That seems right.

But what about `(;FF[4];B[aa];W[ab])`? The root has {FF: "4"}, child1 has {B: "aa"}, child2 has {W: "ab"}. And child2 is a child of child1. That matches the expected output.

Now for `parse_node_content`:
```python
def parse_node_content(s, i):
    properties = {}
    children = []
    
    while i < len(s) and s[i] not in (';', ')', '('):
        # Wait, '(' starts a sub-tree, so it should be handled
        # Actually, let me reconsider.
        # In a node, we can have properties and sub-trees
        # Properties: KEY[VALUE]
        # Sub-trees: (...)
        
        if s[i] == '(':
            child_tree, i = parse_tree(s, i)
            children.append(child_tree)
        elif s[i].isupper():
            # Parse a property
            key, i = parse_key(s, i)
            values = []
            while i < len(s) and s[i] == '[':
                i += 1  # skip '['
                value, i = parse_text(s, i)
                values.append(value)
            properties[key] = values
        else:
            raise ValueError("properties without delimiter")
    
    return properties, children, i
```

Wait, but I need to be careful. The `parse_node_content` should stop when it hits `;` or `)` because those are handled by the tree parser. But `(` for sub-trees should be handled within the node content.

Actually, let me reconsider. In the tree parser, after parsing a node's content, if the next char is `(`, it could be a sub-tree that belongs to the current node. But in my current structure, I'm handling `(` in the tree-level loop. Let me make sure that's consistent.

Actually, I think the issue is: in `(;FF[4](;B[aa])(;B[bb]))`, after parsing `FF[4]`, the next thing is `(` which is a sub-tree. This sub-tree belongs to the root node. So in the tree parser, after parsing the first node's properties, if we see `(`, it's a child of the current node.

But in `(;FF[4];B[aa](;W[ab]))`, after `;B[aa]`, the `(` is a child of the B[aa] node.

I think my approach handles this correctly because:
- After `;B[aa]`, `current` is the B[aa] node
- Then `(` is encountered in the tree loop, and the sub-tree is added to `current.children`

Let me also think about the key parsing:
- Keys are one or more uppercase letters
- If a key contains non-uppercase characters, raise ValueError("property must be in uppercase")

```python
def parse_key(s, i):
    start = i
    while i < len(s) and s[i].isalpha() and s[i].isupper():
        i += 1
    if i == start:
        raise ValueError("property must be in uppercase")
    key = s[start:i]
    # Check that the next char is '['
    if i >= len(s) or s[i] != '[':
        raise ValueError("properties without delimiter")
    return key, i
```

Wait, but what if the key has a non-uppercase letter? Like `FFx[4]`. In that case, `FFx` - the `x` is not uppercase. Should I raise "property must be in uppercase"?

Let me re-read: "if the tree properties as given are not all in uppercase" → raise ValueError("property must be in uppercase")

So if I encounter a key that's not all uppercase, I should raise that error. Let me adjust:

```python
def parse_key(s, i):
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        raise ValueError("properties without delimiter")
    key = s[start:i]
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    if i >= len(s) or s[i] != '[':
        raise ValueError("properties without delimiter")
    return key, i
```

Hmm, but what if the key is like `Ff`? `F` is uppercase, `f` is not. `key.isupper()` would be False because not all cased characters are uppercase. Actually, `'Ff'.isupper()` is False because 'f' is lowercase. Good.

What about `F1`? `1` is not a letter, so the while loop stops at `1`. Key would be `F`. Then we check if next is `[`. If it's `1` instead, we'd get "properties without delimiter".

Actually wait, I think I should be more careful. Let me re-read the SGF spec:
- A key is one or more uppercase letters.
- A property is a key followed by one or more values.

So if I see `F1[4]`, the key is `F` and then `1` is unexpected → "properties without delimiter".

If I see `Ff[4]`, the key would be... hmm. If I only match uppercase letters, I'd get `F` and then `f` is unexpected. But the error message should be "property must be in uppercase" because the intent was to have a key `Ff` but it's not all uppercase.

I think the safest approach is:
1. Try to read a sequence of letters (both upper and lower case)
2. If the sequence is not all uppercase, raise "property must be in uppercase"
3. If the sequence is empty (no letters at all), raise "properties without delimiter"

Let me refine:

```python
def parse_key(s, i):
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        # No letters found - not a valid property start
        raise ValueError("properties without delimiter")
    key = s[start:i]
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    return key, i
```

Then after getting the key, check for `[`:
```python
if i >= len(s) or s[i] != '[':
    raise ValueError("properties without delimiter")
```

Now for the text parsing, let me be more careful:

```python
def parse_text(s, i):
    """Parse text starting at position i (which should be the first char after '[').
    Returns (text, new_i) where new_i is the position after the closing ']'."""
    result = []
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == '\n':
                # Backslash + newline: remove both
                i += 2
            elif next_c.isspace():
                # Backslash + other whitespace: convert to space
                result.append(' ')
                i += 2
            else:
                # Backslash + non-whitespace: insert as-is
                result.append(next_c)
                i += 2
        elif c == ']':
            i += 1
            break
        elif c == '\n':
            result.append('\n')
            i += 1
        elif c.isspace():
            result.append(' ')
            i += 1
        else:
            result.append(c)
            i += 1
    return ''.join(result), i
```

Wait, I need to double-check: what if `\` is the last character? Then there's no next character. I think in that case, it's an error or we just include the backslash. Let me handle it:

```python
if c == '\\' and i + 1 < len(s):
    # handle escape
elif c == '\\' :
    # trailing backslash - just include it? or error?
    result.append(c)
    i += 1
```

Actually, the problem says we can assume well-formed input mostly, but we need to handle the specific error cases mentioned. Let me just handle the trailing backslash by including it as-is.

Now let me also think about the "tree missing" error. When should this be raised?
- If the input is empty
- If the input doesn't start with `(` or doesn't end with `)`
- If there's content that doesn't form a valid tree

And "tree with no nodes" - when the tree has parentheses but no `;` nodes.

Let me also consider: what if the input is `()`? That's a tree with no nodes → "tree with no nodes".

What about `(;)`? That's a tree with one empty node → valid, properties = {}.

Let me now put it all together:

```python
class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        if not isinstance(other, SgfTree):
            return False
        for key, value in self.properties.items():
            if key not in other.properties:
                return False
            if other.properties[key] != value:
                return False
        for key in other.properties.keys():
            if key not in self.properties:
                return False
        if len(self.children) != len(other.children):
            return False
        for child, other_child in zip(self.children, other.children):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")
    if input_string[0] != '(' or input_string[-1] != ')':
        raise ValueError("tree missing")
    
    tree, pos = _parse_tree(input_string, 0)
    if pos != len(input_string):
        raise ValueError("tree missing")
    return tree


def _parse_tree(s, i):
    """Parse a tree starting at position i (s[i] should be '(').
    Returns (SgfTree, new_i) where new_i is after the closing ')'."""
    assert s[i] == '('
    i += 1  # skip '('
    
    # Must have at least one node
    if i >= len(s) or s[i] != ';':
        raise ValueError("tree with no nodes")
    
    i += 1  # skip ';'
    
    # Parse first node
    props, sub_children, i = _parse_node_content(s, i)
    
    root = SgfTree(props, sub_children)
    current = root
    
    while i < len(s) and s[i] != ')':
        if s[i] == ';':
            i += 1
            props, sub_children, i = _parse_node_content(s, i)
            new_node = SgfTree(props, sub_children)
            current.children.append(new_node)
            current = new_node
        elif s[i] == '(':
            child_tree, i = _parse_tree(s, i)
            current.children.append(child_tree)
        else:
            raise ValueError("properties without delimiter")
    
    if i >= len(s) or s[i] != ')':
        raise ValueError("tree missing")
    i += 1  # skip ')'
    
    return root, i


def _parse_node_content(s, i):
    """Parse the content of a node (after the ';').
    Returns (properties_dict, children_list, new_i)."""
    properties = {}
    children = []
    
    while i < len(s) and s[i] not in (';', ')'):
        if s[i] == '(':
            child_tree, i = _parse_tree(s, i)
            children.append(child_tree)
        elif s[i].isalpha():
            key, i = _parse_key(s, i)
            if i >= len(s) or s[i] != '[':
                raise ValueError("properties without delimiter")
            values = []
            while i < len(s) and s[i] == '[':
                i += 1  # skip '['
                value, i = _parse_text(s, i)
                values.append(value)
            properties[key] = values
        else:
            raise ValueError("properties without delimiter")
    
    return properties, children, i


def _parse_key(s, i):
    """Parse a property key starting at position i.
    Returns (key_string, new_i)."""
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        raise ValueError("properties without delimiter")
    key = s[start:i]
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    return key, i


def _parse_text(s, i):
    """Parse a text value starting at position i (first char after '[').
    Returns (text_string, new_i) where new_i is after the closing ']'."""
    result = []
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            next_c = s[i + 1]
            if next_c == '\n':
                # Backslash followed by newline: remove both
                i += 2
            elif next_c.isspace():
                # Backslash followed by other whitespace: convert to space
                result.append(' ')
                i += 2
            else:
                # Backslash followed by non-whitespace: insert as-is
                result.append(next_c)
                i += 2
        elif c == ']':
            i += 1
            break
        elif c == '\n':
            result.append('\n')
            i += 1
        elif c.isspace():
            result.append(' ')
            i += 1
        else:
            result.append(c)
            i += 1
    return ''.join(result), i
```

Wait, I need to double-check the `isspace()` behavior. In Python:
- `' '.isspace()` → True
- `'\t'.isspace()` → True
- `'\n'.isspace()` → True
- `'\r'.isspace()` → True
- `'\x0b'.isspace()` → True (vertical tab)
- `'\x0c'.isspace()` → True (form feed)
- `'a'.isspace()` → False
- `'1'.isspace()` → False

So in `_parse_text`, when I check `c.isspace()` after the `c == '\n'` check, it will catch space, tab, \r, \x0b, \x0c. Good.

And for the backslash case:
- `\` + `\n` → remove (i += 2, nothing added)
- `\` + ` ` (space) → ` ` (space)
- `\` + `\t` → ` ` (space)
- `\` + `a` → `a`
- `\` + `]` → `]` (this is a non-whitespace char, so inserted as-is)

Wait, `]` is not a whitespace character, so `\]` → `]`. That's correct for SGF - it allows you to include a literal `]` in the text.

Let me trace through an example:
Input: `(;FF[4]C[root]SZ[19];B[aa];W[ab])`

1. `parse` checks: starts with `(`, ends with `)`. ✓
2. `_parse_tree(s, 0)`: i=0, s[0]='(', i becomes 1. s[1]=';', i becomes 2.
3. `_parse_node_content(s, 2)`:
   - s[2]='F', alpha → parse_key: reads "FF", i=4. s[4]='[', parse_text: reads "4", hits ']', i=6. values=["4"]. properties={"FF": ["4"]}
   - s[6]='C', alpha → parse_key: reads "C", i=7. s[7]='[', parse_text: reads "root", hits ']', i=12. values=["root"]. properties={"FF": ["4"], "C": ["root"]}
   - s[12]='S', alpha → parse_key: reads "SZ", i=14. s[14]='[', parse_text: reads "19", hits ']', i=17. values=["19"]. properties={"FF": ["4"], "C": ["root"], "SZ": ["19"]}
   - s[17]=';', stop.
   - Return ({"FF": ["4"], "C": ["root"], "SZ": ["19"]}, [], 17)

4. Back in `_parse_tree`: root = SgfTree({"FF": ["4"], "C": ["root"], "SZ": ["19"]}, []), current = root, i=17.
5. s[17]=';', i=18. _parse_node_content(s, 18):
   - s[18]='B', alpha → parse_key: "B", i=19. s[19]='[', parse_text: "aa", i=22. properties={"B": ["aa"]}
   - s[22]=';', stop.
   - Return ({"B": ["aa"]}, [], 22)
6. new_node = SgfTree({"B": ["aa"]}, []). current.children.append(new_node). current = new_node. i=22.
7. s[22]=';', i=23. _parse_node_content(s, 23):
   - s[23]='W', alpha → parse_key: "W", i=24. s[24]='[', parse_text: "ab", i=27. properties={"W": ["ab"]}
   - s[27]=')', stop.
   - Return ({"W": ["ab"]}, [], 27)
8. new_node = SgfTree({"W": ["ab"]}, []). current.children.append(new_node). current = new_node. i=27.
9. s[27]=')', exit while. i=28.
10. Return (root, 28).

Back in `parse`: pos=28, len(input_string)=28. ✓

The tree:
- Root: {FF: ["4"], C: ["root"], SZ: ["19"]}, children: [B_node]
- B_node: {B: ["aa"]}, children: [W_node]
- W_node: {W: ["ab"]}, children: []

That matches the expected output!

Now let me trace the variation example:
Input: `(;FF[4](;B[aa];W[ab])(;B[dd];W[ee]))`

1. `_parse_tree(s, 0)`: i=0→1, s[1]=';'→2.
2. `_parse_node_content(s, 2)`:
   - s[2]='F' → key "FF", i=4. s[4]='[' → text "4", i=7. props={"FF": ["4"]}
   - s[7]='(' → _parse_tree(s, 7):
     - i=7→8, s[8]=';'→9.
     - _parse_node_content(s, 9):
       - s[9]='B' → key "B", i=10. s[10]='[' → text "aa", i=13. props={"B": ["aa"]}
       - s[13]=';' → stop. Return ({"B": ["aa"]}, [], 13)
     - root1 = SgfTree({"B": ["aa"]}, []), current = root1, i=13.
     - s[13]=';'→14. _parse_node_content(s, 14):
       - s[14]='W' → key "W", i=15. s[15]='[' → text "ab", i=18. props={"W": ["ab"]}
       - s[18]=')' → stop. Return ({"W": ["ab"]}, [], 18)
     - new_node = SgfTree({"W": ["ab"]}, []). current.children.append. i=18.
     - s[18]=')' → exit while. i=19.
     - Return (root1, 19).
   - children = [root1]. i=19.
   - s[19]='(' → _parse_tree(s, 19):
     - Similar, returns tree with B[dd]→W[ee], i at position after ')'.
   - children = [root1, root2]. i advances.
   - Next char should be ')' → stop.
   - Return ({"FF": ["4"]}, [root1, root2], i)

3. Back in outer _parse_tree: root = SgfTree({"FF": ["4"]}, [root1, root2]). i points to ')'.
4. Exit while, skip ')', return.

That looks correct!

Now let me think about edge cases:
- Empty string → "tree missing"
- String without parentheses → "tree missing"
- `()` → "tree with no nodes"
- `(;)` → valid, empty properties, no children
- `(;)` → valid, empty properties, no children

Wait, `()` - in my parser, after skipping '(', i=1. s[1]=')'. The check `if i >= len(s) or s[i] != ';'` → s[1]=')' ≠ ';', so raise "tree with no nodes". ✓

What about `(;FF[4])`? 
- After '(', i=1. s[1]=';', i=2.
- _parse_node_content: s[2]='F' → key "FF", i=4. s[4]='[' → text "4", i=7. s[7]=')' → stop.
- Return ({"FF": ["4"]}, [], 7)
- root = SgfTree({"FF": ["4"]}, []), i=7.
- s[7]=')' → exit while. i=8.
- Return (root, 8). ✓

What about the text type with escapes?
Input: `(;C[a\]b])` - the value should be `a]b`
- parse_text starts at 'a':
  - 'a' → append 'a', i++
  - '\\' and next is ']' → ']' is not whitespace, so append ']', i += 2
  - 'b' → append 'b', i++
  - ']' → break, i++
  - Result: "a]b" ✓

Input: `(;C[a\nb])` where \n is an actual newline:
- parse_text:
  - 'a' → 'a'
  - '\n' → '\n' (newline not after backslash)
  - 'b' → 'b'
  - ']' → break
  - Result: "a\nb" ✓

Input: `(;C[a\\nb])` where \\n means backslash followed by 'n':
Wait, in the actual string passed to the parser, if the test has `"a\\nb"`, the actual string is `a\nb` (backslash, n, b). No wait...

Let me be more careful. The problem says:
"Be careful not to get confused between:
- The string as it is represented in a string literal in the tests
- The string that is passed to the SGF parser"

So if a test has `parse("(;C[a\\nb])")`, the actual string passed is `(;C[a\nb])` where `\n` is a literal backslash followed by 'n'. In my parser:
- 'a' → 'a'
- '\\' and next is 'n' → 'n' is not whitespace, so append 'n', i += 2
- 'b' → 'b'
- ']' → break
- Result: "anb" ✓

If a test has `parse("(;C[a\\\nb])")`, the actual string passed is `(;C[a\nb])` where `\n` is an actual newline character. In my parser:
- 'a' → 'a'
- '\\' and next is '\n' → newline after backslash, remove both, i += 2
- 'b' → 'b'
- ']' → break
- Result: "ab" ✓

If a test has `parse("(;C[a\\ b])")`, the actual string is `(;C[a\ b])` (backslash, space, b). In my parser:
- 'a' → 'a'
- '\\' and next is ' ' → space is whitespace (not newline), so append ' ', i += 2
- 'b' → 'b'
- ']' → break
- Result: "a b" ✓

OK I think my implementation is correct. Let me also handle the edge case where `\` is at the end of the string (before `]` doesn't exist). Actually, if `\` is the last char and there's no `]`, the while loop would just end. But that would be malformed input. Let me not worry about that since the problem says we can assume the input is mostly well-formed except for the specific error cases.

Actually wait, what if we have `\` as the last character before `]`? Like `[a\]`. The `\` is followed by `]`. In my parser:
- 'a' → 'a'
- '\\' and next is ']' → ']' is not whitespace, so append ']', i += 2
- Now i points past the ']'... 

Hmm, but `]` is the terminator! If we have `[a\]`, the `\]` means a literal `]` in the text, and the text isn't terminated yet. We need another `]` to terminate.

Wait, let me re-examine. In SGF, `[a\]b]` means the text is `a]b`. The first `]` is escaped, so it's part of the text. The second `]` terminates.

In my parser:
- i points to 'a'
- 'a' → append, i++
- '\\' and next is ']' → append ']', i += 2 (now i points to 'b')
- 'b' → append, i++
- ']' → break, i++
- Result: "a]b" ✓

Good, that works because after the `\]`, i advances past both the backslash and the `]`, so the `]` doesn't trigger the break.

Now let me also think about: what if we have a value with no content? Like `[ ]` (just a space). 
- ' ' → isspace() and not newline → append ' '
- ']' → break
- Result: " " (a single space)

And `[]` (empty):
- ']' → break immediately
- Result: "" (empty string)

Both seem valid.

Let me also consider: what about multiple values with the same key?
`(;AB[aa][ab][ba])`
- key "AB", i points to first '['
- parse_text: "aa" → i after first ']'
- s[i] == '[' → parse_text: "ab" → i after second ']'
- s[i] == '[' → parse_text: "ba" → i after third ']'
- s[i] == ')' → stop
- properties = {"AB": ["aa", "ab", "ba"]} ✓

I think my solution is complete. Let me also make sure the `parse` function handles the case where there's extra content after the closing `)`:

```python
def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")
    if input_string[0] != '(' or input_string[-1] != ')':
        raise ValueError("tree missing")
    
    tree, pos = _parse_tree(input_string, 0)
    if pos != len(input_string):
        raise ValueError("tree missing")
    return tree
```

If input is `(;FF[4])extra`, then `input_string[-1]` is 'a' not ')', so we'd raise "tree missing". That's fine.

If input is `(;FF[4])(;FF[5])`, then `input_string[0]` is '(' and `input_string[-1]` is ')'. We'd parse the first tree, pos would be at the second '(', which is not len(input_string), so we'd raise "tree missing". That seems reasonable.

Actually wait, what about `(;FF[4])`? After parsing, pos should be 8 (the length of the string). Let me verify:
- `(;FF[4])` has length 8.
- _parse_tree: i=0→1, i=1→2 (skip ;), parse node content gets to i=7 (after '4' and before ')'), then s[7]=')' stops the while, i=7→8.
- pos=8, len=8. ✓

One more thing: I should handle the case where after the first `;`, there's immediately a `)` or `;`. Like `(; ;FF[4])` - wait, the problem says "no optional whitespace between properties, nodes, etc will be in the tests". So I don't need to handle whitespace between tokens.

But what about `(;FF[4];)`? After parsing FF[4], i points to ';'. We enter the while loop, s[i]=';', i++. Then _parse_node_content: s[i]=')' → immediately stop. Return ({}, [], i). new_node = SgfTree({}, []). This is a valid empty node.

I think my solution handles all the cases. Let me write the final version.

Actually, one more thought: what about `isspace()` for characters like `\x00`? No, `\x00.isspace()` is False. What about non-ASCII whitespace? The problem says UTF-8, but I'll assume the tests only use ASCII.

Let me also double-check: in Python, `' '.isspace()` (non-breaking space) is True. But I don't think the tests will have that.

I'm satisfied with my solution. Let me write it up cleanly.

