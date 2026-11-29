# bowling (llamacpp)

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
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")

        if self.frame < 9:
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                if pins == 10:
                    self.frame += 1
                    self.rolls_in_frame = 0
                else:
                    self.rolls_in_frame = 1
            else:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:
            # Frame 10 (index 9)
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first < 10:
                    if first + pins > 10:
                        raise ValueError("pin count exceeds 10 in frame")
                    self.rolls.append(pins)
                    if first + pins == 10:
                        # Spare: one fill ball
                        self.rolls_in_frame = 2
                    else:
                        # Open frame: game over
                        self.rolls_in_frame = 2
                        self.game_over = True
                else:
                    # First ball was a strike
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
            else:
                # Third ball in frame 10
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10 and second < 10:
                    if second + pins > 10:
                        raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.game_over = True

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
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            else:
                if frame < 9:
                    if self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                        # Spare
                        total += 10 + self.rolls[roll_index + 2]
                    else:
                        # Open frame
                        total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
                else:
                    # 10th frame: sum of all remaining rolls
                    total += sum(self.rolls[roll_index:])
                    roll_index = len(self.rolls)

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
- `score(self)` - return the total score

Key rules:
1. 10 frames
2. Each frame: 1 or 2 throws
3. Strike: 10 pins on first throw → frame score = 10 + next 2 throws
4. Spare: 10 pins total in frame → frame score = 10 + next 1 throw
5. Open frame: score = pins knocked down
6. 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball
7. Fill balls in 10th frame don't give additional fill balls

Error cases:
- More than 10 pins in a frame (before 10th)
- Negative pins
- More than 10 pins in 10th frame (between consecutive rolls)
- Too many rolls (game over)
- Scoring before game is complete

Let me think about the implementation:

I'll track:
- `self.rolls` - list of all pins knocked down
- `self.frames` - list of frames, where each frame is a list of rolls

Actually, let me think about this differently. I'll track the rolls and the current frame state.

Let me use:
- `self.rolls` - list of all rolls
- `self.current_frame` - which frame we're in (0-9)
- `self.frame_rolls` - rolls in current frame

Actually, let me think about validation:
- pins must be >= 0 and <= 10
- In frames 1-9: if first roll is 10 (strike), frame is done. If first + second > 10, error.
- In frame 10: 
  - If first roll is 10 (strike), player gets 2 more rolls
  - If first + second is 10 (spare), player gets 1 more roll
  - The fill balls: if first fill ball is 10, second fill ball can be anything 0-10. If first fill ball is not 10, second fill ball must make total <= 10.
  - Wait, actually in the 10th frame: after a strike, you get 2 fill balls. The fill balls are scored independently (you can have X X which is 30). But if the first fill ball is not a strike, the second fill ball must not exceed remaining pins.

Let me reconsider the 10th frame rules:
- If you get a strike (X), you get 2 fill balls
- If you get a spare (/), you get 1 fill ball
- For fill balls: if the first fill ball knocks down all 10 (strike), the pins are reset for the second fill ball. If not, the second fill ball is scored against remaining pins.

So in the 10th frame:
- Roll 1: 0-10
- If roll 1 == 10: 
  - Roll 2: 0-10
  - If roll 2 == 10: Roll 3: 0-10
  - If roll 2 < 10: Roll 3: 0 to (10 - roll 2)
- If roll 1 < 10:
  - Roll 2: 0 to (10 - roll 1)
  - If roll 1 + roll 2 == 10: Roll 3: 0-10
  - If roll 1 + roll 2 < 10: game over

Now for scoring:
- For frames 1-9:
  - Strike: 10 + next 2 rolls
  - Spare: 10 + next 1 roll
  - Open: sum of rolls
- For frame 10: sum of all rolls in that frame

Let me think about how to structure this. I'll keep a flat list of all rolls, and also track frame boundaries.

Actually, let me keep it simpler. I'll track:
- `self.rolls` - flat list of all pins rolled
- `self.frame` - current frame number (0-indexed, 0-9)
- `self.rolls_in_frame` - number of rolls in current frame

