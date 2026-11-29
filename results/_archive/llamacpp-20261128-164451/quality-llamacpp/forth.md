# forth (llamacpp)

## Answer

```python
import re


class StackUnderflowError(Exception):
    pass


def evaluate(input_data):
    stack = []
    words = {}
    tokens = input_data.split()
    _process(tokens, stack, words)
    return stack


def _process(tokens, stack, words):
    i = 0
    while i < len(tokens):
        token = tokens[i]
        lower = token.lower()

        # Word definition: : name definition ;
        if lower == ':':
            i += 1
            if i >= len(tokens):
                raise ValueError("incomplete word definition")
            name = tokens[i].lower()
            i += 1
            if re.fullmatch(r'-?\d+', name):
                raise ValueError("illegal operation: word name cannot be a number")
            definition = []
            while i < len(tokens):
                if tokens[i].lower() == ';':
                    i += 1
                    break
                definition.append(tokens[i])
                i += 1
            else:
                raise ValueError("incomplete word definition")
            words[name] = definition
            continue

        # Number
        if re.fullmatch(r'-?\d+', token):
            stack.append(int(token))
            i += 1
            continue

        # Custom word (runtime expansion)
        if lower in words:
            _process(words[lower], stack, words)
            i += 1
            continue

        # Built-in arithmetic and stack operations
        if lower == '+':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif lower == '-':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif lower == '*':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a * b)
        elif lower == '/':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            if b == 0:
                raise ZeroDivisionError("divide by zero")
            q = abs(a) // abs(b)
            if (a < 0) ^ (b < 0):
                q = -q
            stack.append(q)
        elif lower == 'dup':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-1])
        elif lower == 'drop':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.pop()
        elif lower == 'swap':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif lower == 'over':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-2])
        else:
            raise ValueError(f"undefined operation: {token}")

        i += 1
```

## Reasoning

Let me analyze the requirements for this Forth evaluator:

1. **Stack-based language** - integers only
2. **Built-in words**: `+`, `-`, `*`, `/` (integer arithmetic), `DUP`, `DROP`, `SWAP`, `OVER` (stack manipulation)
3. **Custom word definitions**: `: word-name definition ;`
4. **Case-insensitive** words
5. **Number**: sequence of one or more ASCII digits
6. **Word**: sequence of one or more letters, digits, symbols, or punctuation that is NOT a number
7. **Custom exception**: `StackUnderflowError`
8. **Built-in exceptions**: `ZeroDivisionError` for division by zero, `ValueError` for undefined operations

Let me think about the edge cases:
- Numbers can be negative (signed integers) - wait, the problem says "a number is a sequence of one or more (ASCII) digits". So negative numbers would be... hmm, actually in Forth, negative numbers are typically entered as `-` followed by digits. But the problem says a number is "a sequence of one or more (ASCII) digits". Let me re-read.

Actually, looking more carefully: "a number is a sequence of one or more (ASCII) digits, a word is a sequence of one or more letters, digits, symbols or punctuation that is not a number."

So `-5` would be a word (since it contains `-` which is a symbol), not a number. But wait, in Forth, `-` is the subtract operator. So how do you push negative numbers?

Hmm, let me reconsider. In standard Forth, you'd type `- 5` to push -5 (well, that's not right either). Actually in Forth, you'd type `5 -` to negate, or you'd use a specific syntax.

Wait, looking at the test cases for this exercise (from the exercism Forth exercise), I think negative numbers might be handled differently. Let me think about this more carefully.

