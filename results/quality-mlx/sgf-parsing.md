# sgf-parsing (mlx)

## Attempt 1: FAIL 19/23 

### Answer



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

    if input_string[0] != '(':
        raise ValueError("tree missing")

    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass  # newline after backslash is removed
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i

    def parse_value(s, i):
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1  # skip '['
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1  # skip ']'
        return text, i

    def parse_property(s, i):
        start = i
        while i < len(s) and s[i].isalpha():
            i += 1
        if i == start:
            raise ValueError("properties without delimiter")

        key = s[start:i]

        if not key.isupper():
            raise ValueError("property must be in uppercase")

        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)

        if not values:
            raise ValueError("properties without delimiter")

        return key, values, i

    def parse_node(s, i):
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1  # skip ';'

        properties = {}
        children = []

        while i < len(s) and s[i].isalpha():
            if not s[i].isupper():
                raise ValueError("property must be in uppercase")
            key, values, i = parse_property(s, i)
            properties[key] = values

        while i < len(s) and s[i] == '(':
            child, i = parse_tree(s, i)
            children.append(child)

        return SgfTree(properties, children), i

    def parse_tree(s, i):
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1  # skip '('

        if i < len(s) and s[i] == ')':
            raise ValueError("tree with no nodes")

        node, i = parse_node(s, i)

        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1  # skip ')'

        return node, i

    tree, i = parse_tree(input_string, 0)

    if i != len(input_string):
        raise ValueError("tree missing")

    return tree
```

### Test output

```
............EE.E...E...
======================================================================
ERROR: test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped (sgf_parsing_test.SgfParsingTest.test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 119, in test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped
    self.assertEqual(parse(input_string), expected)
                     ~~~~~^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 124, in parse
    tree, i = parse_tree(input_string, 0)
              ~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 119, in parse_tree
    raise ValueError("tree missing")
ValueError: tree missing

======================================================================
ERROR: test_parentheses_in_property_value_don_t_need_to_be_escaped (sgf_parsing_test.SgfParsingTest.test_parentheses_in_property_value_don_t_need_to_be_escaped)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 135, in test_parentheses_in_property_value_don_t_need_to_be_escaped
    self.assertEqual(parse(input_string), expected)
                     ~~~~~^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 124, in parse
    tree, i = parse_tree(input_string, 0)
              ~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 119, in parse_tree
    raise ValueError("tree missing")
ValueError: tree missing

======================================================================
ERROR: test_semicolon_in_property_value_doesn_t_need_to_be_escaped (sgf_parsing_test.SgfParsingTest.test_semicolon_in_property_value_doesn_t_need_to_be_escaped)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 127, in test_semicolon_in_property_value_doesn_t_need_to_be_escaped
    self.assertEqual(parse(input_string), expected)
                     ~~~~~^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 124, in parse
    tree, i = parse_tree(input_string, 0)
              ~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 119, in parse_tree
    raise ValueError("tree missing")
ValueError: tree missing

======================================================================
ERROR: test_two_nodes (sgf_parsing_test.SgfParsingTest.test_two_nodes)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 74, in test_two_nodes
    self.assertEqual(parse(input_string), expected)
                     ~~~~~^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 124, in parse
    tree, i = parse_tree(input_string, 0)
              ~~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 119, in parse_tree
    raise ValueError("tree missing")
ValueError: tree missing

----------------------------------------------------------------------
Ran 23 tests in 0.001s

FAILED (errors=4)

```

### Reasoning

Let me analyze the SGF parsing problem carefully.

SGF format:
- A tree is enclosed in parentheses: `(...)`
- A node starts with `;` and contains properties
- A property is a key (uppercase letters) followed by one or more values in brackets
- Values are SGF Text type
- Nodes can have child nodes (variations)

Let me break down the grammar:
- tree := '(' node+ ')'
- node := ';' property* tree*
- property := key value+
- key := uppercase letter+
- value := '[' text ']'
- text := (escaped_char | non_bracket_char)*

Text type rules:
- Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines
- All whitespace characters other than newline are converted to spaces
- `\` is the escape character
  - Any non-whitespace character after `\` is inserted as-is
  - Any whitespace character after `\` follows the above rules (newline after `\` is removed, other whitespace becomes space)

Wait, let me re-read the text rules:
- Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines.
- All whitespace characters other than newline are converted to spaces.
- `\` is the escape character.
  - Any non-whitespace character after `\` is inserted as-is.
  - Any whitespace character after `\` follows the above rules.

So the rules are:
1. If we see `\` followed by a non-whitespace char: insert that char as-is
2. If we see `\` followed by a newline: remove the newline (don't insert anything)
3. If we see `\` followed by other whitespace (space, tab, etc.): convert to space
4. If we see a newline (not after `\`): keep it as newline
5. If we see other whitespace (not after `\`): convert to space
6. If we see any other char: insert as-is

Wait, let me re-read: "All whitespace characters other than newline are converted to spaces." This applies generally. And "Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines."

So the general rules for text:
- `\` + non-whitespace → that character
- `\` + newline → (removed)
- `\` + other whitespace → space
- newline (not after `\`) → newline
- other whitespace (not after `\`) → space
- any other character → that character

Wait, but what about `\` at the end? Let me think... The spec says "Any whitespace character after `\` follows the above rules." So `\` + space → space, `\` + tab → space, `\` + newline → removed.

Let me think about the parsing structure:

```
parse(input_string) → SgfTree
```

The input should be a complete tree: `(...)`

Let me write a recursive descent parser.

Grammar:
- tree := '(' node+ ')'
- node := ';' property* tree*
- property := key value+
- key := [A-Z]+
- value := '[' text ']'

Let me write the parser:

```python
class SgfTree:
    def __init__(self, properties=None, children=None):
        self.properties = properties or {}
        self.children = children or []

    def __eq__(self, other):
        # ... (keep as is)

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    # Parse the text value
    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass  # newline after backslash is removed
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i
    
    # Parse a value: [text]
    def parse_value(s, i):
        # s[i] should be '['
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1  # skip '['
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1  # skip ']'
        return text, i
    
    # Parse a property: key value+
    def parse_property(s, i):
        # Parse key
        start = i
        while i < len(s) and s[i].isalpha() and s[i].isupper():
            i += 1
        if i == start:
            raise ValueError("property must be in uppercase")
        key = s[start:i]
        
        # Check if key is all uppercase
        # Actually, the key should be 1-2 uppercase letters in SGF, but let's be more general
        # The spec says keys are 1-2 uppercase letters, but let's just check uppercase
        
        # Parse values
        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)
        
        if not values:
            raise ValueError("properties without delimiter")
        
        return key, values, i
    
    # Parse a node: ';' property* tree*
    def parse_node(s, i):
        # s[i] should be ';'
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1  # skip ';'
        
        properties = {}
        children = []
        
        # Parse properties
        while i < len(s) and s[i].isalpha() and s[i].isupper():
            key, values, i = parse_property(s, i)
            properties[key] = values
        
        # Parse child trees
        while i < len(s) and s[i] == '(':
            child, i = parse_tree(s, i)
            children.append(child)
        
        return SgfTree(properties, children), i
    
    # Parse a tree: '(' node+ ')'
    def parse_tree(s, i):
        # s[i] should be '('
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1  # skip '('
        
        # Check for empty tree
        if i < len(s) and s[i] == ')':
            raise ValueError("tree with no nodes")
        
        # Parse nodes
        node, i = parse_node(s, i)
        
        # Check for ')'
        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1  # skip ')'
        
        return node, i
    
    # Main parse
    if not input_string:
        raise ValueError("tree missing")
    
    if input_string[0] != '(':
        raise ValueError("tree missing")
    
    tree, i = parse_tree(input_string, 0)
    
    if i != len(input_string):
        raise ValueError("tree missing")
    
    return tree