For validation in `roll`:
- Check pins is between 0 and 10
- Check game isn't over (can't roll more)
- Check frame constraints

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0  # 0-indexed
        self.rolls_in_frame = 0
        self.game_over = False

    def roll(self, pins):
        if self.game_over:
            raise ValueError("cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        if self.frame < 9:
            # Frames 1-9
            if self.rolls_in_frame == 0:
                if pins == 10:
                    # Strike
                    self.rolls.append(pins)
                    self.frame += 1
                    self.rolls_in_frame = 0
                else:
                    self.rolls.append(pins)
                    self.rolls_in_frame = 1
            else:
                # Second roll in frame
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:
            # Frame 10
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                if self.rolls[-1] < 10:
                    # Not a strike, so this is the second ball
                    if self.rolls[-1] + pins > 10:
                        raise ValueError("pin count exceeds 10 in frame")
                    self.rolls.append(pins)
                    if self.rolls[-2] + self.rolls[-1] == 10:
                        # Spare, get one more
                        self.rolls_in_frame = 2
                    else:
                        # Open frame, game over
                        self.rolls_in_frame = 2
                        self.game_over = True
                else:
                    # Previous was a strike
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
            else:
                # Third roll in frame 10
                # Check: if roll 2 was not a strike, roll 2 + roll 3 <= 10
                if self.rolls[-2] < 10 and self.rolls[-2] + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.game_over = True
```

Wait, I need to be more careful with the 10th frame. Let me re-think.

In the 10th frame:
- rolls_in_frame == 0: first ball. Any 0-10.
- rolls_in_frame == 1: 
  - If first ball was 10 (strike): second ball can be 0-10 (pins reset)
  - If first ball was < 10: second ball must make total <= 10
- rolls_in_frame == 2:
  - We only get here if first ball was 10 (strike) OR first+second was 10 (spare)
  - Wait, no. If first ball was 10, we always get a third ball.
  - If first+second was 10 (spare), we get a third ball.
  - If first ball was 10 and second ball was 10: third ball is 0-10
  - If first ball was 10 and second ball was < 10: third ball must make second+third <= 10
  - If first+second was 10 (spare): third ball is 0-10 (pins reset)

Let me redo:

```python
def roll(self, pins):
    if self.game_over:
        raise ValueError("cannot roll after game is over")
    if pins < 0 or pins > 10:
        raise ValueError("pin count must be between 0 and 10")
    
    if self.frame < 9:
        if self.rolls_in_frame == 0:
            self.rolls.append(pins)
            if pins == 10:
                self.frame += 1
                self.rolls_in_frame = 0
            else:
                self.rolls_in_frame = 1
        else:
            if self.rolls[-1] + pins > 10:
                raise ValueError("pin count exceeds 10 in frame")
            self.rolls.append(pins)
            self.frame += 1
            self.rolls_in_frame = 0
    else:
        # Frame 10
        if self.rolls_in_frame == 0:
            self.rolls.append(pins)
            self.rolls_in_frame = 1
        elif self.rolls_in_frame == 1:
            first = self.rolls[-1]
            if first < 10:
                if first + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                if first + pins == 10:
                    self.rolls_in_frame = 2
                else:
                    self.rolls_in_frame = 2
                    self.game_over = True
            else:
                # first was strike
                self.rolls.append(pins)
                self.rolls_in_frame = 2
        else:  # rolls_in_frame == 2
            # Third ball in 10th frame
            # This happens after: X _ or _/ _
            # If after X X: pins can be 0-10
            # If after X n (n<10): pins must be <= 10-n
            # If after n/ : pins can be 0-10
            second = self.rolls[-1]
            first = self.rolls[-2]
            if first == 10 and second < 10:
                if second + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
            self.rolls.append(pins)
            self.game_over = True
```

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
                # 10th frame strike: sum of all rolls in this frame
                total += self.rolls[roll_index] + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
            roll_index += 1
        else:
            if frame < 9:
                if self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                    # Spare
                    total += 10 + self.rolls[roll_index + 2]
                else:
                    # Open
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                roll_index += 2
            else:
                # 10th frame: sum all remaining rolls
                total += sum(self.rolls[roll_index:])
                roll_index = len(self.rolls)
    
    return total
```

Wait, for the 10th frame, the total is just the sum of all pins in that frame. Let me verify:
- X 1 /: 10 + 1 + 9 = 20 ✓
- X X X: 10 + 10 + 10 = 30 ✓
- 5 / 3: 5 + 5 + 3 = 13 ✓
- 9 0: 9 + 0 = 9 ✓

Yes, for the 10th frame it's just the sum of all rolls in that frame.

Let me also think about edge cases:
- All zeros: 0 rolls of 0. Score = 0.
- All strikes: 12 rolls of 10. Score = 300.

Let me trace all strikes:
- Frame 0: rolls[0]=10, strike, total += 10+10+10=30, roll_index=1
- Frame 1: rolls[1]=10, strike, total += 10+10+10=30, roll_index=2
- ...
- Frame 8: rolls[8]=10, strike, total += 10+10+10=30, roll_index=9
- Frame 9: rolls[9]=10, strike, total += rolls[9]+rolls[10]+rolls[11] = 30, roll_index=10

Total = 300 ✓

Let me trace the example:
Rolls: [10, 5, 5, 9, 0]
- Frame 0: rolls[0]=10, strike, total += 10+5+5=20, roll_index=1
- Frame 1: rolls[1]=5, rolls[2]=5, spare, total += 10+9=19, roll_index=3
- Frame 2: rolls[3]=9, rolls[4]=0, open, total += 9, roll_index=5

Total = 48 ✓

Now let me think about error messages. The problem says:
- `raise IndexError("cannot throw bonus with an open tenth frame")` - hmm, this seems odd. Let me re-read.

Actually, looking at the examples more carefully:
```python
# example when a bonus is attempted with an open frame
raise IndexError("cannot throw bonus with an open tenth frame")

# example when fill balls are invalid
raise ValueError("invalid fill balls")
```

These are just examples of the style. The actual tests will check for specific error types and possibly messages. Let me think about what errors the tests might check:

1. Rolling after game over → ValueError
2. Negative pins → ValueError
3. More than 10 pins → ValueError
4. Scoring before game complete → ValueError (or maybe not tested)

Actually, I think the tests might just check that a ValueError is raised (or maybe a specific exception type). Let me use ValueError for all game rule violations since that's the most common.

Wait, let me reconsider. The problem says "The tests will only pass if you both raise the exception and include a message with it." So I need to make sure I raise with a message.

Let me also consider: what if `score()` is called when the game isn't over? I should raise an error.

Let me also double-check: in the 10th frame, after a strike, if the second fill ball is also a strike, the third fill ball can be 0-10. If the second fill ball is not a strike, the third fill ball must be such that second+third <= 10.

After a spare in the 10th frame, the fill ball can be 0-10 (pins are reset).

I think my logic handles this correctly. Let me also make sure I handle the case where `pins` is not an integer... actually the problem says `pins : int` so I'll assume it's always an int.

Let me also think about whether I need to handle the case where someone calls `roll` with a negative number or > 10. Yes:
- pins < 0: ValueError
- pins > 10: ValueError

Let me finalize my solution:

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
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        if self.frame < 9:
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                if pins == 10:
                    self.frame += 1
                    self.rolls_in_frame = 0
                else:
                    self.rolls_in_frame = 1
            else:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:
            # Frame 10
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first < 10:
                    if first + pins > 10:
                        raise ValueError("pin count exceeds 10 in frame")
                    self.rolls.append(pins)
                    if first + pins == 10:
                        self.rolls_in_frame = 2
                    else:
                        self.rolls_in_frame = 2
                        self.game_over = True
                else:
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
            else:
                first = self.rolls[-2]
                second = self.rolls[-1]
                if first == 10 and second < 10:
                    if second + pins > 10:
                        raise ValueError("pin count exceeds 10 in frame")
                self.rolls.append(pins)
                self.game_over = True

    def score(self):
        if not self.game_over:
            raise ValueError("cannot score before game is over")
        
        total = 0
        roll_index = 0
        
        for frame in range(10):
            if self.rolls[roll_index] == 10:
                if frame < 9:
                    total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                else:
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                roll_index += 1
            else:
                if frame < 9:
                    if self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                        total += 10 + self.rolls[roll_index + 2]
                    else:
                        total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
                else:
                    total += sum(self.rolls[roll_index:])
                    roll_index = len(self.rolls)
        
        return total
```

Hmm wait, I realize there might be an issue. What if the game ends early? Like if in frame 10, we have an open frame (e.g., 9 0). Then game_over is True and we have only 2 rolls in frame 10. In the score function, for frame 9 (0-indexed), we'd do `sum(self.rolls[roll_index:])` which would be 9+0=9. That's correct.

What about a spare in frame 10? Like 5 5 3. Then we have 3 rolls in frame 10. `sum(self.rolls[roll_index:])` = 5+5+3 = 13. Correct.

What about a strike in frame 10? Like 10 10 10. `sum(self.rolls[roll_index:])` = 30. Correct.
Or 10 5 3. `sum(self.rolls[roll_index:])` = 18. Correct.

I think this is correct. Let me also verify the game_over logic:
- After 10 frames (frames 0-9), if frame 10 is open: game_over after 2 rolls in frame 10. ✓
- After 10 frames, if frame 10 is spare: game_over after 3 rolls in frame 10. ✓
- After 10 frames, if frame 10 is strike: game_over after 3 rolls in frame 10. ✓

Wait, I need to double-check: when does `self.game_over` get set to True for the 10th frame?

In my code:
- rolls_in_frame == 1, first < 10, first + pins < 10: game_over = True (open frame)
- rolls_in_frame == 1, first < 10, first + pins == 10: rolls_in_frame = 2 (spare, need one more)
- rolls_in_frame == 1, first == 10: rolls_in_frame = 2 (strike, need one more)
- rolls_in_frame == 2: game_over = True (third ball done)

This looks correct.

One more thing: what about the case where the game hasn't reached frame 10 yet? Like if we're in frame 5 and the player tries to call score(). In that case, `self.game_over` is False, so we raise ValueError. Good.

I think the solution is complete. Let me write the final version.

Actually, wait. Let me reconsider the error for rolling after game over. The problem statement mentions:
```python
raise IndexError("cannot throw bonus with an open tenth frame")
```

Hmm, but that's just an example of the style. I'll use ValueError for all errors since that's more appropriate for logical errors in the game.

Actually, I just realized I should double-check: what if someone rolls a negative number? Like `roll(-1)`. I should catch that.

My check `if pins < 0 or pins > 10` handles that.

I'm satisfied with the solution. Let me write the final version.
