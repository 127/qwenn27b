# bowling (llamacpp-run2)

## Attempt 1: PASS 31/31 

### Answer

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.pins_in_frame = 0
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins not allowed")
        if pins > 10:
            raise ValueError("more than 10 pins not allowed")

        if self.frame < 9:
            self._roll_normal_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _roll_normal_frame(self, pins):
        if self.rolls_in_frame == 0:
            if pins == 10:
                self.rolls.append(pins)
                self.frame += 1
                self.pins_in_frame = 0
                self.rolls_in_frame = 0
            else:
                self.rolls.append(pins)
                self.pins_in_frame = pins
                self.rolls_in_frame = 1
        else:
            if pins + self.pins_in_frame > 10:
                raise ValueError("more than 10 pins in a frame")
            self.rolls.append(pins)
            self.frame += 1
            self.pins_in_frame = 0
            self.rolls_in_frame = 0

    def _roll_tenth_frame(self, pins):
        self.rolls.append(pins)
        self.rolls_in_frame += 1

        if self.rolls_in_frame == 1:
            # First roll of 10th frame; always need at least one more
            pass
        elif self.rolls_in_frame == 2:
            first = self.rolls[-2]
            if first == 10:
                # Strike; need a third roll
                pass
            elif first + pins > 10:
                raise ValueError("more than 10 pins in a frame")
            elif first + pins == 10:
                # Spare; need a third roll
                pass
            else:
                # Open frame; game over
                self.game_over = True
        elif self.rolls_in_frame == 3:
            first = self.rolls[-3]
            second = self.rolls[-2]
            if first == 10 and second < 10:
                if second + pins > 10:
                    raise ValueError("invalid fill balls")
            self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot score before game is over")

        total = 0
        roll_index = 0

        for _ in range(10):
            if self.rolls[roll_index] == 10:
                total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                total += 10 + self.rolls[roll_index + 2]
                roll_index += 2
            else:
                total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                roll_index += 2

        return total
```

### Test output

```
...............................
----------------------------------------------------------------------
Ran 31 tests in 0.000s

OK

```

### Reasoning

Let me think through the bowling scoring problem carefully.

I need to implement a `BowlingGame` class with:
- `__init__(self)` - initialize the game
- `roll(self, pins)` - record a roll
- `score(self)` - return the total score (only valid at end of game)

Key rules:
1. Game has 10 frames
2. Each frame: 1 or 2 throws (except 10th frame)
3. Strike: first throw knocks down all 10 pins. Score = 10 + next two throws.
4. Spare: two throws total 10 pins. Score = 10 + next one throw.
5. Open frame: two throws total less than 10. Score = sum of throws.
6. 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball. Total = sum of all throws in 10th frame.

Error cases:
- Negative pins
- More than 10 pins in a frame (two throws)
- More than 10 pins in a single throw
- Rolling after game is over
- Scoring before game is complete
- Invalid fill balls in 10th frame

Let me think about the implementation:

I'll track:
- `self.rolls` - list of all pins knocked down
- `self.frames` - maybe track frame boundaries, or I can compute them from rolls

Actually, let me think about this differently. I'll track rolls and frame state.

Let me use a simpler approach:
- Keep a list of all rolls
- Track current frame number
- Track pins knocked down in current frame (for the first throw)
- Track if we're in the 10th frame and how many fill balls we've used

Let me think about state tracking:
- `self.rolls = []` - all rolls
- `self.frame = 0` - current frame (0-9)
- `self.current_frame_pins = 0` - pins knocked in current frame so far (for frames 1-9)
- `self.is_second_throw = False` - whether we've already thrown in current frame
- For 10th frame: track number of rolls in 10th frame

Actually, let me simplify. I'll track:
- `self.rolls = []` - list of all pin counts
- `self.frame = 0` - which frame we're in (0-indexed)
- `self.pins_in_frame = 0` - pins knocked down in current frame (for non-strike frames)
- `self.is_striking = False` - whether current frame is a strike (for frames 1-9)
- `self.tenth_frame_rolls = 0` - number of rolls in 10th frame

Wait, let me think more carefully about the 10th frame:
- If first roll is strike (10), you get 2 more rolls
- If first two rolls sum to 10 (spare), you get 1 more roll
- If first two rolls sum to less than 10, game is over
- In the fill balls, you can have any combination (even another strike doesn't give more balls)
- But in the 10th frame, if you get a spare in the fill balls (e.g., X 5 5), that's valid but doesn't give more balls

Wait, actually in the 10th frame:
- First ball: 0-10
- If first ball is 10 (strike): second and third balls are fill balls
  - Second ball: 0-10
  - If second ball is 10: third ball is 0-10
  - If second ball is < 10: third ball is 0 to (10 - second ball)
- If first ball < 10: second ball is 0 to (10 - first ball)
  - If first + second = 10 (spare): third ball is 0-10
  - If first + second < 10: game over

Let me reconsider the state tracking:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0  # 0-9
        self.pins_in_frame = 0  # for tracking within a frame
        self.rolls_in_frame = 0  # number of rolls in current frame
        self.game_over = False
```

