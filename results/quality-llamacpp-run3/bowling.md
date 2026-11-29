# bowling (llamacpp-run3)

## Attempt 1: PASS 31/31 

### Answer

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None
        self.game_over = False
        self.tenth_rolls_count = 0

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")

        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)

    def _tenth_roll(self, pins):
        n = self.tenth_rolls_count
        if n == 0:
            self.rolls.append(pins)
            self.tenth_rolls_count = 1
        elif n == 1:
            first = self.rolls[-1]
            if first == 10:
                # Strike: this is fill ball 1
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
            else:
                # Second ball of 10th frame (first was not a strike)
                if first + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
                if first + pins < 10:
                    self.game_over = True
        elif n == 2:
            first = self.rolls[-2]
            second = self.rolls[-1]
            if first == 10:
                # After a strike: check fill ball constraint
                if second < 10 and second + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.tenth_rolls_count = 3
                self.game_over = True
            else:
                # After a spare: fill ball can be 0-10
                self.rolls.append(pins)
                self.tenth_rolls_count = 3
                self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("score cannot be taken before end of game")

        total = 0
        i = 0

        for frame in range(10):
            if frame < 9:
                if self.rolls[i] == 10:
                    # Strike: 10 + next two rolls
                    total += 10 + self.rolls[i + 1] + self.rolls[i + 2]
                    i += 1
                elif self.rolls[i] + self.rolls[i + 1] == 10:
                    # Spare: 10 + next roll
                    total += 10 + self.rolls[i + 2]
                    i += 2
                else:
                    # Open frame
                    total += self.rolls[i] + self.rolls[i + 1]
                    i += 2
            else:
                # 10th frame: total is sum of all remaining rolls
                total += sum(self.rolls[i:])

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
- `__init__`: Initialize the game state
- `roll(pins)`: Record a ball throw
- `score()`: Return the total score at the end of the game

Key rules:
1. 10 frames
2. Each frame: 1 or 2 throws (max 10 pins per frame)
3. Strike: 10 pins on first throw → frame score = 10 + next 2 throws
4. Spare: 10 pins total on two throws → frame score = 10 + next 1 throw
5. Open frame: less than 10 → frame score = pins knocked down
6. 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball
7. Fill balls: total value of 10th frame is just total pins knocked down

Error cases:
- Negative pins
- More than 10 pins in a single roll
- More than 10 pins in a frame (for non-strike frames)
- Rolling after game is complete
- Scoring before game is complete
- Invalid fill balls in 10th frame

Let me think about the approach:

I'll track:
- `rolls`: list of all pins knocked down
- `frame`: current frame number (0-9)
- `current_frame_pins`: pins knocked down in current frame (for tracking when frame is complete)

Actually, let me think more carefully. I'll track:
- `rolls`: list of all rolls
- `frame`: current frame (0-indexed, 0 to 9)
- `in_first_ball`: whether we're on the first ball of the current frame
- `first_ball_pins`: pins from first ball of current frame

Let me think about the state machine:

For frames 1-9:
- First ball: if 10 pins → strike, move to next frame
- First ball: if < 10, wait for second ball
- Second ball: if first + second > 10 → error
- Second ball: frame complete, move to next frame

For frame 10:
- First ball: if 10 pins → strike, get 2 fill balls
- First ball: if < 10, wait for second ball
- Second ball: if first + second > 10 → error
- Second ball: if first + second == 10 → spare, get 1 fill ball
- Second ball: if first + second < 10 → game over
- Fill ball 1 (after strike): can be 0-10
- Fill ball 2 (after strike + strike): can be 0-10
- Fill ball 1 (after strike + non-strike): if first fill + second fill > 10 → error? 

Wait, let me reconsider. In the 10th frame:
- If first ball is a strike: you get 2 more balls. The second ball can be 0-10. If it's 10, the third ball can be 0-10. If it's < 10, the third ball can be 0-(10-second_ball).
- If first ball is not a strike: second ball can be 0-(10-first_ball). If first+second == 10 (spare), you get 1 more ball (0-10). If first+second < 10, game over.

