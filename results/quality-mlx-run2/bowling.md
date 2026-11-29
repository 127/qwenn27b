# bowling (mlx-run2)

## Attempt 1: PASS 31/31 

### Answer



```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self._frame = 0
        self._throws_in_frame = 0
        self._pins_standing = 10
        self._game_complete = False

    def roll(self, pins):
        if self._game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0:
            raise ValueError("Cannot roll negative pins")
        if pins > self._pins_standing:
            raise ValueError("Cannot roll more pins than standing")

        self.rolls.append(pins)
        self._throws_in_frame += 1
        self._pins_standing -= pins

        if self._frame < 9:
            if self._throws_in_frame == 1 and self.rolls[-1] == 10:
                self._next_frame()
            elif self._throws_in_frame == 2:
                self._next_frame()
        else:
            # Tenth frame
            if self._throws_in_frame == 1:
                if self.rolls[-1] == 10:
                    self._pins_standing = 10
            elif self._throws_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10:
                    if second == 10:
                        self._pins_standing = 10
                else:
                    if first + second == 10:
                        self._pins_standing = 10
                    else:
                        self._game_complete = True
            elif self._throws_in_frame == 3:
                self._game_complete = True

    def _next_frame(self):
        self._frame += 1
        self._throws_in_frame = 0
        self._pins_standing = 10

    def score(self):
        if not self._game_complete:
            raise ValueError("Cannot score before game is complete")

        total = 0
        roll_idx = 0

        for frame in range(10):
            if self.rolls[roll_idx] == 10:
                # Strike
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                else:
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 1
            elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                # Spare
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 2]
                else:
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 2
            else:
                # Open frame
                total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2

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

Key rules:
1. 10 frames
2. Each frame: 1 or 2 throws (unless it's the 10th frame)
3. Open frame: score < 10, just the pins knocked down
4. Spare: 10 pins by second throw, score = 10 + next throw
5. Strike: 10 pins on first throw, score = 10 + next two throws
6. 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball
7. 10th frame total is just the sum of all pins knocked down in that frame

Validation rules:
- Can't roll more than 10 pins in a single roll
- Can't roll more pins than are standing in a frame
- Can't roll after game is complete
- Can't call score() before game is complete
- In the 10th frame, specific rules about fill balls

Let me think about the implementation:

I'll track:
- `self.rolls`: list of all rolls
- `self.frame`: current frame number (0-9)
- `self.throws_in_frame`: how many throws in current frame
- `self.pins_down`: pins knocked down in current frame's first throw (to validate second throw)

Actually, let me think about this more carefully.

State tracking:
- `self.rolls`: list of all pins rolled
- I need to know when the game is complete
- I need to validate rolls

Let me think about when the game is complete:
- After 10 frames are scored
- In frames 1-9: a frame is complete after a strike (1 throw) or after 2 throws
- In frame 10: 
  - If first throw is strike: need 2 more throws (3 total)
  - If first throw + second throw = 10 (spare): need 1 more throw (3 total)
  - If first throw + second throw < 10: frame is complete after 2 throws

Let me track state:
- `self.rolls`: all rolls
- `self._frame`: current frame (0-indexed, 0-9)
- `self._throws_in_frame`: number of throws in current frame
- `self._pins_in_frame`: total pins knocked down in current frame so far (for validation)

Actually, let me think about validation more carefully:

For each roll:
- pins must be 0-10
- If it's the second throw in a frame (frames 1-9), pins + first_throw <= 10
- If it's the 10th frame:
  - First throw: 0-10
  - Second throw: if first was strike, 0-10; otherwise pins + first <= 10
  - Third throw: if first was strike and second was strike, 0-10; if first was strike and second wasn't, pins + second <= 10; if first+second was spare, pins <= 10 (which is always true since pins <= 10)

Wait, let me reconsider. In the 10th frame:
- If first throw is X (strike): second throw is fresh 10 pins
  - If second is X: third throw is fresh 10 pins
  - If second is not X: third throw can be 0 to (10 - second)
- If first throw is not X: second throw can be 0 to (10 - first)
  - If first + second = 10 (spare): third throw is 0 to 10 (fresh pins)
  - If first + second < 10: no third throw

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self._frame = 0  # 0-9
        self._throws_in_frame = 0
        self._pins_in_frame = 0  # total pins knocked in current frame (for validation)
        self._game_complete = False

    def roll(self, pins):
        if self._game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0 or pins > 10:
            raise ValueError("Cannot roll more than 10 pins")
        
        # Validate based on current state
        if self._frame < 9:
            # Frames 1-9
            if self._throws_in_frame == 0:
                # First throw
                if pins > 10:
                    raise ValueError("Cannot roll more than 10 pins")
            elif self._throws_in_frame == 1:
                # Second throw
                if pins + self.rolls[-1] > 10:  # Wait, this isn't right for strikes
                    raise ValueError("Cannot roll more pins than standing")
        else:
            # Frame 10
            ...
        
        self.rolls.append(pins)
        self._throws_in_frame += 1
        self._pins_in_frame += pins
        
        # Check if frame is complete
        ...
```