For frames 0-8 (frames 1-9):
- If pins == 10: strike, move to next frame
- If pins + pins_in_frame == 10: spare, move to next frame
- If pins + pins_in_frame > 10: error
- If pins > 10: error
- If pins < 0: error
- Otherwise: open frame progress, pins_in_frame += pins

For frame 9 (frame 10):
- rolls_in_frame tracks how many rolls we've had
- If rolls_in_frame == 0:
  - pins can be 0-10
  - If pins == 10: strike, get 2 more rolls
- If rolls_in_frame == 1:
  - If first roll was 10 (strike):
    - pins can be 0-10
    - If pins == 10: get 1 more roll
    - If pins < 10: get 1 more roll (but limited to 10 - pins)
  - If first roll < 10:
    - pins can be 0 to (10 - first_roll)
    - If first_roll + pins == 10: spare, get 1 more roll
    - If first_roll + pins < 10: game over
- If rolls_in_frame == 2:
  - Only valid if we had a strike or spare in first two rolls
  - If second roll was 10 (after strike): pins can be 0-10
  - If second roll < 10 (after strike): pins can be 0 to (10 - second_roll)
  - If spare (first + second == 10): pins can be 0-10
  - After this roll, game is always over

Hmm, this is getting complex. Let me think about it differently.

For the 10th frame, I need to track:
- The rolls so far in the 10th frame
- Whether we're still eligible for more rolls

Let me use a different approach. I'll track the 10th frame separately:

```python
# 10th frame state
# tenth_rolls: list of rolls in 10th frame
# After each roll, determine if game is over or if another roll is needed
```

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.pins_in_frame = 0
        self.rolls_in_frame = 0
        self.game_over = False
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins not allowed")
        if pins > 10:
            raise ValueError("more than 10 pins not allowed")
        
        if self.frame < 9:
            # Frames 1-9
            if self.rolls_in_frame == 0:
                if pins == 10:
                    # Strike
                    self.rolls.append(pins)
                    self.frame += 1
                    self.pins_in_frame = 0
                    self.rolls_in_frame = 0
                else:
                    self.rolls.append(pins)
                    self.pins_in_frame = pins
                    self.rolls_in_frame = 1
            else:
                # Second roll
                if pins + self.pins_in_frame > 10:
                    raise ValueError("more than 10 pins in a frame")
                self.rolls.append(pins)
                self.frame += 1
                self.pins_in_frame = 0
                self.rolls_in_frame = 0
        else:
            # 10th frame
            self._roll_tenth_frame(pins)
        
        if self.frame >= 10 and self.rolls_in_frame == 0:
            # Check if game is over
            # Actually this logic needs refinement
            pass
    
    def _roll_tenth_frame(self, pins):
        self.rolls.append(pins)
        self.rolls_in_frame += 1
        
        if self.rolls_in_frame == 1:
            # First roll of 10th frame
            if pins < 10:
                # Not a strike, need second roll
                pass
            # If strike, need two more rolls
        elif self.rolls_in_frame == 2:
            first = self.rolls[-2]
            if first == 10:
                # Strike, then second roll
                # Need third roll regardless
                pass
            elif first + pins == 10:
                # Spare, need one more roll
                pass
            else:
                # Open frame, game over
                self.game_over = True
        elif self.rolls_in_frame == 3:
            # Third roll (fill ball)
            first = self.rolls[-3]
            second = self.rolls[-2]
            if first == 10 and second < 10:
                # Strike, then non-strike, third ball limited
                if second + pins > 10:
                    raise ValueError("invalid fill balls")
            # Game is always over after 3rd roll
            self.game_over = True
        else:
            raise ValueError("cannot roll after game is over")
