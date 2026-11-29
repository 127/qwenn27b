# bowling (mlx)

## Attempt 1: PASS 31/31 

### Answer



```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("cannot roll negative pins")
        if pins > 10:
            raise ValueError("cannot roll more than 10 pins")

        # Validate frame-specific constraints
        if self.frame < 9:
            if self.rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
        else:
            # 10th frame
            if self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first < 10 and first + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
            elif self.rolls_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10 and second < 10 and second + pins > 10:
                    raise ValueError("frame score cannot exceed 10")

        self.rolls.append(pins)
        self.rolls_in_frame += 1

        # Determine if the current frame is complete
        if self.frame < 9:
            if self.rolls_in_frame == 1 and self.rolls[-1] == 10:
                self._complete_frame()
            elif self.rolls_in_frame == 2:
                self._complete_frame()
        else:
            # 10th frame
            if self.rolls_in_frame == 3:
                self.game_over = True
            elif self.rolls_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first < 10 and first + second < 10:
                    self.game_over = True
                # If first == 10 (strike) or first+second == 10 (spare):
                # one more roll needed, game not over yet

    def _complete_frame(self):
        self.frame += 1
        self.rolls_in_frame = 0
        if self.frame == 10:
            self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot call score before game is over")

        total = 0
        idx = 0

        for frame in range(10):
            if self.rolls[idx] == 10:
                # Strike
                if frame < 9:
                    total += 10 + self.rolls[idx + 1] + self.rolls[idx + 2]
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1] + self.rolls[idx + 2]
                idx += 1
            elif self.rolls[idx] + self.rolls[idx + 1] == 10:
                # Spare
                if frame < 9:
                    total += 10 + self.rolls[idx + 2]
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1] + self.rolls[idx + 2]
                idx += 2
            else:
                # Open frame
                total += self.rolls[idx] + self.rolls[idx + 1]
                idx += 2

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

A bowling game has 10 frames. Each frame has 1-2 rolls (except the 10th frame which can have 1-3 rolls).

Let me think about the rules:
- Each frame: up to 2 rolls (normally), 10th frame can have up to 3 rolls
- A roll must knock down between 0-10 pins
- In a frame, the sum of rolls cannot exceed 10
- After 10 frames, the game is over
- If you try to roll after the game is over, raise an error
- If you try to roll more than 10 pins, raise an error
- If the sum of rolls in a frame exceeds 10, raise an error

Scoring:
- Open frame: sum of pins
- Spare: 10 + next roll
- Strike: 10 + next two rolls
- 10th frame: just sum all pins in that frame

Let me think about the implementation:

I'll track rolls as a list. Then I need to figure out which frame each roll belongs to.

Actually, let me think about this differently. I'll track all rolls in a list, and I'll track the current frame number.

For validation:
- pins must be 0-10
- In a frame (non-10th), the sum of the two rolls must not exceed 10
- In the 10th frame:
  - If first roll is a strike (10), you get 2 more rolls
  - If first two rolls sum to 10 (spare), you get 1 more roll
  - If first two rolls sum to less than 10, frame is done
  - For fill balls: if first is strike and second is not strike, third must be 0-10 and second+third <= 10
  - Wait, actually for the 10th frame fill balls:
    - If X, then you get 2 more rolls. The second and third rolls: if second is X, third can be 0-10. If second is not X, second+third <= 10.
    - If spare (a+b=10, a<10), you get 1 more roll (0-10)

Let me think about frame tracking. I'll use a list of rolls and track the current frame.

Actually, let me think about this more carefully:

Frames 1-9:
- Roll 1: 0-10 pins
  - If 10 (strike): frame done, move to next frame
  - If 0-9: need roll 2
- Roll 2: 0-(10-roll1) pins
  - Frame done, move to next frame

Frame 10:
- Roll 1: 0-10 pins
  - If 10 (strike): need 2 more rolls
  - If 0-9: need roll 2
- Roll 2: 
  - If roll 1 was 10: 0-10 pins
  - If roll 1 was 0-9: 0-(10-roll1) pins
  - If roll 1 + roll 2 == 10 (spare, and roll 1 < 10): need 1 more roll
  - If roll 1 == 10 and roll 2 == 10: need 1 more roll
  - If roll 1 == 10 and roll 2 < 10: need 1 more roll
  - If roll 1 < 10 and roll 1 + roll 2 < 10: frame done
- Roll 3 (if needed): 0-10 pins
  - Wait, if roll 1 was strike and roll 2 was not strike, then roll 3 must be 0-(10-roll2)
  - If roll 1 was strike and roll 2 was strike, roll 3 can be 0-10
  - If roll 1 + roll 2 == 10 (spare), roll 3 can be 0-10

Let me track state:
- `self.rolls`: list of all rolls
- `self.frame`: current frame (0-9)
- `self.roll_in_frame`: how many rolls in current frame (0, 1, 2, or 3 for 10th)

Actually, let me simplify. I'll track:
- `self.rolls`: list of all pins knocked down
- `self.frame`: current frame number (0-9)
- `self.rolls_in_frame`: number of rolls in the current frame

For validation in roll():
- If game is complete (10 frames done), raise error
- If pins < 0 or pins > 10, raise error
- Check frame-specific constraints

Let me think about when the game is complete:
- After 10 frames are completed

For frames 1-9:
- After a strike (first roll = 10), frame is complete
- After two rolls where sum <= 10, frame is complete

For frame 10:
- After a strike (first roll = 10), need 2 more rolls (total 3)
- After a spare (first + second = 10, first < 10), need 1 more roll (total 3)
- After two rolls where sum < 10, frame is complete (total 2)
- After 3 rolls, frame is complete

Wait, let me reconsider. For the 10th frame:
- Roll 1: if 10, need 2 more; if < 10, need at least 1 more
- Roll 2: if (roll1 == 10) or (roll1 + roll2 == 10), need 1 more; if (roll1 < 10 and roll1 + roll2 < 10), done
- Roll 3: done

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0  # 0-9
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("cannot roll negative pins")  # or invalid pins
        
        # Check frame-specific constraints
        if self.frame < 9:
            # Frames 1-9
            if self.rolls_in_frame == 0:
                # First roll, any 0-10 is fine
                pass
            elif self.rolls_in_frame == 1:
                # Second roll, must not exceed 10 with first
                first_roll = self.rolls[-1]
                if first_roll + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
        else:
            # Frame 10
            if self.rolls_in_frame == 0:
                pass
            elif self.rolls_in_frame == 1:
                first_roll = self.rolls[-1]
                if first_roll < 10 and first_roll + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
                # If first_roll == 10, pins can be 0-10
            elif self.rolls_in_frame == 2:
                # Third roll (fill ball)
                first_roll = self.rolls[-2]
                second_roll = self.rolls[-1]
                if first_roll < 10:
                    # Spare case: second + third must be <= 10
                    if second_roll + pins > 10:
                        raise ValueError("frame score cannot exceed 10")
                # If first_roll == 10 (strike), second can be anything 0-10, third can be 0-10
                # Wait, no. If first is strike and second is not strike, then second + third <= 10
                if first_roll == 10 and second_roll < 10 and second_roll + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
        
        self.rolls.append(pins)
        self.rolls_in_frame += 1
        
        # Check if frame is complete
        if self.frame < 9:
            if self.rolls_in_frame == 1 and self.rolls[-1] == 10:
                # Strike
                self._next_frame()
            elif self.rolls_in_frame == 2:
                self._next_frame()
        else:
            # Frame 10
            if self.rolls_in_frame == 1 and self.rolls[-1] == 10:
                # Strike, need 2 more
                pass
            elif self.rolls_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10:
                    # Strike, need 1 more regardless
                    pass
                elif first + second == 10:
                    # Spare, need 1 more
                    pass
                else:
                    # Open frame, done
                    self.game_over = True
            elif self.rolls_in_frame == 3:
                self.game_over = True

    def _next_frame(self):
        self.frame += 1
        self.rolls_in_frame = 0
        if self.frame == 10:
            self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot call score before game is over")
        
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
            else:
                if self.rolls[roll_idx] + self.rolls[roll_idx + 1] == 10:
                    # Spare
                    if frame < 9:
                        total += 10 + self.rolls[roll_idx + 2]
                    else:
                        total += self.rolls[roll_idx] + self.rolls[roll_idx + 1] + self.rolls[roll_idx + 2]
                else:
                    # Open frame
                    total += self.rolls[roll_idx] + self.rolls[roll_idx + 1]
                roll_idx += 2
        
        return total
```