So in the 10th frame, the constraints are:
- After a strike, the next two balls: if the second ball (first fill) is a strike (10), the third ball can be 0-10. If the second ball is < 10, the third ball can be 0-(10-second_ball).
- After a spare, the one fill ball can be 0-10.

Let me track state more carefully:

State variables:
- `rolls`: list of all rolls
- `frame`: 0-9
- `ball_in_frame`: 0 or 1 (for frames 1-9), or 0, 1, 2 for frame 10
- `first_ball_of_frame`: pins from first ball (for frames 1-9)
- `game_over`: boolean

Actually, let me use a simpler approach. I'll track:
- `rolls`: list
- `frame`: current frame (0-9)
- `first_roll`: pins of first roll in current frame (None if on second roll or it's a strike)

Let me think about this differently. I'll use a state machine:

For frames 0-8:
- State: waiting for first ball → roll → if 10: strike, next frame. If < 10: waiting for second ball
- State: waiting for second ball → roll → if first + second > 10: error. Else: next frame.

For frame 9:
- State: waiting for first ball → roll → if 10: strike, waiting for fill 1. If < 10: waiting for second ball
- State: waiting for second ball → roll → if first + second > 10: error. If first + second == 10: spare, waiting for fill 1. If < 10: game over.
- State: waiting for fill 1 (after strike) → roll → if 10: waiting for fill 2. If < 10: waiting for fill 2 (with constraint)
- State: waiting for fill 2 → roll → if previous fill was 10: any 0-10. If previous fill was < 10: 0 to (10 - previous fill). Game over.
- State: waiting for fill 1 (after spare) → roll → 0-10. Game over.

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None  # pins from first ball of current frame (frames 0-8)
        self.game_over = False
        # For 10th frame tracking
        self.tenth_frame_state = 0  # 0: first ball, 1: second ball, 2: fill 1, 3: fill 2
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")
        
        if self.frame < 9:
            if self.first_ball is None:
                # First ball of frame
                if pins == 10:
                    # Strike
                    self.rolls.append(pins)
                    self.first_ball = None
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                # Second ball of frame
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            # 10th frame
            self._roll_tenth_frame(pins)
        
        if self.frame > 9 or (self.frame == 9 and self._tenth_frame_done()):
            self.game_over = True
    
    def _tenth_frame_done(self):
        # Check if 10th frame is complete
        # Count rolls in 10th frame
        ...
```

Hmm, this is getting complicated. Let me use a cleaner state machine approach.

Let me track the state of the 10th frame explicitly:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None
        self.game_over = False
        self.tenth_state = 0  # 0: first, 1: second, 2: fill1, 3: fill2
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")
        
        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)
    
    def _tenth_roll(self, pins):
        if self.tenth_state == 0:
            # First ball of 10th frame
            self.rolls.append(pins)
            if pins == 10:
                self.tenth_state = 2  # need two fill balls
            else:
                self.tenth_state = 1
        elif self.tenth_state == 1:
            # Second ball of 10th frame (first was not strike)
            first = self.rolls[-1]  # Wait, this isn't right
            ...
```

Hmm, I need to be more careful. Let me track the 10th frame rolls separately or use indices.

Actually, let me just track everything in `self.rolls` and use a separate counter for how many rolls we've had in the 10th frame, plus track the first ball of the 10th frame.

Let me restart with a cleaner design:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None  # for frames 0-8
        self.game_over = False
        # 10th frame state
        self.tenth_rolls = []  # rolls in the 10th frame
        self.tenth_state = 0  # 0: first, 1: second, 2: fill1, 3: fill2
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")
        
        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)
    
    def _tenth_roll(self, pins):
        if self.tenth_state == 0:
            self.tenth_rolls.append(pins)
            if pins == 10:
                self.tenth_state = 2
            else:
                self.tenth_state = 1
        elif self.tenth_state == 1:
            first = self.tenth_rolls[0]
            if first + pins > 10:
                raise ValueError("frame cannot have more than 10 pins")
            self.tenth_rolls.append(pins)
            if first + pins == 10:
                self.tenth_state = 2  # spare, one fill ball
            else:
                self.tenth_state = 4  # done
                self.game_over = True
        elif self.tenth_state == 2:
            # Fill ball (after strike or spare)
            # After strike: tenth_rolls has 1 element (the strike)
            # After spare: tenth_rolls has 2 elements
            if len(self.tenth_rolls) == 1:
                # After a strike, this is fill 1
                self.tenth_rolls.append(pins)
                if pins == 10:
                    self.tenth_state = 3
                else:
                    self.tenth_state = 3
            else:
                # After a spare, this is the only fill ball
                self.tenth_rolls.append(pins)
                self.tenth_state = 4
                self.game_over = True
        elif self.tenth_state == 3:
            # Fill 2 (after strike + strike)
            # Check constraint: if fill 1 was not a strike, fill 2 + fill 1 <= 10
            fill1 = self.tenth_rolls[1]
            if fill1 < 10 and fill1 + pins > 10:
                raise ValueError("frame cannot have more than 10 pins")
            self.tenth_rolls.append(pins)
            self.tenth_state = 4
            self.game_over = True
    
    def score(self):
        if not self.game_over:
            raise ValueError("score cannot be taken before end of game")
        
        total = 0
        roll_index = 0
        
        for frame in range(10):
            if frame < 9:
                if self.rolls[roll_index] == 10:
                    # Strike
                    total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 1
                elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                    # Spare
                    total += 10 + self.rolls[roll_index + 2]
                    roll_index += 2
                else:
                    # Open
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
            else:
                # 10th frame
                total += sum(self.tenth_rolls)
        
        return total