```

Wait, I need to be more careful. Let me reconsider.

After the 10th frame:
- If 1st roll is strike: 2 more rolls allowed
- If 1st + 2nd = spare (and 1st != 10): 1 more roll allowed
- Otherwise: game over after 2nd roll

For the 3rd roll validation:
- If pattern is X, Y, Z where Y < 10: Y + Z <= 10
- If pattern is X, X, Z: Z can be 0-10
- If pattern is A, B, C where A+B=10 (spare): C can be 0-10

Let me also handle the case where we try to roll when game is over.

Now for scoring:

```python
def score(self):
    if not self.game_over:
        raise ValueError("cannot score before game is over")
    
    total = 0
    roll_index = 0
    
    for frame in range(10):
        if self.rolls[roll_index] == 10:
            # Strike
            if frame < 9:
                total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
            else:
                # 10th frame strike
                total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
            roll_index += 1
        elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
            # Spare
            if frame < 9:
                total += 10 + self.rolls[roll_index + 2]
            else:
                # 10th frame spare
                total += 10 + self.rolls[roll_index + 2]
            roll_index += 2
        else:
            # Open frame
            total += self.rolls[roll_index] + self.rolls[roll_index + 1]
            roll_index += 2
    
    return total
```

Wait, for the 10th frame, the scoring is just the sum of all rolls in that frame. Let me verify:
- X X X: 10 + 10 + 10 = 30 ✓
- X 5 /: 10 + 5 + 5 = 20 ✓
- 5 / X: 5 + 5 + 10 = 20
- 5 / 3: 5 + 5 + 3 = 13
- 9 0: 9 + 0 = 9

Yes, for the 10th frame it's just the sum. But my scoring formula above also works:
- For 10th frame strike: 10 + next two rolls (which are the fill balls)
- For 10th frame spare: 10 + next roll (fill ball)
- For 10th frame open: sum of two rolls

Actually wait, for the 10th frame:
- X 5 /: Using my formula: 10 + 5 + 5 = 20. But the actual total is 10 + 5 + 5 = 20. ✓
- X X X: 10 + 10 + 10 = 30. ✓
- 5 / X: 10 + 10 = 20. But actual is 5 + 5 + 10 = 20. ✓

Great, the formula works for the 10th frame too! Because:
- Strike in 10th: 10 + fill1 + fill2 = sum of all three
- Spare in 10th: 10 + fill = sum of all three (since first two sum to 10)
- Open in 10th: first + second = sum of both

So I can use the same formula for all frames. Let me verify:
- Frame 1-9 strike: 10 + next two throws
- Frame 1-9 spare: 10 + next throw
- Frame 1-9 open: sum of two throws
- Frame 10 strike: 10 + next two throws (fill balls)
- Frame 10 spare: 10 + next throw (fill ball)
- Frame 10 open: sum of two throws

Yes! The same formula works. 

Now let me also think about edge cases for the `roll` method:
- What if someone tries to roll after the game is over?
- What about the 10th frame validation?

Let me also think about when `game_over` should be set:
- After frame 9 (0-indexed) is complete
- In the 10th frame, after the appropriate number of rolls

Let me restructure:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0  # 0-9
        self.pins_in_frame = 0
        self.rolls_in_frame = 0
        self.game_over = False
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins not allowed")
        if pins > 10:
            raise ValueError("more than 10 pins not allowed")
        
        if self.frame < 9:
            self._roll_normal_frame(pins)
        else:
            self._roll_tenth_frame(pins)
    
    def _roll_normal_frame(self, pins):
        if self.rolls_in_frame == 0:
            if pins == 10:
                # Strike
                self.rolls.append(pins)
                self.frame += 1
                self.pins_in_frame = 0
                self.rolls_in_frame = 0
            else:
                self.rolls.append(pins)
                self.pins_in_frame = pins
                self.rolls_in_frame = 1
        else:
            if pins + self.pins_in_frame > 10:
                raise ValueError("more than 10 pins in a frame")
            self.rolls.append(pins)
            self.frame += 1
            self.pins_in_frame = 0
            self.rolls_in_frame = 0
    
    def _roll_tenth_frame(self, pins):
        self.rolls.append(pins)
        self.rolls_in_frame += 1
        
        if self.rolls_in_frame == 1:
            if pins < 10:
                # Not a strike, will need a second roll
                pass
        elif self.rolls_in_frame == 2:
            first = self.rolls[-2]
            if first == 10:
                # Strike, need third roll
                pass
            elif first + pins == 10:
                # Spare, need third roll
                pass
            else:
                # Open frame
                self.game_over = True
        elif self.rolls_in_frame == 3:
            first = self.rolls[-3]
            second = self.rolls[-2]
            if first == 10 and second < 10:
                if second + pins > 10:
                    raise ValueError("invalid fill balls")
            self.game_over = True
        else:
            raise ValueError("cannot roll after game is over")
```