Wait, I need to be more careful about the error messages. Let me look at what the tests might expect.

The problem says:
- `raise IndexError("cannot throw bonus with an open tenth frame")` - this seems like an example
- `raise ValueError("invalid fill balls")` - another example

But these are just examples. Let me think about what error messages make sense:
- Rolling after game over: ValueError
- Negative pins: ValueError
- More than 10 pins: ValueError
- Frame sum exceeds 10: ValueError

Actually, looking at typical bowling exercism solutions, the common error messages are:
- "cannot roll negative pins" for negative
- "cannot roll more than 10 pins" for > 10
- "cannot roll after game is over" for rolling after completion
- "frame score cannot exceed 10" for when two rolls in a frame sum > 10

Let me also think about the edge case for the 10th frame more carefully:

10th frame, roll 1 = 10 (strike):
- Roll 2: 0-10 (any)
- Roll 3: 
  - If roll 2 = 10: 0-10 (any)
  - If roll 2 < 10: 0-(10-roll2)

10th frame, roll 1 < 10:
- Roll 2: 0-(10-roll1)
- If roll1 + roll2 = 10 (spare): Roll 3: 0-10
- If roll1 + roll2 < 10: no roll 3

Let me refine my validation:

For the 10th frame, roll 3 (rolls_in_frame == 2 before the roll):
- first = rolls[-2], second = rolls[-1]
- If first == 10:
  - If second == 10: pins can be 0-10
  - If second < 10: pins must be 0-(10-second)