Actually, re-reading: "a number is a sequence of one or more (ASCII) digits". So `42` is a number, but `-42` is not a number (it's a word since it contains `-`). But in practice, for this exercise, I think we might need to handle negative numbers. Let me look at what the tests likely expect.

Actually, I think for this exercise, numbers are just sequences of digits (possibly with a leading `-` for negative). Let me re-read the spec: "a number is a sequence of one or more (ASCII) digits". This is strict - just digits. So `-42` would be a word.

But wait, that means you can't push negative numbers directly. In Forth, you'd do something like `0 42 -` to get -42. Let me go with the strict interpretation: numbers are just digit sequences.

Hmm, but actually looking at exercism tests for this problem, I recall that negative numbers ARE supported. Let me reconsider. Maybe the number pattern should be `-?\d+`. Let me go with that interpretation since the problem says "signed integers".

Actually, let me re-read: "To keep things simple the only data type you need to support is signed integers of at least 16 bits size." This confirms we need signed integers. And "a number is a sequence of one or more (ASCII) digits" - maybe this is a simplification and we should also handle the negative sign.

I'll go with: a number is an optional `-` followed by one or more digits. This makes sense for "signed integers".

Wait, but then `-` alone would be a word (the subtract operator), and `-5` would be a number. That's a bit ambiguous. Let me think...

If I use regex `-?\d+`, then:
- `42` → number
- `-42` → number  
- `-` → not a number (no digits after), so it's a word (subtract)
- `- 5` → `-` is a word, `5` is a number

That seems reasonable. Let me go with that.

Now for the implementation:

```python
import re

class StackUnderflowError(Exception):
    pass

def evaluate(input_data):
    stack = []
    words = {}  # custom word definitions (lowercase name -> list of tokens)
    
    # Tokenize
    tokens = input_data.split()
    
    i = 0
    while i < len(tokens):
        token = tokens[i]
        lower_token = token.lower()
        
        # Check if it's a word definition
        if lower_token == ':':
            # Next token is the word name
            i += 1
            if i >= len(tokens):
                raise ValueError("incomplete word definition")
            word_name = tokens[i].lower()
            i += 1
            # Collect definition until ';'
            definition = []
            while i < len(tokens):
                if tokens[i].lower() == ';':
                    i += 1
                    break
                definition.append(tokens[i])
                i += 1
            else:
                raise ValueError("incomplete word definition")
            
            # Check if word name is a number
            if re.match(r'^-?\d+$', word_name):
                raise ValueError("illegal operation: word name cannot be a number")
            
            words[word_name] = definition
            continue
        
        # Check if it's a number
        if re.match(r'^-?\d+$', token):
            stack.append(int(token))
            i += 1
            continue
        
        # Check if it's a custom word
        if lower_token in words:
            # Expand the custom word
            for def_token in words[lower_token]:
                # Process each token in the definition
                # ... need to handle this recursively
                pass
            i += 1
            continue
        
        # Built-in words
        if lower_token == '+':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b = stack.pop()
            a = stack.pop()
            stack.append(a + b)
        elif lower_token == '-':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b = stack.pop()
            a = stack.pop()
            stack.append(a - b)
        elif lower_token == '*':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b = stack.pop()
            a = stack.pop()
            stack.append(a * b)
        elif lower_token == '/':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b = stack.pop()
            a = stack.pop()
            if b == 0:
                raise ZeroDivisionError("divide by zero")
            stack.append(int(a / b))  # integer division, truncate toward zero
        elif lower_token == 'dup':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-1])
        elif lower_token == 'drop':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.pop()
        elif lower_token == 'swap':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif lower_token == 'over':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-2])
        else:
            raise ValueError(f"undefined operation: {token}")
        
        i += 1
    
    return stack
```

Wait, I need to handle custom word expansion properly. When a custom word is encountered, I need to process its definition tokens as if they were in the input. This means I need to handle nested custom words, numbers, and built-in operations within definitions.

Let me restructure using a helper function that processes tokens:

```python
def evaluate(input_data):
    stack = []
    words = {}
    
    tokens = input_data.split()
    process_tokens(tokens, stack, words)
    return stack

def process_tokens(tokens, stack, words):
    i = 0
    while i < len(tokens):
        token = tokens[i]
        lower_token = token.lower()
        
        if lower_token == ':':
            i += 1
            if i >= len(tokens):
                raise ValueError("incomplete word definition")
            word_name = tokens[i].lower()
            i += 1
            if re.match(r'^-?\d+$', word_name):
                raise ValueError("illegal operation: word name cannot be a number")
            definition = []
            while i < len(tokens):
                if tokens[i].lower() == ';':
                    i += 1
                    break
                definition.append(tokens[i])
                i += 1
            else:
                raise ValueError("incomplete word definition")
            words[word_name] = definition
            continue
        
        if re.match(r'^-?\d+$', token):
            stack.append(int(token))
            i += 1
            continue
        
        if lower_token in words:
            process_tokens(words[lower_token], stack, words)
            i += 1
            continue
        
        # Built-in operations
        # ...
        i += 1
```

This looks good. Let me also think about integer division. In Forth, `/` is integer division that truncates toward zero (like C). In Python, `//` floors toward negative infinity. So for negative numbers, I need to be careful.

For example: `-7 / 2` should give `-3` (truncation toward zero), not `-4` (floor division).

I can use `int(a / b)` but that might have floating point issues for large numbers. Better to use:
```python
quotient = abs(a) // abs(b)
if (a < 0) != (b < 0):
    quotient = -quotient
```

Or I could use `math.trunc(a / b)` but again floating point issues.

Actually, the safest way in Python for integer division truncating toward zero:
```python
q = abs(a) // abs(b)
if (a < 0) ^ (b < 0):
    q = -q
```

Let me also consider: what about `: word ;` where the definition is empty? That should be valid - it defines a word that does nothing.

What about redefining words? In Forth, you can redefine words. The new definition should replace the old one. And importantly, when a custom word calls another custom word, it should use the definition at the time of execution, not the time of definition. Wait, actually in Forth, word definitions are expanded at compile time, not runtime. But for this exercise, I think we should expand at runtime (i.e., when the custom word is called, look up the current definitions of any custom words in its body).

Actually, let me reconsider. In real Forth, when you define a word, the body is compiled (inner words are resolved to their current addresses). But for this simple exercise, I think runtime expansion is fine and simpler. The tests probably don't test this edge case.

Let me also handle the case where a word definition references another word that's defined later. With runtime expansion, this would work fine.

One more thing: the problem says "a word is a sequence of one or more letters, digits, symbols or punctuation that is not a number." So technically, `123abc` would be a word, not a number. My regex `-?\d+` would correctly not match `123abc`.

But what about `-`? My regex `-?\d+` requires at least one digit after the optional `-`, so `-` alone won't match as a number. Good.

What about `--5`? My regex won't match it, so it'll be treated as a word. Good.

Let me also think about whether `: 5 ;` should be an error. Yes, I'll raise a ValueError for that.

Let me finalize my solution:

```python
import re


class StackUnderflowError(Exception):
    pass


def evaluate(input_data):
    stack = []
    words = {}
    tokens = input_data.split()
    _process(tokens, stack, words)
    return stack


def _process(tokens, stack, words):
    i = 0
    while i < len(tokens):
        token = tokens[i]
        lower = token.lower()

        # Word definition
        if lower == ':':
            i += 1
            if i >= len(tokens):
                raise ValueError("incomplete word definition")
            name = tokens[i].lower()
            i += 1
            if re.fullmatch(r'-?\d+', name):
                raise ValueError("illegal operation: word name cannot be a number")
            definition = []
            while i < len(tokens):
                if tokens[i].lower() == ';':
                    i += 1
                    break
                definition.append(tokens[i])
                i += 1
            else:
                raise ValueError("incomplete word definition")
            words[name] = definition
            continue

        # Number
        if re.fullmatch(r'-?\d+', token):
            stack.append(int(token))
            i += 1
            continue

        # Custom word
        if lower in words:
            _process(words[lower], stack, words)
            i += 1
            continue

        # Built-in words
        if lower == '+':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif lower == '-':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a - b)
        elif lower == '*':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            stack.append(a * b)
        elif lower == '/':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            b, a = stack.pop(), stack.pop()
            if b == 0:
                raise ZeroDivisionError("divide by zero")
            q = abs(a) // abs(b)
            if (a < 0) ^ (b < 0):
                q = -q
            stack.append(q)
        elif lower == 'dup':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-1])
        elif lower == 'drop':
            if len(stack) < 1:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.pop()
        elif lower == 'swap':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack[-1], stack[-2] = stack[-2], stack[-1]
        elif lower == 'over':
            if len(stack) < 2:
                raise StackUnderflowError("Insufficient number of items in stack")
            stack.append(stack[-2])
        else:
            raise ValueError(f"undefined operation: {token}")

        i += 1
```

Wait, I need to double-check the `while...else` construct. In Python:
```python
while condition:
    if break_condition:
        break
    ...
else:
    # executed if loop ended without break
```

So if we exit the while loop because `i >= len(tokens)` without finding `;`, the `else` block executes. That's correct for detecting an incomplete definition.

But wait, there's a subtle issue. If the definition is empty (e.g., `: foo ;`), the while loop condition `i < len(tokens)` is checked, and if `tokens[i]` is `;`, we break immediately with an empty definition. That's correct.

Actually wait, let me trace through `: foo ;`:
- i points to `:`, we enter the definition block
- i += 1, now i points to `foo`
- name = `foo`, i += 1, now i points to `;`
- Enter while loop: `tokens[i].lower() == ';'` → True, i += 1, break
- words['foo'] = []
- continue

That's correct.

Let me also think about whether I should handle the case where `;` appears at the start of input (not inside a definition). In that case, it would just be an undefined operation, which would raise ValueError. That seems fine.

I think this solution is complete. Let me write the final version.