Hmm wait, I need to handle the case where in the 10th frame, after a strike, the second ball is also a strike, and the third ball can be anything 0-10. And if the second ball is not a strike, the third ball must be 10 - second ball or less.

Let me also handle: what if in the 10th frame, first ball is not a strike, second ball makes it a spare, and third ball is anything 0-10. That's fine.

What about: first ball not strike, second ball not making spare → game over. Can't roll a third ball.

I think my logic above handles this. Let me also think about whether I need to check `pins > 10` separately or if the frame-level check catches it.

Actually, `pins > 10` should be caught early. And `pins < 0` too.

Let me also consider: in the 10th frame, if first roll is 10 (strike), second roll is 10 (strike), third roll can be 0-10. My code handles this: `first == 10 and second < 10` is False, so no additional check, and game_over is set.

If first roll is 10, second roll is 7, third roll must be 0-3. My code: `first == 10 and second < 10` is True, so check `second + pins > 10`. Good.

If first roll is 5, second roll is 5 (spare), third roll can be 0-10. My code: `first == 10` is False, so no check. Good.

Now for the score method, I need to make sure the game is complete:

```python
def score(self):
    if not self.game_over:
        raise ValueError("cannot score before game is over")
    
    total = 0
    roll_index = 0
    
    for frame in range(10):
        if self.rolls[roll_index] == 10:
            total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
            roll_index += 1
        elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
            total += 10 + self.rolls[roll_index + 2]
            roll_index += 2
        else:
            total += self.rolls[roll_index] + self.rolls[roll_index + 1]
            roll_index += 2
    
    return total
```

This should work. Let me trace through the example:
- Rolls: [10, 5, 5, 9, 0]
- Frame 0: rolls[0] = 10 (strike), total += 10 + 5 + 5 = 20, roll_index = 1
- Frame 1: rolls[1] = 5, rolls[2] = 5, sum = 10 (spare), total += 10 + 9 = 19, roll_index = 3
- Frame 2: rolls[3] = 9, rolls[4] = 0, sum = 9 (open), total += 9, roll_index = 5
- Total: 48 ✓