```

Wait, I need to think about edge cases more carefully.

1. Empty string → "tree missing"
2. String without parentheses → "tree missing"
3. `()` → "tree with no nodes"
4. `(;FF[4])` → valid, tree with one node, property FF with value "4"
5. `(;FF[4]C[root]SZ[19];B[aa];W[ab])` → valid tree with 3 nodes
6. `(;FF[4](;B[aa];W[ab])(;B[dd];W[ee]))` → valid tree with variations
7. `(;FF[4];AB[aa][ab][ba])` → valid, AB has 3 values

Now for the text parsing, I need to be careful:
- The text is everything between `[` and `]`
- But wait, can `]` appear in the text? In SGF, the text type doesn't have an escape for `]`. Actually, looking at the SGF spec more carefully, `]` is the delimiter and cannot appear in text. The problem says "All property values will be the SGF Text type" and the text type ends at `]`.

Actually wait, let me re-read. The problem says we should parse text. The `]` terminates the value. So we just read until `]`.

Let me also think about the error cases:
- "properties without delimiter" - when a property key is found but no `[value]` follows
- "property must be in uppercase" - when a property key contains non-uppercase characters
- "tree missing" - when the input doesn't start with `(` or doesn't form a valid tree
- "tree with no nodes" - when we have `()` or a tree with no `;`

Wait, let me reconsider. The key parsing: what if we encounter a lowercase letter where a key is expected? That would be "property must be in uppercase".

Actually, looking more carefully at the problem:
- A property starts with an uppercase letter
- If we see a letter that's not uppercase where we expect a property, that's an error

Let me also consider: what if the key contains a mix of uppercase and lowercase? Like `Ff`? That should be "property must be in uppercase".

Let me refine:
- When parsing a property, we expect one or more uppercase letters
- If the first character is not an uppercase letter, we might be in an error state
- If any character in the key is not uppercase, it's "property must be in uppercase"

Actually, let me think about this differently. In SGF, a property is:
- 1 or 2 uppercase letters (but the problem might allow more)
- Followed by one or more [values]

Let me just check: if we're at a position where we expect a property (after `;` or after a value), and the next char is an alphabetic character but not uppercase, raise "property must be in uppercase". If the next char is not alphabetic and not `(`, `)`, or `;`, that might be an error too.

Hmm, let me think about what constitutes "properties without delimiter". I think this is when we have a key but no `[` follows it. Or when the text isn't properly delimited.

Let me look at this from the test perspective. The tests will check:
1. Valid parsing
2. Empty input → ValueError("tree missing")
3. Input without `(` → ValueError("tree missing")  
4. `()` → ValueError("tree with no nodes")
5. Property without `[` → ValueError("properties without delimiter")
6. Lowercase property key → ValueError("property must be in uppercase")

Let me also think about what happens with text that contains `]`. In SGF, `]` is not a valid character in text (it's the delimiter). So if we encounter `]` in text, it just terminates the value. There's no escape for it in the text type as described.

Wait, actually re-reading the text rules: "Any non-whitespace character after `\` is inserted as-is." So `\]` would insert `]` as-is. That's how you'd include a literal `]` in text.

OK let me also handle the case where the input has trailing characters after the tree. That should probably be "tree missing" or some error.

Let me also consider: what if we have `(;FF[4` (missing closing `]`)? That would be "properties without delimiter".

What about `(;FF)` (no value at all)? The key FF is parsed, but then there's no `[`. That's "properties without delimiter".

Let me restructure my parser to handle these cases:

```python
def parse_property(s, i):
    # Parse key: one or more uppercase letters
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        # No key found - this shouldn't happen if called correctly
        raise ValueError("properties without delimiter")
    
    key = s[start:i]
    
    # Check if key is all uppercase
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    
    # Parse values: one or more [text]
    values = []
    while i < len(s) and s[i] == '[':
        i += 1  # skip '['
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1  # skip ']'
        values.append(text)
    
    if not values:
        raise ValueError("properties without delimiter")
    
    return key, values, i
```

Wait, but what if the key has mixed case like `Ff`? `isalpha()` would match both, and then `isupper()` would fail. Good.

What if the key is something like `FF4`? `isalpha()` would stop at `4`. So key would be `FF`, and then `4` would be... hmm, that's a problem. After parsing the key `FF`, the next char is `4`, which is not `[`. So we'd have no values → "properties without delimiter".

Actually wait, in SGF, property keys are specifically 1 or 2 uppercase letters. But the problem says to check if they're uppercase. Let me just use the approach of reading alphabetic characters and checking if they're all uppercase.

Hmm, but what about a key like `FF` followed by `4`? The `4` is not a valid start for anything in this context. Let me think...

After parsing a node's `;`, we expect either:
- A property (starting with uppercase letter)
- A child tree (starting with `(`)
- End of node (next char is `)` or `;` or `(`)

If we see something else, it's an error. But what error? I think "properties without delimiter" might be the closest, or maybe we should just handle it as a general parse error.

Actually, let me re-read the problem. It says:
- "properties without delimiter" - if the tree properties as given do not have proper delimiters
- "property must be in uppercase" - if the tree properties as given are not all in uppercase
- "tree missing" - if the input does not form a tree, or is empty
- "tree with no nodes" - if the input is a tree without any nodes

I think for the purposes of this exercise, I should handle the main cases and not worry too much about exotic edge cases that probably aren't in the tests.

Let me also think about the text parsing more carefully:

```
(;C[Hello\nWorld])
```
The text would be `Hello\nWorld` (with actual newline).

```
(;C[Hello\ World])
```
The text would be `Hello  World` (two spaces: one from the space after backslash, one from the regular space).

Wait no. Let me re-read:
- `\` is the escape character.
  - Any non-whitespace character after `\` is inserted as-is.
  - Any whitespace character after `\` follows the above rules.

And the "above rules" are:
- Newlines are removed if they come immediately after a `\`, otherwise they remain as newlines.
- All whitespace characters other than newline are converted to spaces.

So:
- `\` + `W` → `W` (non-whitespace, inserted as-is)
- `\` + `\n` → `` (newline after backslash, removed)
- `\` + ` ` (space) → ` ` (whitespace other than newline, converted to space)
- `\` + `\t` → ` ` (whitespace other than newline, converted to space)
- `\n` (not after `\`) → `\n` (newline, remains)
- ` ` (not after `\`) → ` ` (whitespace, converted to space)
- `\t` (not after `\`) → ` ` (whitespace, converted to space)

OK so my parse_text function handles this correctly.

Now let me think about the overall structure. The input to `parse` is a string that should be a complete SGF tree.

Let me also handle the case where the input is just `()` - that's "tree with no nodes".

And what about `(;)`? That's a tree with one node (empty node, no properties, no children). That should be valid.

What about `();`? That's a tree `()` followed by `;`. The `()` would be "tree with no nodes".

What about `(()`? That's a tree `(` followed by `()`. The inner `()` is "tree with no nodes".

OK, I think my approach is solid. Let me also think about whether the `parse_text` function needs to handle the case where we reach the end of string without finding `]`. In that case, it's "properties without delimiter".

Let me also consider: what if we have `(;FF[4` (no closing `]`)? The parse_text would consume until end of string, then we check for `]` and it's not there → "properties without delimiter".

What about `(;FF[4]` (no closing `)`)? After parsing the node, we look for `)` but find end of string → "tree missing".

OK let me write the final solution:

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
    
    if input_string[0] != '(':
        raise ValueError("tree missing")
    
    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass  # newline after backslash is removed
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i
    
    def parse_value(s, i):
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1  # skip '['
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1  # skip ']'
        return text, i
    
    def parse_property(s, i):
        # Parse key: one or more alphabetic characters
        start = i
        while i < len(s) and s[i].isalpha():
            i += 1
        if i == start:
            raise ValueError("properties without delimiter")
        
        key = s[start:i]
        
        if not key.isupper():
            raise ValueError("property must be in uppercase")
        
        # Parse values: one or more [text]
        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)
        
        if not values:
            raise ValueError("properties without delimiter")
        
        return key, values, i
    
    def parse_node(s, i):
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1  # skip ';'
        
        properties = {}
        children = []
        
        # Parse properties
        while i < len(s) and s[i].isalpha() and s[i].isupper():
            key, values, i = parse_property(s, i)
            properties[key] = values
        
        # Parse child trees
        while i < len(s) and s[i] == '(':
            child, i = parse_tree(s, i)
            children.append(child)
        
        return SgfTree(properties, children), i
    
    def parse_tree(s, i):
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1  # skip '('
        
        # Check for empty tree
        if i < len(s) and s[i] == ')':
            raise ValueError("tree with no nodes")
        
        # Parse first node
        node, i = parse_node(s, i)
        
        # Check for ')'
        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1  # skip ')'
        
        return node, i
    
    tree, i = parse_tree(input_string, 0)
    
    if i != len(input_string):
        raise ValueError("tree missing")
    
    return tree
```

Wait, I need to think about one more thing. In `parse_node`, after parsing properties, I check for `(` to parse child trees. But what if after properties, the next character is something unexpected (not `(`, not `)`, not `;`)? 

For example: `(;FF[4]garbage)`. After parsing FF[4], the next char is `g`. It's not `(` so we don't enter the child tree loop. Then we return to `parse_tree` which expects `)`. But `g` is not `)`, so we'd get "tree missing". That seems reasonable.

But wait, what about `(;FF[4]x)` where `x` is lowercase? After parsing FF[4], we see `x`. It's alpha and not upper, so we don't enter the property loop. It's not `(`, so we don't enter the child tree loop. We return to parse_tree which expects `)`. `x` is not `)`, so "tree missing". Hmm, but maybe it should be "property must be in uppercase"? 

Actually, I think the issue is: when should we detect that a lowercase letter is where a property should be? Let me reconsider.

In `parse_node`, after `;`, we have a sequence of:
- properties (each starting with uppercase letter)
- child trees (each starting with `(`)
- end (next is `)` or `;`)

If we see a lowercase letter, it's ambiguous - it could be the start of a bad property name. I think for the purposes of this exercise, the tests probably won't have this ambiguous case. The "property must be in uppercase" error would be triggered when we're explicitly trying to parse a property key and it's not uppercase.

Let me adjust: in the property loop in `parse_node`, I'll check if the next char is a letter (upper or lower). If it's a letter but not uppercase, raise "property must be in uppercase". If it's not a letter and not `(`, we just stop.

```python
def parse_node(s, i):
    if i >= len(s) or s[i] != ';':
        raise ValueError("tree with no nodes")
    i += 1  # skip ';'
    
    properties = {}
    children = []
    
    # Parse properties
    while i < len(s) and s[i].isalpha():
        if not s[i].isupper():
            raise ValueError("property must be in uppercase")
        key, values, i = parse_property(s, i)
        properties[key] = values
    
    # Parse child trees
    while i < len(s) and s[i] == '(':
        child, i = parse_tree(s, i)
        children.append(child)
    
    return SgfTree(properties, children), i
```

This way, if we see a lowercase letter where a property is expected, we raise the appropriate error.

But wait, what about `parse_property` itself? If we call it and the key turns out to be mixed case (like `Ff`), we'd read the whole `Ff` as the key (since both are alpha), then check `isupper()` and it fails. That's fine.

Actually, there's a subtle issue. In my `parse_node`, I check `s[i].isalpha()` and `s[i].isupper()` before calling `parse_property`. But in `parse_property`, I also read the key. Let me make sure they're consistent.

In `parse_node`:
```python
while i < len(s) and s[i].isalpha():
    if not s[i].isupper():
        raise ValueError("property must be in uppercase")
    key, values, i = parse_property(s, i)
    properties[key] = values
```

In `parse_property`:
```python
start = i
while i < len(s) and s[i].isalpha():
    i += 1
key = s[start:i]
if not key.isupper():
    raise ValueError("property must be in uppercase")
```

The `parse_node` check is a pre-check that catches the first character. The `parse_property` check catches mixed case. Both should work.

Actually, I realize there might be an issue. What if the key is `FF` and then the next char is a digit like `4`? In `parse_property`, the key would be `FF` (stops at `4`), then we look for `[` but find `4`. No values → "properties without delimiter". That seems right.

What about `F4`? In `parse_node`, `F` is alpha and upper, so we call `parse_property`. In `parse_property`, we read `F` (stops at `4` since `4` is not alpha). Key = `F`. Then we look for `[` but find `4`. No values → "properties without delimiter". OK.

What about `fF`? In `parse_node`, `f` is alpha but not upper → "property must be in uppercase". Good.

I think this is solid. Let me also think about whether `parse_tree` needs to handle the case where after `(`, the next char is not `;`. For example `(FF[4])` - no `;`. In `parse_tree`, after `(`, we check if next is `)` (empty tree). If not, we call `parse_node`. In `parse_node`, we check if next is `;`. `F` is not `;` → "tree with no nodes". Hmm, but is that the right error? The tree has content but no proper node marker. I think "tree with no nodes" is appropriate since there's no `;` to mark a node.

Actually wait, let me reconsider. `(FF[4])` - this is a tree with no nodes (no `;`). The error "tree with no nodes" makes sense.

What about `(;FF[4` (missing `)`)? In `parse_tree`, after parsing the node, we look for `)`. We reach end of string. → "tree missing". That makes sense.

I think my solution is good. Let me also double-check the text parsing with an example:

Input: `(;C[Hello\ World])`
The string passed to parse is: `(;C[Hello\ World])`
Wait, in Python, if the test has `"(;C[Hello\\ World])"`, the actual string is `(;C[Hello\ World])`.

The text between `[` and `]` is: `Hello\ World`
Parsing:
- `H` → `H`
- `e` → `e`
- `l` → `l`
- `l` → `l`
- `o` → `o`
- `\` → escape, next is ` ` (space, whitespace other than newline) → ` `
- ` ` → ` ` (whitespace, converted to space)
- `W` → `W`
- ...

Result: `Hello  World` (two spaces)

Input: `"(;C[Hello\\\\nWorld])"` in Python source → actual string: `(;C[Hello\\nWorld])`
Wait no. In Python, `"\\n"` is the two-character string `\n` (backslash followed by n). And `"\n"` is a newline character.

So if the test has `"(;C[Hello\\nWorld])"`, the actual string passed is `(;C[Hello\nWorld])` where `\n` is a literal backslash followed by 'n'.

Parsing the text `Hello\nWorld`:
- `H`, `e`, `l`, `l`, `o` → `Hello`
- `\` → escape, next is `n` (non-whitespace) → `n`
- `W`, `o`, `r`, `l`, `d` → `World`

Result: `HellonWorld`

And if the test has `"(;C[Hello\nWorld])"` (with actual newline), the actual string is `(;C[Hello<newline>World])`.

Parsing:
- `H`, `e`, `l`, `l`, `o` → `Hello`
- `\n` (actual newline, not after backslash) → `\n`
- `W`, `o`, `r`, `l`, `d` → `World`

Result: `Hello\nWorld` (with actual newline)

And `"(;C[Hello\\\nWorld])"` in Python → actual string: `(;C[Hello\<newline>World])`

Parsing:
- `H`, `e`, `l`, `l`, `o` → `Hello`
- `\` → escape, next is `\n` (newline) → removed
- `W`, `o`, `r`, `l`, `d` → `World`

Result: `HelloWorld`

OK I think my parser handles all these correctly.

One more thing: the problem says "Be careful not to get confused between: The string as it is represented in a string literal in the tests / The string that is passed to the SGF parser". This is just a reminder about Python string escaping. My parser works on the actual string, so it should be fine.

Let me finalize my solution. I'll also make sure to handle the edge case where `parse_text` reaches the end of string without finding `]` - in that case, the `parse_value` function will catch it because after `parse_text` returns, we check for `]`.

Wait, actually there's a subtle bug. In `parse_text`, if we reach the end of the string, we just stop. Then in `parse_value`, we check `if i >= len(s) or s[i] != ']'`. If we reached end of string, `i >= len(s)` is True, so we raise "properties without delimiter". Good.

Let me also make sure the `SgfTree` class is kept exactly as given (the `__eq__` and `__ne__` methods).

I think my solution is complete. Let me write it out cleanly.


## Attempt 2: FAIL 6/23 

### Answer



Looking at the failing tests, the issue is that my `parse_node` function only looks for `(` (trees) as children, but in SGF, `;` also starts a child node. For example, `(;FF[4];B[aa])` has the `;B[aa]` as a child node of the root, not a separate tree.

I need to handle both `;` and `(` in the child loop of `parse_node`, and also properly handle the property key validation (reading all alpha chars, then checking if uppercase).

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
        for child, other_child in zip(self.children, other_child):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")

    if input_string[0] != '(':
        raise ValueError("tree missing")

    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i

    def parse_value(s, i):
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1
        return text, i

    def parse_property(s, i):
        start = i
        while i < len(s) and s[i].isalpha():
            i += 1
        if i == start:
            raise ValueError("properties without delimiter")

        key = s[start:i]

        if not key.isupper():
            raise ValueError("property must be in uppercase")

        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)

        if not values:
            raise ValueError("properties without delimiter")

        return key, values, i

    def parse_node(s, i):
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1

        properties = {}
        children = []

        while i < len(s) and s[i].isalpha():
            key, values, i = parse_property(s, i)
            properties[key] = values

        while i < len(s) and (s[i] == ';' or s[i] == '('):
            if s[i] == ';':
                child, i = parse_node(s, i)
                children.append(child)
            else:
                child, i = parse_tree(s, i)
                children.append(child)

        return SgfTree(properties, children), i

    def parse_tree(s, i):
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1

        if i >= len(s) or s[i] == ')':
            raise ValueError("tree with no nodes")

        node, i = parse_node(s, i)

        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1

        return node, i

    tree, i = parse_tree(input_string, 0)

    if i != len(input_string):
        raise ValueError("tree missing")

    return tree
```

### Test output

```
~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 949, in assertEqual
    assertion_func(first, second, msg=msg)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 939, in _baseAssertEqual
    if not first == second:
           ^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 19, in __eq__
    for child, other_child in zip(self.children, other_child):
                                                 ^^^^^^^^^^^
UnboundLocalError: cannot access local variable 'other_child' where it is not associated with a value

======================================================================
ERROR: test_within_property_values_newlines_remain_as_newlines (sgf_parsing_test.SgfParsingTest.test_within_property_values_newlines_remain_as_newlines)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 99, in test_within_property_values_newlines_remain_as_newlines
    self.assertEqual(parse(input_string), expected)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 949, in assertEqual
    assertion_func(first, second, msg=msg)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 939, in _baseAssertEqual
    if not first == second:
           ^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 19, in __eq__
    for child, other_child in zip(self.children, other_child):
                                                 ^^^^^^^^^^^
UnboundLocalError: cannot access local variable 'other_child' where it is not associated with a value

======================================================================
ERROR: test_within_property_values_whitespace_characters_such_as_tab_are_converted_to_spaces (sgf_parsing_test.SgfParsingTest.test_within_property_values_whitespace_characters_such_as_tab_are_converted_to_spaces)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/private./sgf_parsing_test.py", line 94, in test_within_property_values_whitespace_characters_such_as_tab_are_converted_to_spaces
    self.assertEqual(parse(input_string), expected)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 949, in assertEqual
    assertion_func(first, second, msg=msg)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/python@3.15/3.15.2/Frameworks/Python.framework/Versions/3.15/lib/python3.15/unittest/case.py", line 939, in _baseAssertEqual
    if not first == second:
           ^^^^^^^^^^^^^^^
  File "/private./sgf_parsing.py", line 19, in __eq__
    for child, other_child in zip(self.children, other_child):
                                                 ^^^^^^^^^^^
UnboundLocalError: cannot access local variable 'other_child' where it is not associated with a value

----------------------------------------------------------------------
Ran 23 tests in 0.003s

FAILED (errors=17)

```

### Reasoning

Let me analyze the failing tests:

1. `test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped` - This test likely has a property value containing `[` that shouldn't need escaping. My parser stops at `]` when parsing text, but if there's a `[` inside the value, it's just a regular character. The issue is that my `parse_text` function stops at `]`, but what if the value contains `[` characters? Actually, looking more carefully, the issue is that `[` inside a property value is just a regular character - it doesn't need escaping. But my parser should handle this fine since I'm just looking for `]` to end the value.

Wait, let me re-read. The test says "opening bracket within property value doesn't need to be escaped". So the input might be something like `(;FF[4]C[hello [world]])`. The `[` inside the value is just a regular character, and the value ends at the first `]`. But wait, that would make the value `hello [world` which seems wrong.

Actually, looking at the SGF spec more carefully - in SGF, the only special character in a text value is `]` which terminates the value, and `\` which is the escape character. So `[` and `(` and `)` and `;` inside a property value are all just regular characters.

The problem with my current parser is in `parse_node`. After parsing properties, I check for `(` to start a child node. But what if a property value contains `(`? My `parse_text` function handles this correctly - it just reads characters until `]`. So the value would correctly include `(`.

Wait, let me look at the actual issue. The error is "tree missing" raised at line 119 in `parse_tree`. This means after parsing the node, `i` doesn't point to `)`.

Let me think about what's happening. Let's say the input is `(;FF[4]C[hello (world)])`. 

- `parse_tree` skips `(`, calls `parse_node`
- `parse_node` skips `;`
- Parses property `FF` with value `4`
- Parses property `C` with value `hello (world)` - the `(` is just a regular character in the text
- After parsing properties, `i` points to `)`
- The while loop `while i < len(s) and s[i] == '('` doesn't execute
- Returns the node and `i` pointing to `)`
- Back in `parse_tree`, checks `s[i] == ')'` - yes, skips it
- Returns

That should work. Let me think about what test inputs would cause the issue.

For `test_two_nodes`, the input is probably something like `(;FF[4];B[aa])` - wait, that's one node. Two nodes would be `(;FF[4];B[aa];W[ab])` - no, that's still one node with two properties.

Actually, "two nodes" might mean `(;FF[4];B[aa])` where the root has FF and B[aa] is a child? No, that doesn't make sense either.

Wait, let me reconsider. In SGF, `;` starts a new node. So `(;FF[4];B[aa])` is a tree with a root node (FF[4]) that has one child (B[aa]).

Let me trace through my parser for `(;FF[4];B[aa])`:
- `parse_tree`: skip `(`, i=1
- `parse_node`: skip `;`, i=2
- Parse property: `FF`, value `4`, i=6 (after `]`)
- Next char is `;` - not alpha, so property loop ends
- Check for `(` - it's `;`, so no children
- Return node, i=6
- Back in `parse_tree`: s[6] is `;`, not `)`. ERROR!

Ah, I see the problem! After parsing the first node's properties, the next character is `;` which starts a child node, not a new tree. My parser only looks for `(` after properties to find children, but in SGF, `;` also starts a child node!

In SGF:
- `(` starts a tree (which contains nodes)
- `;` starts a node
- A node can be followed by more nodes (siblings/children) or trees (variations)

So the structure is:
- tree = '(' node+ ')'
- node = ';' property* (node | tree)*

Wait, let me re-read the SGF spec. In SGF:
- A tree is `(` followed by one or more nodes, followed by `)`
- A node is `;` followed by zero or more properties, followed by zero or more (nodes or trees)

So `(;FF[4];B[aa])` means:
- Tree starts with `(`
- First node: `;FF[4]`
- Second node (child of first): `;B[aa]`
- Tree ends with `)`

So in `parse_node`, after parsing properties, I need to look for BOTH `;` (next node) AND `(` (next tree) as children!

Let me fix the `parse_node` function:

```python
def parse_node(s, i):
    if i >= len(s) or s[i] != ';':
        raise ValueError("tree with no nodes")
    i += 1  # skip ';'

    properties = {}
    children = []

    while i < len(s) and s[i].isalpha() and s[i].isupper():
        key, values, i = parse_property(s, i)
        properties[key] = values

    while i < len(s) and (s[i] == ';' or s[i] == '('):
        if s[i] == ';':
            child, i = parse_node(s, i)
            children.append(child)
        else:
            child, i = parse_tree(s, i)
            children.append(child)

    return SgfTree(properties, children), i
```

Wait, but I also need to handle the case where a property key is not uppercase. Let me check - the test `test_parentheses_in_property_value_don_t_need_to_be_escaped` - this would be something like `(;FF[4]C[hello (world)])`. The `(` and `)` inside the value are just regular characters. My `parse_text` handles this correctly since it only stops at `]` or handles `\`.

And `test_semicolon_in_property_value_doesn_t_need_to_be_escaped` - something like `(;FF[4]C[hello;world])`. The `;` inside the value is just a regular character. My `parse_text` handles this correctly.

And `test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped` - something like `(;FF[4]C[hello[world])`. The `[` inside the value is just a regular character. My `parse_text` handles this correctly since it only stops at `]`.

Wait, but if the value is `hello[world]`, then the `[` is just a character and the first `]` ends the value. So the value would be `hello[world`. That seems right for SGF.

Actually wait - let me re-read. "opening bracket within property value doesn't need to be escaped". So the input might be `(;FF[4]C[hello[world]])`. The value would be `hello[world` (ending at the first `]`), and then the remaining `]` would be... hmm, that would be a problem.

Actually no. In SGF, the value is delimited by `[` and `]`. The first `]` (that's not escaped) terminates the value. So `C[hello[world]]` would be: key=C, value=`hello[world`, and then the extra `]` would be unexpected.

Hmm, but the test name says "doesn't need to be escaped" - meaning you don't need to escape `[` inside a value. So the test input probably has something like `C[hello[world]]` and expects the value to be `hello[world]`? No, that doesn't work with SGF rules.

Wait, let me reconsider. Maybe the test input is `(;FF[4]C[hello[world]])` and the expected value is `hello[world` (the first `]` ends the value, the second `]` is... no that doesn't work either).

Actually, I think the test might be simpler. Let me think about what would cause my parser to fail with "tree missing".

The issue is clearly that my `parse_node` doesn't handle `;` as starting a child node. Let me fix that.

For `test_two_nodes` - input like `(;FF[4];B[aa])` - my parser fails because after parsing `FF[4]`, it sees `;` but doesn't know what to do with it.

Let me also reconsider the property parsing. The condition `while i < len(s) and s[i].isalpha()` - I should also check that it's uppercase. Actually, let me look at what happens if a property value contains `;` - like `C[hello;world]`. My `parse_text` reads until `]`, so it correctly reads `hello;world`. Then `i` points past the `]`. The next character might be `;` (starting a new node) or `(` (starting a tree) or `)` (ending the tree).

OK so the main fix is: in `parse_node`, after parsing properties, look for `;` or `(` to find children.

Let me also make sure the property key parsing is correct. The key is one or more uppercase letters. Let me use `s[i].isalpha() and s[i].isupper()` which is the same as just `s[i].isupper()` for ASCII, but let me keep it safe.

Actually wait - what about the check in `parse_node` for properties? I have:
```python
while i < len(s) and s[i].isalpha():
    if not s[i].isupper():
        raise ValueError("property must be in uppercase")
    key, values, i = parse_property(s, i)
    properties[key] = values
```

But in `parse_property`, I also check for uppercase. Let me simplify - just check `s[i].isalpha() and s[i].isupper()` in the while condition, and let `parse_property` handle the actual parsing.

Actually, there's a subtle issue. What if the key starts with an uppercase letter but the next character is lowercase? Like `FFf[4]`? In SGF, keys must be all uppercase. So I should check that the entire key is uppercase.

Let me restructure `parse_property`:
1. Read the key (one or more uppercase letters)
2. If no key found, error
3. If key contains non-uppercase, error
4. Parse one or more values
5. If no values, error

Let me rewrite the solution:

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
        for child, other_child in zip(self.children, other_child):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")

    if input_string[0] != '(':
        raise ValueError("tree missing")

    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass  # newline after backslash is removed
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i

    def parse_value(s, i):
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1  # skip '['
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1  # skip ']'
        return text, i

    def parse_property(s, i):
        start = i
        while i < len(s) and s[i].isalpha() and s[i].isupper():
            i += 1
        if i == start:
            raise ValueError("properties without delimiter")

        key = s[start:i]

        if not key.isupper():
            raise ValueError("property must be in uppercase")

        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)

        if not values:
            raise ValueError("properties without delimiter")

        return key, values, i

    def parse_node(s, i):
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1  # skip ';'

        properties = {}
        children = []

        while i < len(s) and s[i].isalpha() and s[i].isupper():
            key, values, i = parse_property(s, i)
            properties[key] = values

        while i < len(s) and (s[i] == ';' or s[i] == '('):
            if s[i] == ';':
                child, i = parse_node(s, i)
                children.append(child)
            else:
                child, i = parse_tree(s, i)
                children.append(child)

        return SgfTree(properties, children), i

    def parse_tree(s, i):
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1  # skip '('

        if i >= len(s) or s[i] == ')':
            raise ValueError("tree with no nodes")

        node, i = parse_node(s, i)

        # After the first node, there might be more nodes or trees
        while i < len(s) and (s[i] == ';' or s[i] == '('):
            if s[i] == ';':
                node, i = parse_node(s, i)
            else:
                node, i = parse_tree(s, i)

        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1  # skip ')'

        return node, i

    tree, i = parse_tree(input_string, 0)

    if i != len(input_string):
        raise ValueError("tree missing")

    return tree
```

Wait, I need to think about this more carefully. In SGF, a tree is `(` nodes `)`. The nodes inside a tree are sequential - each subsequent node is a child of the previous one. So `(;A;B;C)` is a tree where A is the root, B is A's child, and C is B's child.

But wait, that's not right either. Let me re-read the SGF spec.

From the SGF spec:
- tree = '(' node+ ')'
- node = ';' property* (node | tree)*

So a tree contains one or more nodes. The first node in a tree is at the "top" level of that tree. Subsequent nodes in the same tree are children of the previous node.

So `(;FF[4];B[aa])` is a tree with:
- Node 1: FF[4] (this is the root of the tree)
- Node 2: B[aa] (this is a child of node 1)

And `(;FF[4](;B[aa])(;B[bb]))` is a tree with:
- Node 1: FF[4] (root)
  - Tree 1: B[aa] (child of node 1)
  - Tree 2: B[bb] (child of node 1)

So in my `parse_tree`, after parsing the first node, I should continue parsing more nodes (which become children of the last parsed node) or trees (which also become children of the last parsed node).

Wait, but that means the tree's "root" is actually the first node, and subsequent nodes in the tree are children. Let me reconsider.

Actually, I think the way to think about it is:
- A tree `(...)` contains a sequence of nodes
- The first node is the "root" of the tree
- Each subsequent node in the sequence is a child of the immediately preceding node

So `(;A;B;C)` means:
- A is the root
- B is a child of A
- C is a child of B

The tree's top-level node is A (with B as its child, and C as B's child).

Hmm, but that's a bit odd. Let me look at the example again:

```
(;FF[4]C[root]SZ[19];B[aa];W[ab])
```

This is described as:
- Root node: FF[4], C[root], SZ[19]
  - Child: B[aa]
    - Child: W[ab]

So yes, `;B[aa]` is a child of the previous node, and `;W[ab]` is a child of `;B[aa]`.

So in `parse_tree`:
1. Skip `(`
2. Parse first node
3. While next is `;` or `(`:
   - If `;`: parse node, it becomes a child of the last node
   - If `(`: parse tree, it becomes a child of the last node
4. Expect `)`

Wait, but if I'm parsing a node and it has children (via `;` or `(`), those children are already handled in `parse_node`. So in `parse_tree`, after the first node, additional `;` nodes would be... hmm.

Actually, I think the issue is: in `parse_node`, after properties, I look for `;` or `(` to find children. But in `parse_tree`, after the first node, I also look for `;` or `(`. These would be the same thing!

Wait no. Let me think again. In SGF:
- `;A;B` means node A followed by node B, where B is a child of A.
- `;A(;B)` means node A with a child tree containing node B.

So in a tree `(;A;B;C)`:
- The tree contains nodes A, B, C
- A is the root of the tree
- B is a child of A
- C is a child of B

The way to parse this:
1. `parse_tree` sees `(`, skips it
2. Calls `parse_node` for `;A`
   - In `parse_node`, after properties of A, it sees `;B`
   - It parses `;B` as a child of A
   - In that `parse_node` for B, after properties of B, it sees `;C`
   - It parses `;C` as a child of B
   - After C, it sees `)` - not `;` or `(`, so stops
   - Returns C node, i at `)`
   - Back in B's parse_node, i is at `)` - not `;` or `(`, so stops
   - Returns B node (with C as child), i at `)`
   - Back in A's parse_node, i is at `)` - not `;` or `(`, so stops
   - Returns A node (with B as child), i at `)`
3. Back in `parse_tree`, i is at `)`, skip it
4. Return A node

OK so actually, the `parse_node` function already handles the `;` for children. The `parse_tree` function just needs to:
1. Skip `(`
2. Parse the first node (which will consume all subsequent `;` nodes and `(` trees as children/grandchildren/etc.)
3. Expect `)`

Wait, but that's what I had before! The issue was that `parse_node` wasn't handling `;` as a child. Let me re-examine.

In my original code:
```python
def parse_node(s, i):
    ...
    while i < len(s) and s[i] == '(':
        child, i = parse_tree(s, i)
        children.append(child)
    return SgfTree(properties, children), i
```

This only looks for `(` after properties, not `;`. So for `(;FF[4];B[aa])`:
- parse_tree skips `(`
- parse_node skips `;`, parses FF[4], then looks for `(` but finds `;`
- Returns node with i pointing to `;`
- parse_tree checks for `)` but finds `;` → ERROR

So the fix is to also handle `;` in `parse_node`'s child loop. And I should NOT have a separate loop in `parse_tree` for additional nodes, because `parse_node` already handles them.

Wait, but what about `(;FF[4];B[aa])`? After `parse_node` for the first node (FF[4]), it sees `;` and parses `;B[aa]` as a child. Then after B[aa], it sees `)` and stops. Returns the FF[4] node with B[aa] as child, i at `)`. Back in parse_tree, skip `)`. 

And for `(;FF[4](;B[aa])(;B[bb]))`:
- parse_node for FF[4], sees `(`, parses tree `(;B[aa])` as child
- Then sees `(`, parses tree `(;B[bb])` as child
- Then sees `)`, stops
- Returns FF[4] node with two tree children

OK so the fix is simply to add `;` handling in `parse_node`'s child loop. Let me also remove the redundant loop in `parse_tree` (or keep it - it shouldn't hurt since parse_node should have consumed everything).

Actually wait - there's a subtlety. In `parse_tree`, after the first node, could there be more `;` or `(` that weren't consumed by `parse_node`? 

In `parse_node`, the child loop is:
```python
while i < len(s) and (s[i] == ';' or s[i] == '('):
```

This will consume ALL subsequent `;` and `(`. So when `parse_node` returns, the next character should be `)` (end of tree) or something else (error). So in `parse_tree`, after `parse_node` returns, I should just check for `)`.

But wait - what if `parse_node` encounters a `;` that's actually the start of a node in the SAME tree (sibling), not a child? 

Hmm, in SGF, I believe that within a tree, all `;` nodes after the first are children of the previous node. There's no concept of "siblings" at the same level within a single tree. Siblings are represented as separate trees: `(;A(;B)(;C))` - here B and C are siblings (both children of A).

Actually wait, I need to double-check. Let me re-read the SGF spec.

From the SGF spec (sgf4.html):
```
tree = '(' node+ ')'
node = ';' property* (node | tree)*
```

So a tree contains one or more nodes. The grammar says `node+` which means the nodes are sequential within the tree. And a node can have child nodes or child trees.

So `(;A;B;C)` - the tree contains nodes A, B, C. A is first, B is second, C is third. Since B is a node that follows A in the tree, and A's definition allows child nodes, B is a child of A. Similarly C is a child of B.

And `(;A(;B)(;C))` - the tree contains node A. A has two child trees: one with B, one with C. B and C are siblings.

OK so my understanding is correct. The `parse_node` function should handle both `;` and `(` as potential children. And `parse_tree` just needs to parse the first node and then expect `)`.

Let me also think about whether `parse_tree` needs the while loop. After `parse_node` returns, it has consumed all `;` and `(` that follow. So the next char should be `)`. I don't think I need a while loop in `parse_tree`.

But wait - what if the input is `();A`? That would be a tree with no nodes (just `()`), which should raise "tree with no nodes". Let me handle that.

Actually, `();` - the tree is `()` which has no nodes. Then `;A` is outside the tree. This should be an error.

Let me also consider: what if after `parse_node` in `parse_tree`, the next char is `;` or `(`? That would mean `parse_node` didn't consume them. But since `parse_node`'s while loop consumes all `;` and `(`, this shouldn't happen. Unless there's a bug.

Actually, I realize there might be an edge case. What if a property value ends and the next character is `;`? Like `;A[1];B[2]`. In `parse_node`:
- Skip `;`
- Parse property A[1]
- Now i points to `;`
- The property while loop: `s[i].isalpha() and s[i].isupper()` - `;` is not alpha, so loop ends
- The child while loop: `s[i] == ';'` - yes! Parse `;B[2]` as child
- After B[2], i points to... whatever comes next

This is correct!

Now let me also handle the edge case where `parse_tree` is called and the content after `(` is `)` (empty tree) or `;` (has nodes).

Let me write the final solution:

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
        for child, other_child in zip(self.children, other_child):
            if child != other_child:
                return False
        return True

    def __ne__(self, other):
        return not self == other


def parse(input_string):
    if not input_string:
        raise ValueError("tree missing")

    if input_string[0] != '(':
        raise ValueError("tree missing")

    def parse_text(s, i):
        result = []
        while i < len(s) and s[i] != ']':
            if s[i] == '\\':
                i += 1
                if i < len(s):
                    if s[i] == '\n':
                        pass
                    elif s[i].isspace():
                        result.append(' ')
                    else:
                        result.append(s[i])
            elif s[i] == '\n':
                result.append('\n')
            elif s[i].isspace():
                result.append(' ')
            else:
                result.append(s[i])
            i += 1
        return ''.join(result), i

    def parse_value(s, i):
        if i >= len(s) or s[i] != '[':
            raise ValueError("properties without delimiter")
        i += 1
        text, i = parse_text(s, i)
        if i >= len(s) or s[i] != ']':
            raise ValueError("properties without delimiter")
        i += 1
        return text, i

    def parse_property(s, i):
        start = i
        while i < len(s) and s[i].isalpha() and s[i].isupper():
            i += 1
        if i == start:
            raise ValueError("properties without delimiter")

        key = s[start:i]

        values = []
        while i < len(s) and s[i] == '[':
            value, i = parse_value(s, i)
            values.append(value)

        if not values:
            raise ValueError("properties without delimiter")

        return key, values, i

    def parse_node(s, i):
        if i >= len(s) or s[i] != ';':
            raise ValueError("tree with no nodes")
        i += 1

        properties = {}
        children = []

        while i < len(s) and s[i].isalpha() and s[i].isupper():
            key, values, i = parse_property(s, i)
            properties[key] = values

        while i < len(s) and (s[i] == ';' or s[i] == '('):
            if s[i] == ';':
                child, i = parse_node(s, i)
                children.append(child)
            else:
                child, i = parse_tree(s, i)
                children.append(child)

        return SgfTree(properties, children), i

    def parse_tree(s, i):
        if i >= len(s) or s[i] != '(':
            raise ValueError("tree missing")
        i += 1

        if i >= len(s) or s[i] == ')':
            raise ValueError("tree with no nodes")

        node, i = parse_node(s, i)

        if i >= len(s) or s[i] != ')':
            raise ValueError("tree missing")
        i += 1

        return node, i

    tree, i = parse_tree(input_string, 0)

    if i != len(input_string):
        raise ValueError("tree missing")

    return tree
```

Wait, I need to double-check the `parse_property` function. The key must be all uppercase. My while loop `s[i].isalpha() and s[i].isupper()` will stop at the first non-uppercase-alpha character. But what if the key is like `FF` followed by `[`? That works. What if it's `Ff`? The while loop would only read `F` (since `f` is not uppercase), giving key=`F`. Then it would try to parse values starting at `f`, which is not `[`, so it would raise "properties without delimiter".

Hmm, but the expected error for a non-uppercase key is "property must be in uppercase". Let me handle this differently. Let me read all alpha characters for the key, then check if they're all uppercase:

```python
def parse_property(s, i):
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        raise ValueError("properties without delimiter")

    key = s[start:i]

    if not key.isupper():
        raise ValueError("property must be in uppercase")

    values = []
    while i < len(s) and s[i] == '[':
        value, i = parse_value(s, i)
        values.append(value)

    if not values:
        raise ValueError("properties without delimiter")

    return key, values, i
```

And in `parse_node`, the while condition for properties should be:
```python
while i < len(s) and s[i].isalpha():
    key, values, i = parse_property(s, i)
    properties[key] = values
```

This way, if the key is `Ff`, `parse_property` will read `Ff` as the key, check it's not all uppercase, and raise the appropriate error.

But wait, there's a problem. If the key is `Ff` and I'm in the while loop `while i < len(s) and s[i].isalpha()`, I'll enter the loop because `F` is alpha. Then `parse_property` will read `Ff` and raise an error. Good.

But what if the key is `FF` and the next char is `f` (lowercase, not alpha)? The while loop condition checks `s[i].isalpha()` at the start. After parsing `FF[4]`, `i` points to whatever comes after `]`. If it's `f`, then `s[i].isalpha()` is True, so we'd enter the loop again and try to parse a property starting with `f`. That would read `f...` as a key and then check if it's uppercase → error.

Hmm, but actually in valid SGF, after a property value `]`, the next character should be either another property key (uppercase alpha), `;`, `(`, or `)`. So if it's a lowercase alpha, something is wrong.

Actually, I think the safest approach is:
- In `parse_node`, the while condition for properties: `while i < len(s) and s[i].isalpha() and s[i].isupper()`
- In `parse_property`, read all alpha chars as key, check if all uppercase

This way:
- If the next char is uppercase alpha, we enter the property parsing
- If the next char is lowercase alpha, we DON'T enter the property loop (it's not a valid property start), and it'll be handled by the child loop or cause an error

Wait, but then if we have `;Ff[4]`, the `parse_node` would:
- Skip `;`
- Check `s[i].isalpha() and s[i].isupper()` → `F` is alpha and upper → True
- Call `parse_property` which reads `Ff` as key, checks `key.isupper()` → False → raises "property must be in uppercase"

That works!

But what about `;ff[4]`? 
- Skip `;`
- Check `s[i].isalpha() and s[i].isupper()` → `f` is alpha but not upper → False
- Don't enter property loop
- Check child loop: `s[i] == ';' or s[i] == '('` → `f` is neither → False
- Return node with no properties and no children, i still at `f`
- Back in `parse_tree`, check `s[i] == ')'` → `f` is not `)` → raises "tree missing"

Hmm, that's not the right error message. The test expects "property must be in uppercase" for lowercase keys. Let me adjust.

Actually, let me look at what the tests expect. The instructions say:
- "if the tree properties as given are not all in uppercase" → `raise ValueError("property must be in uppercase")`

So I need to detect lowercase property keys and raise that specific error. Let me change the approach:

In `parse_node`:
```python
while i < len(s) and s[i].isalpha():
    key, values, i = parse_property(s, i)
    properties[key] = values
```

And in `parse_property`:
```python
def parse_property(s, i):
    start = i
    while i < len(s) and s[i].isalpha():
        i += 1
    if i == start:
        raise ValueError("properties without delimiter")
    
    key = s[start:i]
    
    if not key.isupper():
        raise ValueError("property must be in uppercase")
    
    values = []
    while i < len(s) and s[i] == '[':
        value, i = parse_value(s, i)
        values.append(value)
    
    if not values:
        raise ValueError("properties without delimiter")
    
    return key, values, i
```

This way, `;ff[4]` would:
- Enter the while loop (f is alpha)
- parse_property reads `ff`, checks isupper → False → raises "property must be in uppercase" ✓

And `;FF[4]` would:
- Enter the while loop (F is alpha)
- parse_property reads `FF`, checks isupper → True
- Parses value `[4]`
- Returns ("FF", ["4"], i_after_])

OK this looks good. Let me finalize.

One more thing - I need to make sure the `parse_tree` function handles the case where after `(`, the next char is `;` (valid) or `)` (empty tree - error). Let me keep the check:

```python
def parse_tree(s, i):
    if i >= len(s) or s[i] != '(':
        raise ValueError("tree missing")
    i += 1

    if i >= len(s) or s[i] == ')':
        raise ValueError("tree with no nodes")

    node, i = parse_node(s, i)

    if i >= len(s) or s[i] != ')':
        raise ValueError("tree missing")
    i += 1

    return node, i
```

This should work. After `parse_node` returns (having consumed all `;` and `(` children), the next char should be `)`.

Let me trace through the failing tests:

1. `test_two_nodes` - probably `(;FF[4];B[aa])`:
   - parse_tree: skip `(`, i=1
   - s[1] is `;`, not `)`, OK
   - parse_node: skip `;`, i=2
   - s[2] is `F` (alpha), enter property loop
   - parse_property: reads `FF`, values: `[4]` → ("FF", ["4"], i=6)
   - i=6, s[6] is `;` (not alpha), exit property loop
   - s[6] is `;`, enter child loop
   - parse_node: skip `;`, i=7
   - s[7] is `B` (alpha), enter property loop
   - parse_property: reads `B`, values: `[aa]` → ("B", ["aa"], i=11)
   - i=11, s[11] is `)` (not alpha), exit property loop
   - s[11] is `)`, not `;` or `(`, exit child loop
   - Return SgfTree({"B": ["aa"]}, []), i=11
   - Back in outer parse_node: children = [B node], i=11
   - s[11] is `)`, not `;` or `(`, exit child loop
   - Return SgfTree({"FF": ["4"]}, [B node]), i=11
   - Back in parse_tree: s[11] is `)`, skip, i=12
   - Return tree, i=12
   - i == len(input_string) (12)? `(;FF[4];B[aa])` has length 12. Yes!
   - ✓

2. `test_opening_bracket_within_property_value_doesn_t_need_to_be_escaped` - probably `(;FF[4]C[hello[world]])`:
   - Wait, that has two `]` at the end. Let me think... `C[hello[world]]` - the value starts at first `[`, reads until first `]` → value is `hello[world`, then the second `]` is... 
   
   Actually, I think the test input might be `(;FF[4]C[hello[world]])` where the expected value for C is `hello[world]`. But in SGF, the first `]` terminates the value. So the value would be `hello[world` and then there's an extra `]`.

   Hmm, let me think differently. Maybe the input is `(;FF[4]C[hello[world]])` and the expected parse is:
   - FF: ["4"]
   - C: ["hello[world"]  (value ends at first `]`)
   - Then there's an extra `]` which would cause an error?

   Actually wait - maybe the test is `(;FF[4]C[hello[world]])` and the expected value is `hello[world]` with the understanding that `[` doesn't need escaping but `]` does. So the input might actually be `(;FF[4]C[hello[world\]])` where the `]` is escaped.

   Hmm, but the test name says "opening bracket within property value doesn't need to be escaped". So the `[` doesn't need escaping. The input probably has a literal `[` in the value. Let me just make sure my parser handles `[` inside a value correctly (it does - it's just a regular character in `parse_text`).

   The issue in my original code was the `;` handling, not the `[` handling. The test was failing because of the `;` issue (tree missing), not because of the `[` in the value.

   Actually wait, let me re-read the error. The error is "tree missing" from `parse_tree`. So the parser is failing to find the closing `)`. This could happen if:
   - The value parsing consumes too much or too little
   - The `;` after the value isn't handled

   For `(;FF[4]C[hello[world]])`:
   - parse_tree: skip `(`, i=1
   - parse_node: skip `;`, i=2
   - Parse FF[4]: i goes to 6
   - s[6] is `C` (alpha), parse C: 
     - parse_property reads key `C`, then parse_value: skip `[`, parse_text reads `hello[world` (stops at first `]`), skip `]`, i is now at the second `]`
     - Wait, `C[hello[world]]` - the `[` after C, then text `hello[world`, then first `]`, then second `]`
     - After parse_value, i points to the second `]`
     - Back in parse_property, check `s[i] == '['` → `]` is not `[`, so values loop ends
     - Return ("C", ["hello[world"], i_at_second_])
   - i is at second `]` (position 19 in `(;FF[4]C[hello[world]])`)
   - s[i] is `]`, not alpha, exit property loop
   - s[i] is `]`, not `;` or `(`, exit child loop
   - Return node, i at second `]`
   - Back in parse_tree: s[i] is `]`, not `)` → ERROR "tree missing"

   Hmm, so this would still fail! The issue is that `C[hello[world]]` has the value `hello[world` (ending at first `]`), and then there's an extra `]`.

   Wait, maybe I'm miscounting. Let me be more careful.
   
   `(;FF[4]C[hello[world]])`
    0123456789...
   
   `(` - 0
   `;` - 1
   `F` - 2
   `F` - 3
   `[` - 4
   `4` - 5
   `]` - 6
   `C` - 7
   `[` - 8
   `h` - 9
   `e` - 10
   `l` - 11
   `l` - 12
   `o` - 13
   `[` - 14
   `w` - 15
   `o` - 16
   `r` - 17
   `l` - 18
   `d` - 19
   `]` - 20
   `]` - 21
   `)` - 22

   So parse_text starting at i=9: reads `h`, `e`, `l`, `l`, `o`, `[`, `w`, `o`, `r`, `l`, `d`, stops at `]` (i=20). Returns "hello[world", i=20.
   parse_value: skip `]` at i=20, i=21.
   Back in parse_property: s[21] is `]`, not `[`, values loop ends.
   Return ("C", ["hello[world"], 21).
   
   Back in parse_node: s[21] is `]`, not alpha, exit property loop.
   s[21] is `]`, not `;` or `(`, exit child loop.
   Return node, i=21.
   
   Back in parse_tree: s[21] is `]`, not `)` → ERROR!

   So this test would still fail! The issue is that the input `C[hello[world]]` is ambiguous - is the value `hello[world` (with an extra `]`) or `hello[world]` (with `[` not needing escape)?

   In SGF, the value is delimited by `[` and `]`. The first unescaped `]` terminates the value. So `C[hello[world]]` means:
   - Key: C
   - Value: `hello[world` (terminated by first `]`)
   - Then there's an extra `]` which is invalid

   Unless... the test expects that `[` inside a value doesn't need escaping, meaning the parser should handle nested brackets? No, that's not how SGF works.

   Let me reconsider. Maybe the test input is different from what I'm guessing. Maybe it's `(;FF[4]C[hello [world]])` with a space, or maybe it's `(;C[foo[bar]])` where the expected value is `foo[bar` and the extra `]` is part of the tree structure?

   Actually, I bet the test input is something like `(;FF[4]C[hello[world]])` and the expected tree has C with value `hello[world]`. This would mean the parser should NOT stop at the first `]` if there's a matching `[` before it... but that's not how SGF works!

   Wait, let me re-read the problem statement: "All property values will be the SGF Text type." And for SGF Text: the value is between `[` and `]`, with `\` as escape. There's no nesting of brackets.

   Hmm, let me look at this from a different angle. What if the test input is actually `(;FF[4]C[hello[world]])` and the expected value for C is `hello[world` (not `hello[world]`)? And the extra `]` before `)` is just... not there?

   Wait, `(;FF[4]C[hello[world]])` - let me count the brackets:
   - `[4]` - matched pair
   - `[hello[world]]` - the outer `[` matches the last `]`, and the inner `[` matches the first `]`
   
   Oh! I see. If we think of it as nested brackets: `[hello[world]]` - the outer pair is `[hello[world]` and `]`, and the inner pair is `[world]`. But in SGF, there's no nesting! The first `]` terminates the value.

   I think the test might actually have the input as a Python string where the brackets are part of the SGF structure, not the value. Like maybe the test is:
   ```python
   input_string = "(;FF[4]C[hello[world]])"
   ```
   And the expected value for C is `hello[world` (the `[` is just a regular character in the text).

   But then the parser would see: C, `[`, text=`hello[world`, `]`, then `]`, then `)`. The extra `]` would cause an error.

   Unless... the test expects the value to be `hello[world]` and the parser should handle `[` as a non-terminating character (which it already does) AND the `]` that terminates the value is the LAST `]` (not the first)?

   No, that's not how SGF works. In SGF, the first unescaped `]` terminates the value.

   I'm confused. Let me just focus on making the parser work correctly according to the SGF spec and see if the tests pass. The key issue from the error output is that my parser raises "tree missing" for these tests. The most likely cause is the `;` handling issue I identified.

   Actually, you know what, let me reconsider. What if the test input for "opening bracket within property value doesn't need to be escaped" is something like:
   ```
   (;FF[4]C[hello[world]])
   ```
   And the expected parse is:
   - Root node with FF=["4"] and C=["hello[world"]
   
   In this case, after parsing C's value (which is `hello[world`), i points to the second `]`. Then:
   - Not alpha, not `;`, not `(` → exit loops
   - Back in parse_tree: s[i] is `]`, not `)` → ERROR

   This would still fail. Unless the test input doesn't have the double `]`.

   Let me think about what input would make sense for "opening bracket within property value doesn't need to be escaped":
   - `(;FF[4]C[hello[world])` - here the value is `hello[world` and the `)` ends the tree. This makes sense! The `[` in the value doesn't need escaping, and there's only one `]` (the one that terminates the value).

   Let me count: `(;FF[4]C[hello[world])`
   - `(` `;` `F` `F` `[` `4` `]` `C` `[` `h` `e` `l` `l` `o` `[` `w` `o` `r` `l` `d` `]` `)`
   
   parse_text for C's value: starts after `[` (i=9), reads `h,e,l,l,o,[,w,o,r,l,d`, stops at `]` (i=21). Value = `hello[world`. i=21.
   parse_value: skip `]`, i=22.
   Back in parse_property: s[22] is `)`, not `[`, values loop ends.
   Return ("C", ["hello[world"], 22).
   
   Back in parse_node: s[22] is `)`, not alpha, exit property loop.
   s[22] is `)`, not `;` or `(`, exit child loop.
   Return node, i=22.
   
   Back in parse_tree: s[22] is `)`, skip, i=23.
   i=23 == len("  (;FF[4]C[hello[world])") which is 23. ✓!

   So the test input is probably `(;FF[4]C[hello[world])` (with single `]` before `)`). My parser should handle this correctly!

   The issue was just the `;` handling. Let me verify with the other tests:

   `test_parentheses_in_property_value_don_t_need_to_be_escaped` - probably `(;FF[4]C[hello (world)])` or `(;FF[4]C[hello (world])`:
   - If `(;FF[4]C[hello (world)])`: value is `hello (world)` (the `(` and `)` are just chars), then `]` ends value, then `)` ends tree.
   - If `(;FF[4]C[hello (world])`: value is `hello (world`, then `]` ends value, then `)` ends tree.
   
   Either way, my parser handles `(` and `)` in text correctly (they're just regular characters). The issue was the `;` handling.

   `test_semicolon_in_property_value_doesn_t_need_to_be_escaped` - probably `(;FF[4]C[hello;world])`:
   - Value is `hello;world` (the `;` is just a char in text), then `]` ends value, then `)` ends tree.
   - My parse_text handles `;` as a regular character. ✓

   So all four failing tests should be fixed by adding `;` handling in `parse_node`'s child loop!

   Let me write the final solution.