Hmm, let me reconsider the validation. The issue is tracking what pins are "standing."

Let me use a different approach. I'll track:
- `self.rolls`: all rolls
- `self._frame`: current frame index (0-9)
- `self._throws_in_frame`: throws in current frame
- `self._pins_standing`: pins still standing (for validation of next roll)

Actually, let me think about this differently. Let me track the state more carefully.

For frames 1-9:
- Throw 1: pins must be 0-10
  - If 10 (strike): frame complete, next frame starts fresh
  - If < 10: pins_standing = 10 - pins
- Throw 2: pins must be 0 to pins_standing
  - Frame complete

For frame 10:
- Throw 1: pins must be 0-10
  - If 10 (strike): pins_standing = 10 (fresh)
  - If < 10: pins_standing = 10 - pins
- Throw 2: pins must be 0 to pins_standing
  - If after throw 1 was strike:
    - If throw 2 is 10 (strike): pins_standing = 10 (fresh), need throw 3
    - If throw 2 < 10: pins_standing = 10 - throw2, need throw 3
  - If after throw 1 was not strike:
    - If throw 1 + throw 2 == 10 (spare): pins_standing = 10 (fresh), need throw 3
    - If throw 1 + throw 2 < 10: game complete, no throw 3
- Throw 3: pins must be 0 to pins_standing
  - Game complete

Let me code this:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self._frame = 0
        self._throws_in_frame = 0
        self._pins_standing = 10
        self._game_complete = False

    def roll(self, pins):
        if self._game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0:
            raise ValueError("Cannot roll negative pins")
        if pins > self._pins_standing:
            raise ValueError("Cannot roll more pins than standing")
        
        self.rolls.append(pins)
        self._throws_in_frame += 1
        self._pins_standing -= pins
        
        # Determine if frame is complete and update state
        if self._frame < 9:
            # Frames 1-9
            if self.rolls[-1] == 10 and self._throws_in_frame == 1:
                # Strike - frame complete
                self._next_frame()
            elif self._throws_in_frame == 2:
                # Two throws - frame complete
                self._next_frame()
        else:
            # Frame 10
            if self._throws_in_frame == 1:
                if self.rolls[-1] == 10:
                    # Strike - need 2 more
                    self._pins_standing = 10
                # else: need 1 more, pins_standing already updated
            elif self._throws_in_frame == 2:
                if self.rolls[-2] == 10:
                    # First was strike
                    if self.rolls[-1] == 10:
                        # Second also strike
                        self._pins_standing = 10
                    # else: need one more, pins_standing already updated
                else:
                    # First was not strike
                    if self.rolls[-2] + self.rolls[-1] == 10:
                        # Spare
                        self._pins_standing = 10
                    else:
                        # Open frame - game complete
                        self._game_complete = True
            elif self._throws_in_frame == 3:
                self._game_complete = True

    def _next_frame(self):
        self._frame += 1
        self._throws_in_frame = 0
        self._pins_standing = 10
        if self._frame == 10:
            # We're in the 10th frame now, but it's not complete yet
            pass

    def score(self):
        if not self._game_complete:
            raise ValueError("Cannot score before game is complete")
        
        total = 0
        roll_idx = 0
        
        for frame in range(10):
            if self.rolls[roll_idx] == 10:
                # Strike
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                else:
                    # 10th frame strike
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 1
            elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                # Spare
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 2]
                else:
                    # 10th frame spare
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 2
            else:
                # Open frame
                total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2
        
        return total