Let me also think about error messages. The problem says to use meaningful error messages. Let me look at the examples:
- `raise IndexError("cannot throw bonus with an open tenth frame")`
- `raise ValueError("invalid fill balls")`

But I think the tests might expect specific messages. Let me use common-sense messages:
- "negative pins not allowed" or "pins must be non-negative"
- "more than 10 pins not allowed" or "pins must be <= 10"
- "more than 10 pins in a frame"
- "cannot roll after game is over"
- "cannot score before game is over"

Actually, looking at typical bowling exercism solutions, the messages are often:
- "Negative pins not allowed"
- "More than 10 pins per frame"
- "Cannot roll after game is over"
- "Cannot score before game is over"

Let me just use reasonable messages. The tests probably check for the exception type and that a message exists, or they might check specific messages. Let me use clear messages.

Wait, I should also consider: what if someone calls `roll` with the game already over (frame 10 completed)? I handle that with `self.game_over` check.

What about calling `roll` when we're in the middle of the 10th frame but shouldn't be allowed to roll? Like after an open frame in the 10th, `game_over` is set, so the check at the top catches it.

Let me also think about: can we have more than 21 rolls total? Max is:
- 9 strikes + 3 in 10th = 12 rolls (all strikes)
- Actually: 10 strikes = 12 rolls (10 strikes in frames 1-10, but 10th frame has 3 rolls)
- Wait: frames 1-9 each have 1 roll (strike) = 9 rolls, frame 10 has 3 rolls = 12 total
- Or: 9 strikes + spare in 10th + fill = 9 + 3 = 12
- Max is 21 rolls: all open frames (2 each) = 18, but 10th frame can have 3, so 18 - 2 + 3 = 19? No...
- Frames 1-9: 2 rolls each = 18, frame 10: up to 3 rolls = 21 total max? No, if all open in 1-9, that's 18, and 10th frame open is 2, total 20.
- Actually max is: 9 strikes (9 rolls) + 10th frame XXX (3 rolls) = 12
- Or: all spares: 9*2 + 3 = 21 rolls
- Or: all open: 9*2 + 2 = 20 rolls

Anyway, I don't need to worry about this explicitly since the frame logic handles it.

Let me finalize my solution:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.pins_in_frame = 0
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins not allowed")
        if pins > 10:
            raise ValueError("more than 10 pins not allowed")

        if self.frame < 9:
            self._roll_normal_frame(pins)
        else:
            self._roll_tenth_frame(pins)

    def _roll_normal_frame(self, pins):
        if self.rolls_in_frame == 0:
            if pins == 10:
                self.rolls.append(pins)
                self.frame += 1
                self.pins_in_frame = 0
                self.rolls_in_frame = 0
            else:
                self.rolls.append(pins)
                self.pins_in_frame = pins
                self.rolls_in_frame = 1
        else:
            if pins + self.pins_in_frame > 10:
                raise ValueError("more than 10 pins in a frame")
            self.rolls.append(pins)
            self.frame += 1
            self.pins_in_frame = 0
            self.rolls_in_frame = 0

    def _roll_tenth_frame(self, pins):
        self.rolls.append(pins)
        self.rolls_in_frame += 1

        if self.rolls_in_frame == 1:
            if pins < 10:
                pass  # need second roll
        elif self.rolls_in_frame == 2:
            first = self.rolls[-2]
            if first == 10:
                pass  # need third roll
            elif first + pins == 10:
                pass  # spare, need third roll
            else:
                self.game_over = True
        elif self.rolls_in_frame == 3:
            first = self.rolls[-3]
            second = self.rolls[-2]
            if first == 10 and second < 10:
                if second + pins > 10:
                    raise ValueError("invalid fill balls")
            self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot score before game is over")

        total = 0
        roll_index = 0

        for _ in range(10):
            if self.rolls[roll_index] == 10:
                total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                total += 10 + self.rolls[roll_index + 2]
                roll_index += 2
            else:
                total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                roll_index += 2

        return total