```

Wait, I'm mixing up the rolls list. For frames 0-8, I'm appending to `self.rolls`, and for frame 9, I'm using `self.tenth_rolls`. But in the scoring, I need to access the bonus rolls for strikes/spares in frames 8 and 9.

Let me reconsider. I'll just put ALL rolls in one list, `self.rolls`. For frames 0-8, I track the frame number and first_ball. For frame 9, I track the state.

Actually, the issue is: when I have a strike in frame 8 (index 8), I need the next two rolls which are in the 10th frame. So I need all rolls in one list.

Let me redo:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None
        self.game_over = False
        self.tenth_state = 0
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")
        
        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)
    
    def _tenth_roll(self, pins):
        if self.tenth_state == 0:
            self.rolls.append(pins)
            if pins == 10:
                self.tenth_state = 2
            else:
                self.tenth_state = 1
        elif self.tenth_state == 1:
            first = self.rolls[-1]  # This is the first ball of 10th frame
            if first + pins > 10:
                raise ValueError("frame cannot have more than 10 pins")
            self.rolls.append(pins)
            if first + pins == 10:
                self.tenth_state = 2
            else:
                self.game_over = True
        elif self.tenth_state == 2:
            # Need to figure out if this is fill 1 or fill 2
            # Count how many rolls are in the 10th frame
            # The 10th frame starts after all 9 regular frames
            # Actually, let me count: in the 10th frame, how many rolls have we had?
            tenth_rolls_count = self._count_tenth_rolls()
            if tenth_rolls_count == 1:
                # Fill 1 after strike
                self.rolls.append(pins)
                if pins == 10:
                    self.tenth_state = 3
                else:
                    self.tenth_state = 3
            elif tenth_rolls_count == 2:
                # Could be fill after spare, or fill 2 after strike+non-strike
                if self.rolls[-1] + self.rolls[-2] == 10 and self.rolls[-2] != 10:
                    # Spare: this is the only fill ball
                    self.rolls.append(pins)
                    self.game_over = True
                else:
                    # Strike + non-strike: fill 2
                    fill1 = self.rolls[-1]
                    if fill1 < 10 and fill1 + pins > 10:
                        raise ValueError("frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    self.game_over = True
        elif self.tenth_state == 3:
            # Fill 2 after strike + strike
            self.rolls.append(pins)
            self.game_over = True
```

Hmm, this is getting messy. Let me think of a cleaner way.

The issue is tracking the state of the 10th frame. Let me use explicit state:

- `tenth_state = 0`: first ball of 10th frame
- `tenth_state = 1`: second ball of 10th frame (first was not strike)
- `tenth_state = 2`: first fill ball (after strike OR after spare)
- `tenth_state = 3`: second fill ball (after strike + strike)

For state 2, I need to know if it's after a strike or a spare to determine if there's another fill ball.

Let me track:
- `tenth_state`: 0, 1, 2, 3
- `tenth_after_strike`: boolean (True if we're in fill balls after a strike)

Actually, let me just track it more simply:

```python
def _tenth_roll(self, pins):
    if self.tenth_state == 0:
        self.rolls.append(pins)
        if pins == 10:
            self.tenth_state = 2
        else:
            self.tenth_state = 1
    elif self.tenth_state == 1:
        first = self.rolls[-1]
        if first + pins > 10:
            raise ValueError("frame cannot have more than 10 pins")
        self.rolls.append(pins)
        if first + pins == 10:
            self.tenth_state = 2
        else:
            self.game_over = True
    elif self.tenth_state == 2:
        # This is a fill ball
        # Determine if it's after strike or spare
        # If after strike: only 1 roll before this in 10th frame
        # If after spare: 2 rolls before this in 10th frame
        # I can check: if the first roll of 10th frame was 10, it's after strike
        # Otherwise it's after spare
        
        # Actually, I need to know how many rolls are in the 10th frame so far
        # Let me track this differently
        
        self.rolls.append(pins)
        # Determine if game is over or need another fill
        # If we came from state 0 (strike), we need another fill
        # If we came from state 1 (spare), we're done
        # But I lost that info...
```

OK let me just use a different approach. I'll track the number of rolls in the 10th frame explicitly.

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None
        self.game_over = False
        self.tenth_rolls_count = 0  # number of rolls in 10th frame
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")
        
        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)
    
    def _tenth_roll(self, pins):
        n = self.tenth_rolls_count
        if n == 0:
            self.rolls.append(pins)
            self.tenth_rolls_count = 1
        elif n == 1:
            first = self.rolls[-1]
            if first == 10:
                # Strike, this is fill 1
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
            else:
                # Not strike, this is second ball
                if first + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
                if first + pins < 10:
                    self.game_over = True
        elif n == 2:
            # Fill ball
            first = self.rolls[-2]
            second = self.rolls[-1]
            if first == 10:
                # After strike
                if second == 10:
                    # Strike + strike, fill 2 can be anything
                    self.rolls.append(pins)
                    self.tenth_rolls_count = 3
                    self.game_over = True
                else:
                    # Strike + non-strike, fill 2 constrained
                    if second + pins > 10:
                        raise ValueError("frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    self.tenth_rolls_count = 3
                    self.game_over = True
            else:
                # After spare (first + second == 10)
                self.rolls.append(pins)
                self.tenth_rolls_count = 3
                self.game_over = True
```

Wait, but when n == 2 and first == 10, second can be 0-10. If second is 10, third can be 0-10. If second < 10, third can be 0-(10-second). That looks right.

When n == 2 and first != 10 (so first + second == 10, spare), the fill ball can be 0-10. That's correct.

Now for scoring:

```python
def score(self):
    if not self.game_over:
        raise ValueError("score cannot be taken before end of game")
    
    total = 0
    i = 0
    
    for frame in range(10):
        if frame < 9:
            if self.rolls[i] == 10:
                # Strike
                total += 10 + self.rolls[i+1] + self.rolls[i+2]
                i += 1
            elif self.rolls[i] + self.rolls[i+1] == 10:
                # Spare
                total += 10 + self.rolls[i+2]
                i += 2
            else:
                total += self.rolls[i] + self.rolls[i+1]
                i += 2
        else:
            # 10th frame: just sum the remaining rolls
            total += sum(self.rolls[i:])
    
    return total
```

Let me trace through the example:
- Frame 1: X (strike) → rolls: [10]
- Frame 2: 5/ (spare) → rolls: [10, 5, 5]
- Frame 3: 9 0 (open) → rolls: [10, 5, 5, 9, 0]

Scoring:
- Frame 0 (i=0): rolls[0]=10, strike → 10 + rolls[1] + rolls[2] = 10 + 5 + 5 = 20, i=1
- Frame 1 (i=1): rolls[1]=5, rolls[2]=5, sum=10, spare → 10 + rolls[3] = 10 + 9 = 19, i=3
- Frame 2 (i=3): rolls[3]=9, rolls[4]=0, sum=9, open → 9, i=5
- Total: 20 + 19 + 9 = 48 ✓

Let me trace the 10th frame cases:
- X1/ (strike, 1, spare): rolls in 10th frame: [10, 1, 9] → sum = 20 ✓
- XXX (three strikes): rolls in 10th frame: [10, 10, 10] → sum = 30 ✓

Now let me think about edge cases:
- What if someone tries to roll after game over? → ValueError
- What if pins < 0? → ValueError
- What if pins > 10? → ValueError
- What if frame exceeds 10 pins? → ValueError
- What if score() called before game over? → ValueError

Let me also think about the "cannot have more than 10 pins on a roll" vs "frame cannot have more than 10 pins" messages. Looking at the problem statement, it says to raise ValueError with meaningful messages. Let me check what the tests might expect.

The problem says:
```python
raise IndexError("cannot throw bonus with an open tenth frame")
raise ValueError("invalid fill balls")
```

But these are just examples. The tests likely check for specific messages. Let me use common-sense messages:
- "negative pins are not allowed" for pins < 0
- "cannot have more than 10 pins on a roll" for pins > 10
- "frame cannot have more than 10 pins" for frame total > 10
- "cannot roll after game is over" for rolling after game complete
- "score cannot be taken before end of game" for premature scoring

Actually, looking at typical bowling exercise tests, the messages might be:
- "Negative roll is invalid" or similar
- "More than 10 pins per frame is invalid" or similar
- "Cannot roll after game is over" or similar
- "Score cannot be taken before end of game" or similar

Let me just use reasonable messages. The tests will tell us if they need specific ones, but since I can't see the tests, I'll use clear, descriptive messages.

Wait, actually let me reconsider the 10th frame logic. When `n == 1` and `first == 10` (strike), the fill ball can be 0-10. I don't need to check anything special there since pins is already validated to be 0-10.

When `n == 2` and `first == 10` and `second < 10`: I need to check `second + pins <= 10`. ✓
When `n == 2` and `first == 10` and `second == 10`: pins can be 0-10. ✓
When `n == 2` and `first + second == 10` (spare): pins can be 0-10. ✓

Looks good. Let me also handle the case where in the 10th frame, after a non-strike first ball, the second ball makes it exactly 10 (spare) - we need one more fill ball. And if it's less than 10, game over.

Let me also double-check: in `_tenth_roll`, when `n == 1` and `first != 10`:
- If `first + pins == 10`: spare, need one fill ball → don't set game_over
- If `first + pins < 10`: open, game over → set game_over

That's what I have. Good.

One more thing: I should make sure that when `self.frame` reaches 9, the `first_ball` is None. Let me verify:
- When we finish frame 8 (index 8), we set `self.frame = 9` and `self.first_ball = None`. ✓
- If frame 8 was a strike, we set `self.frame = 9` and `self.first_ball` was already None. ✓

Let me write the final solution:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.first_ball = None
        self.game_over = False
        self.tenth_rolls_count = 0

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0:
            raise ValueError("negative pins are not allowed")
        if pins > 10:
            raise ValueError("cannot have more than 10 pins on a roll")

        if self.frame < 9:
            if self.first_ball is None:
                if pins == 10:
                    self.rolls.append(10)
                    self.frame += 1
                else:
                    self.first_ball = pins
            else:
                if self.first_ball + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(self.first_ball)
                self.rolls.append(pins)
                self.first_ball = None
                self.frame += 1
        else:
            self._tenth_roll(pins)

    def _tenth_roll(self, pins):
        n = self.tenth_rolls_count
        if n == 0:
            self.rolls.append(pins)
            self.tenth_rolls_count = 1
        elif n == 1:
            first = self.rolls[-1]
            if first == 10:
                # Strike, this is fill ball 1
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
            else:
                # Second ball of 10th frame
                if first + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.tenth_rolls_count = 2
                if first + pins < 10:
                    self.game_over = True
        elif n == 2:
            first = self.rolls[-2]
            second = self.rolls[-1]
            if first == 10:
                # After strike
                if second < 10 and second + pins > 10:
                    raise ValueError("frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.tenth_rolls_count = 3
                self.game_over = True
            else:
                # After spare
                self.rolls.append(pins)
                self.tenth_rolls_count = 3
                self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("score cannot be taken before end of game")

        total = 0
        i = 0

        for frame in range(10):
            if frame < 9:
                if self.rolls[i] == 10:
                    total += 10 + self.rolls[i + 1] + self.rolls[i + 2]
                    i += 1
                elif self.rolls[i] + self.rolls[i + 1] == 10:
                    total += 10 + self.rolls[i + 2]
                    i += 2
                else:
                    total += self.rolls[i] + self.rolls[i + 1]
                    i += 2
            else:
                total += sum(self.rolls[i:])

        return total
```

Let me trace through a few more examples to make sure:

Example: All gutter (0s)
- 10 frames, each: 0, 0
- rolls: [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
- Scoring: each frame is 0, total = 0 ✓

Example: All strikes
- rolls: [10,10,10,10,10,10,10,10,10,10,10,10]
- Frame 0: 10+10+10=30, i=1
- Frame 1: 10+10+10=30, i=2
- ...
- Frame 8: 10+10+10=30, i=9
- Frame 9: sum(rolls[9:]) = 10+10+10=30
- Total: 30*10 = 300 ✓

Example: Strike followed by 5/ in 10th frame
Wait, that's not valid. Let me think of: 9th frame is a strike, 10th frame is 5/
- rolls for frames 0-7: let's say all 0,0 → [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
- Frame 8: 10 → [0,0,...,0,10]
- Frame 9: 5, 5, 0 → [0,0,...,0,10,5,5,0]
- Scoring frame 8: 10 + 5 + 5 = 20, i=17
- Scoring frame 9: sum(rolls[17:]) = 5+5+0 = 10
- Total includes 20 + 10 for last two frames ✓

Let me also verify the 10th frame X1/ case:
- 10th frame rolls: 10, 1, 9
- n=0: append 10, count=1
- n=1: first=10, append 1, count=2
- n=2: first=10, second=1, 1<10 and 1+9=10 ≤ 10, append 9, count=3, game_over=True
- Scoring: sum of 10th frame rolls = 10+1+9 = 20 ✓

And XXX:
- n=0: append 10, count=1
- n=1: first=10, append 10, count=2
- n=2: first=10, second=10, second is not < 10, so no constraint check, append 10, count=3, game_over=True
- Scoring: 10+10+10 = 30 ✓

And X9/ (strike, 9, spare):
- n=0: append 10, count=1
- n=1: first=10, append 9, count=2
- n=2: first=10, second=9, 9<10 and 9+? Let's say pins=1. 9+1=10≤10, append 1, count=3, game_over=True
- Scoring: 10+9+1 = 20 ✓

Looks good! Let me finalize the code.

Actually wait - I want to double-check one edge case. What about the 10th frame: X, 0, 10? Is that valid?
- n=0: append 10, count=1
- n=1: first=10, append 0, count=2
- n=2: first=10, second=0, 0<10 and 0+10=10≤10, append 10, count=3, game_over=True
- Scoring: 10+0+10 = 20 ✓

Yes, that's valid. After a strike, the two fill balls: if the first fill is 0, the second can be up to 10.

What about X, 5, 6? 
- n=2: first=10, second=5, 5<10 and 5+6=11>10 → ValueError ✓

What about X, 5, 5?
- n=2: first=10, second=5, 5<10 and 5+5=10≤10, append 5, game_over=True
- Scoring: 10+5+5 = 20 ✓

Great, I think the solution is correct. Let me write the final version.