```

Wait, I need to be more careful with the 10th frame scoring. Let me re-read the problem:

"The total value of the 10th frame is the total number of pins knocked down."

So for the 10th frame, we just sum all the rolls in that frame. If it's X X X, that's 30. If it's X 1 /, that's 20. If it's 5 / 3, that's 13.

For frames 1-9, the bonus rules apply as described.

Let me verify my scoring logic:
- Frame 1-9, strike: 10 + next two rolls
- Frame 1-9, spare: 10 + next roll (which is the first roll of next frame)
- Frame 1-9, open: sum of two rolls
- Frame 10: sum of all rolls in that frame (2 or 3 rolls)

Actually wait, for frame 10:
- If open (no strike, no spare): 2 rolls, sum them
- If spare: 3 rolls, sum them (10 + bonus)
- If strike: 3 rolls, sum them (10 + bonus1 + bonus2)

So in all cases for frame 10, we just sum the rolls. That's simpler.

Let me also think about edge cases for the `score()` method. What if the game isn't complete? The problem says "score() is called only at the very end of the game." But we should still raise an error if it's not complete.

Let me also double-check the validation. The problem says:
- `roll(pins)` - pins is the number of pins knocked down

Validation:
- pins must be >= 0 and <= 10
- Can't roll more pins than standing
- Can't roll after game complete

Let me also think about what happens if someone tries to roll 11 pins. That should be an error.

Let me also consider: what if pins is negative? That should be an error.

Now let me also think about the "cannot roll after game is complete" case. After the game is complete (all 10 frames done), any further roll should raise an error.

Let me also think about whether I need to handle the case where the game hasn't been completed but someone calls score(). Yes, I should raise an error.

Let me refine my solution:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self._frame = 0
        self._throws_in_frame = 0
        self._pins_standing = 10
        self._game_complete = False

    def roll(self, pins):
        if self._game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0:
            raise ValueError("Cannot roll negative pins")
        if pins > self._pins_standing:
            raise ValueError("Cannot roll more pins than standing")
        
        self.rolls.append(pins)
        self._throws_in_frame += 1
        self._pins_standing -= pins
        
        if self._frame < 9:
            if self._throws_in_frame == 1 and self.rolls[-1] == 10:
                self._next_frame()
            elif self._throws_in_frame == 2:
                self._next_frame()
        else:
            # Frame 10
            if self._throws_in_frame == 1:
                if self.rolls[-1] == 10:
                    self._pins_standing = 10
            elif self._throws_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10:
                    # First was strike
                    if second == 10:
                        self._pins_standing = 10
                    # else: pins_standing already = 10 - second
                else:
                    if first + second == 10:
                        self._pins_standing = 10
                    else:
                        self._game_complete = True
            elif self._throws_in_frame == 3:
                self._game_complete = True

    def _next_frame(self):
        self._frame += 1
        self._throws_in_frame = 0
        self._pins_standing = 10

    def score(self):
        if not self._game_complete:
            raise ValueError("Cannot score before game is complete")
        
        total = 0
        roll_idx = 0
        
        for frame in range(10):
            if self.rolls[roll_idx] == 10:
                # Strike
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                else:
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 1
            elif self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                # Spare
                if frame < 9:
                    total += 10 + self.rolls[roll_idx + 2]
                else:
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                roll_idx += 2
            else:
                # Open frame
                total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2
        
        return total
```

Wait, I need to double-check the 10th frame logic. In the 10th frame:
- If it's a strike (first roll = 10), there are always 3 rolls in the frame
- If it's a spare (first + second = 10), there are 3 rolls
- If it's open (first + second < 10), there are 2 rolls

So for scoring the 10th frame, I just sum all the rolls in that frame. Let me verify:
- X X X: 10 + 10 + 10 = 30 ✓
- X 1 /: 10 + 1 + 9 = 20 ✓
- 5 / 3: 5 + 5 + 3 = 13 ✓
- 9 0: 9 + 0 = 9 ✓

Yes, that works.

Now let me think about potential issues:

1. What if in the 10th frame, first roll is a strike, second is 5, third is 6? That's valid (5 + 6 = 11 > 10... wait no). After a strike, you get fresh pins. So second roll can be 0-10. If second is 5, then third can be 0-5. So 5 + 6 would be invalid. My validation handles this because after the strike, _pins_standing = 10, then after second roll of 5, _pins_standing = 5, so third roll of 6 would be rejected.

2. What if in the 10th frame, first is 5, second is 5 (spare), third is 10? After first roll of 5, _pins_standing = 5. After second roll of 5, _pins_standing = 0. Then I detect spare and set _pins_standing = 10. Third roll of 10 is valid. ✓

3. What about the "cannot roll after game is complete" check? After the 10th frame is complete (2 or 3 rolls), _game_complete is True, and any further roll raises an error. ✓

Let me also think about edge cases in scoring:
- What if the game has all strikes? 12 rolls (10 strikes + 2 fill). Score = 10 * (10 + 10 + 10) = 300. Let me trace:
  - Frame 0: rolls[0]=10, strike, total += 10+10+10=30, idx=1
  - Frame 1: rolls[1]=10, strike, total += 10+10+10=30, idx=2
  - ...
  - Frame 8: rolls[8]=10, strike, total += 10+10+10=30, idx=9
  - Frame 9: rolls[9]=10, strike (10th frame), total += 10+10+10=30, idx=10
  - Total = 300 ✓

- What about all zeros? 20 rolls of 0. Score = 0.
  - Each frame: open, 0+0=0, idx += 2
  - Total = 0 ✓

Let me also think about whether I need to handle the case where `score()` is called but the game isn't complete. The problem says it's "called only at the very end of the game" but I should still validate.

I think my solution is correct. Let me also add the case where pins > 10 explicitly (though it's covered by pins > _pins_standing since _pins_standing starts at 10).

Actually wait - what if _pins_standing is 0 and someone tries to roll 0? That should be valid (gutter ball). 0 > 0 is False, so it passes. ✓

What if _pins_standing is 5 and someone tries to roll 10? 10 > 5 is True, so it raises an error. ✓

I think the solution is complete. Let me write the final version.

One more thing - I should make sure the error messages are meaningful. Let me use:
- "Cannot roll after game is complete" for rolling after game done
- "Cannot roll negative pins" for negative pins
- "Cannot roll more pins than standing" for too many pins

Actually, looking at the problem statement again: "This particular exercise requires that you use the raise statement to 'throw' an error when the scoring or playing rules are not followed."

The examples show ValueError and IndexError. Let me use ValueError for all cases since they're all value-related errors.

Let me finalize my solution.