```

Let me trace through a few more examples:

Example: All gutter (all zeros)
- Rolls: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
- Frame 0: 0+0=0, total=0, idx=2
- Frame 1: 0+0=0, total=0, idx=4
- ...
- Frame 8: 0+0=0, total=0, idx=18
- Frame 9: 0+0=0, total=0, idx=20
- Total: 0 ✓

Example: All strikes
- Rolls: [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
- Frame 0: 10+10+10=30, idx=1
- Frame 1: 10+10+10=30, idx=2
- ...
- Frame 8: 10+10+10=30, idx=9
- Frame 9: 10+10+10=30, idx=10
- Total: 300 ✓

Example: Spare in 10th frame: 5, 5, 3
- Rolls (last 3): [..., 5, 5, 3]
- Frame 9: 5+5=10 (spare), total += 10 + 3 = 13, idx += 2

Example: X 1 / in 10th frame
- Rolls (last 3): [..., 10, 1, 9]
- Frame 9: 10 (strike), total += 10 + 1 + 9 = 20, idx += 1
- Total for 10th frame: 20 ✓

Looks good! Let me also make sure the `game_over` flag is set correctly for all cases.

In `_roll_tenth_frame`:
- After 1st roll: game_over is NOT set (always need at least 2 rolls)
- After 2nd roll: game_over is set ONLY if it's an open frame (not strike, not spare)
- After 3rd roll: game_over is ALWAYS set

In `_roll_normal_frame`:
- After a strike: frame increments, but game_over is not set (unless frame becomes 10... wait, no. If frame becomes 9, we're in the 10th frame. If frame becomes 10... that can't happen because we only have 10 frames (0-9).)

Wait, actually when frame reaches 9 (0-indexed), we're in the 10th frame. The `_roll_normal_frame` is only called when `self.frame < 9`, i.e., frames 0-8. When frame becomes 9, subsequent rolls go to `_roll_tenth_frame`.

But what about after the 9th frame (index 8) is completed? Frame becomes 9, and the next roll goes to `_roll_tenth_frame`. That's correct.

What about `game_over` after the 9th frame? It shouldn't be set yet because we still need to play the 10th frame. And indeed, in `_roll_normal_frame`, I never set `game_over`. Good.

One more thing: what if someone calls `roll` when `self.frame` is 9 but `self.rolls_in_frame` is 0 and the 10th frame logic hasn't started? That's fine, `_roll_tenth_frame` handles it.

I think the solution is correct. Let me also double-check the error for rolling more than 10 pins in a frame (not a single roll). In `_roll_normal_frame`, when it's the second roll, I check `pins + self.pins_in_frame > 10`. Good.

In the 10th frame, the only case where I need to check is the third roll after a strike + non-strike. I check `second + pins > 10`. Good.

What about the second roll in the 10th frame after a non-strike first roll? If first is 7 and second is 5, that's 12 > 10. Do I need to check this?

Hmm, looking at my code for `_roll_tenth_frame`, when `rolls_in_frame == 2`:
- I check `first + pins == 10` for spare
- But I don't explicitly check `first + pins > 10`!

If first = 7 and pins = 5, then first + pins = 12 > 10. This should be an error!

Let me add that check:

```python
elif self.rolls_in_frame == 2:
    first = self.rolls[-2]
    if first == 10:
        pass  # need third roll
    elif first + pins > 10:
        raise ValueError("more than 10 pins in a frame")
    elif first + pins == 10:
        pass  # spare, need third roll
    else:
        self.game_over = True
```

Yes, I need that check. Let me update.

Also, I should double-check: in the 10th frame, after a strike (first roll = 10), the second roll can be 0-10. No additional check needed there.

After a non-strike first roll, the second roll must be 0 to (10 - first). So I need to check `first + pins > 10`.

Let me finalize the code.