- If first < 10:
  - (This means first + second == 10, i.e., spare)
  - pins can be 0-10

Wait, actually if first < 10 and we're on roll 3, it means first + second == 10 (spare). In that case, the third roll can be 0-10.

If first == 10 and second < 10, then second + third <= 10.
If first == 10 and second == 10, third can be 0-10.

Let me also reconsider: what if first == 10 and second < 10? Then the constraint is second + third <= 10.

OK let me rewrite more carefully:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("cannot roll negative pins")
        if pins > 10:
            raise ValueError("cannot roll more than 10 pins")
        
        # Validate frame constraints
        if self.frame < 9:
            if self.rolls_in_frame == 1:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
        else:  # frame 10
            if self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first < 10 and first + pins > 10:
                    raise ValueError("frame score cannot exceed 10")
            elif self.rolls_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first < 10:
                    # spare case, third roll is 0-10, no additional constraint
                    pass
                else:  # first == 10 (strike)
                    if second < 10 and second + pins > 10:
                        raise ValueError("frame score cannot exceed 10")
        
        self.rolls.append(pins)
        self.rolls_in_frame += 1
        
        # Determine if frame is complete
        if self.frame < 9:
            if self.rolls_in_frame == 1 and self.rolls[-1] == 10:
                self._complete_frame()
            elif self.rolls_in_frame == 2:
                self._complete_frame()
        else:
            if self.rolls_in_frame == 3:
                self.game_over = True
            elif self.rolls_in_frame == 2:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first < 10 and first + second < 10:
                    self.game_over = True
                # If first == 10: need one more (always)
                # If first < 10 and first + second == 10: need one more (spare)

    def _complete_frame(self):
        self.frame += 1
        self.rolls_in_frame = 0
        if self.frame == 10:
            self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot call score before game is over")
        
        total = 0
        idx = 0
        
        for frame in range(10):
            if self.rolls[idx] == 10:
                if frame < 9:
                    total += 10 + self.rolls[idx + 1] + self.rolls[idx + 2]
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1] + self.rolls[idx + 2]
                idx += 1
            elif self.rolls[idx] + self.rolls[idx + 1] == 10:
                if frame < 9:
                    total += 10 + self.rolls[idx + 2]
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1] + self.rolls[idx + 2]
                idx += 2
            else:
                total += self.rolls[idx] + self.rolls[idx + 1]
                idx += 2
        
        return total
```

Let me trace through the example:
- Frame 1: X (strike) → rolls = [10]
- Frame 2: 5/ (spare) → rolls = [10, 5, 5]
- Frame 3: 9 0 (open) → rolls = [10, 5, 5, 9, 0]

Score:
- Frame 1: rolls[0] = 10 (strike), total += 10 + rolls[1] + rolls[2] = 10 + 5 + 5 = 20, idx = 1
- Frame 2: rolls[1] = 5, rolls[2] = 5, sum = 10 (spare), total += 10 + rolls[3] = 10 + 9 = 19, idx = 3
- Frame 3: rolls[3] = 9, rolls[4] = 0, sum = 9 (open), total += 9, idx = 5

Total = 20 + 19 + 9 = 48 ✓

Now let me think about edge cases and potential issues:

1. What if someone tries to call score() before the game is over? I should raise an error.

2. What about the 10th frame with XXX? rolls would be [..., 10, 10, 10]. Score for 10th frame: 10 + 10 + 10 = 30. ✓

3. What about X1/ in 10th frame? rolls would be [..., 10, 1, 9]. Score: 10 + 1 + 9 = 20. ✓

Let me also think about whether I need to handle the case where score() is called but the game isn't over. The problem says "score() is called only at the very end of the game" but I should still handle it gracefully.

I think my solution looks good. Let me also double-check the 10th frame logic for when the game ends:

10th frame:
- rolls_in_frame == 1:
  - If roll == 10 (strike): need 2 more rolls, game not over
  - If roll < 10: need at least 1 more roll, game not over
- rolls_in_frame == 2:
  - If first == 10 (strike): need 1 more roll, game not over
  - If first < 10 and first + second == 10 (spare): need 1 more roll, game not over
  - If first < 10 and first + second < 10 (open): game over
- rolls_in_frame == 3: game over

This looks correct.

One more thing: I should make sure the error for "cannot roll after game is over" is a ValueError. Let me also consider if the tests might check for specific exception types. The problem statement mentions ValueError and IndexError as examples but says those are just examples. I'll use ValueError for all rule violations.

Actually, wait. Let me re-read the problem. It says:

"This particular exercise requires that you use the raise statement to 'throw' an error when the scoring or playing rules are not followed."

And the examples show both IndexError and ValueError. But I think for bowling, ValueError is more appropriate for all cases. Let me go with ValueError for all.

Let me finalize my solution.

