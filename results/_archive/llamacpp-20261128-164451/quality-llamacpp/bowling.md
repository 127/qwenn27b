# bowling (llamacpp)

## Answer

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.game_over = False
        self.frame = 0
        self.balls_in_frame = 0
        self.first_ball_pins = 0

    def roll(self, pins):
        if self.game_over:
            raise ValueError("Cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")

        if self.frame < 9:
            self._roll_regular_frame(pins)
        else:
            self._roll_tenth_frame(pins)

        self.rolls.append(pins)

    def _roll_regular_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
            if pins == 10:
                self._advance_frame()
        else:
            if self.first_ball_pins + pins > 10:
                raise ValueError("Frame cannot have more than 10 pins")
            self._advance_frame()

    def _roll_tenth_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
        elif self.balls_in_frame == 1:
            self.balls_in_frame = 2
            if self.first_ball_pins != 10:
                if self.first_ball_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            if self.first_ball_pins != 10 and self.first_ball_pins + pins < 10:
                self.game_over = True
        elif self.balls_in_frame == 2:
            self.balls_in_frame = 3
            if self.first_ball_pins == 10 and self.rolls[-1] != 10:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            self.game_over = True

    def _advance_frame(self):
        self.frame += 1
        self.balls_in_frame = 0
        self.first_ball_pins = 0

    def score(self):
        if not self.game_over:
            raise ValueError("Cannot score before game is over")
        total = 0
        roll_index = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[roll_index] == 10:
                    total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 1
                elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                    total += 10 + self.rolls[roll_index + 2]
                    roll_index += 2
                else:
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
            else:
                total += sum(self.rolls[roll_index:])
        return total
```

## Reasoning

Let me think through the bowling scoring problem carefully.

I need to implement a `BowlingGame` class with:
- `__init__(self)` - initialize the game
- `roll(self, pins)` - record a ball throw
- `score(self)` - return the total score (only valid at end of game)

Key rules:
1. 10 frames
2. Each frame: 1 or 2 throws (max 10 pins total per frame, except 10th frame)
3. Open frame: score = pins knocked down
4. Spare: 10 + next throw
5. Strike: 10 + next two throws
6. 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball
7. Fill balls: total is just sum of all pins in 10th frame

Error cases:
- More than 10 pins in a single roll → ValueError
- Negative pins → ValueError
- More than 10 pins in a frame (first two balls) → ValueError
- More rolls than allowed (e.g., rolling after game is complete) → ValueError
- Scoring before game is complete → ValueError
- Invalid fill balls in 10th frame → ValueError

Let me think about the state I need to track:
- `self.rolls` - list of all pins knocked down
- `self.frames` - maybe not needed if I track rolls
- I need to know when the game is over

Let me think about when the game is over:
- After 10 frames are complete
- A frame is complete when:
  - Strike (first ball is 10)
  - Two balls sum to 10 (spare)
  - Two balls sum to less than 10 (open)
  - 10th frame: complete when appropriate number of fill balls are thrown

Let me track state more carefully:
- `self.rolls` - list of all rolls
- `self.frame` - current frame number (0-9)
- `self.balls_in_frame` - how many balls thrown in current frame
- `self.frame_score` - pins knocked down in current frame (for non-strike frames)
- `self.game_over` - whether the game is complete

Actually, let me think about this differently. Let me track:
- `self.rolls` - list of all pins
- Determine frame boundaries and scoring from the rolls list

For validation in `roll()`:
- pins must be 0-10
- Can't roll more than needed
- In frames 1-9: if first ball is 10 (strike), frame is done. If first + second >= 10, frame is done.
- In frame 10: more complex

Let me think about the state machine:
- `self.rolls` - all rolls so far
- `self.frame` - 0 to 9 (which frame we're in)
- `self.balls_in_frame` - 0, 1, or 2 (for frames 1-9)
- `self.first_ball` - pins of first ball in current frame (for frames 1-9)
- For frame 10: `self.balls_in_frame` can be 0, 1, 2, or 3

Actually, let me simplify. I'll track:
- `self.rolls` - list of all rolls
- `self.frame` - current frame (0-indexed, 0-9)
- `self.balls_in_frame` - number of balls in current frame
- `self.frame_pins` - total pins in current frame (for validation)

Wait, let me think more carefully about the 10th frame:
- Ball 1: if strike (10), need 2 more balls
- Ball 1: if not strike, ball 2: if spare (sum=10), need 1 more ball
- Ball 1: if not strike, ball 2: if not spare, frame done
- Ball 2 (after strike): if strike again, still need 1 more ball
- Ball 3: always the last ball

For the 10th frame validation:
- After ball 1 (if strike): ball 2 can be 0-10
- After ball 2 (if ball 1 was strike and ball 2 was strike): ball 3 can be 0-10
- After ball 2 (if ball 1 was strike and ball 2 was not strike): ball 3 can be 0-(10-ball2)
- After ball 1 (if not strike): ball 2 can be 0-(10-ball1)
- After ball 2 (if spare): ball 3 can be 0-10

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0  # 0-9
        self.balls_in_frame = 0
        self.frame_pins = 0  # pins knocked in current frame
        self.game_over = False
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("Cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")
        
        if self.frame < 9:  # Frames 1-9
            if self.balls_in_frame == 0:
                # First ball of frame
                self.balls_in_frame = 1
                self.frame_pins = pins
                if pins == 10:  # Strike
                    self._next_frame()
            else:  # Second ball of frame
                if self.frame_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
                self.balls_in_frame = 2
                self.frame_pins += pins
                self._next_frame()
        else:  # Frame 10
            self._roll_tenth_frame(pins)
        
        self.rolls.append(pins)
    
    def _roll_tenth_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.frame_pins = pins
        elif self.balls_in_frame == 1:
            self.balls_in_frame = 2
            # If first ball was strike, second ball can be anything 0-10
            # If first ball was not strike, second ball + first ball <= 10
            if self.rolls[-1] != 10:
                if self.frame_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            self.frame_pins += pins
            # Check if frame is complete
            if self.rolls[-1] != 10 and self.frame_pins < 10:
                # Open frame, game over
                self.game_over = True
            # If strike or spare, need more balls
        elif self.balls_in_frame == 2:
            self.balls_in_frame = 3
            # Third ball validation
            # If balls 1&2 were strike+non-strike, ball 3 + ball 2 <= 10
            # Otherwise, ball 3 can be 0-10
            if self.rolls[-2] == 10 and self.rolls[-1] != 10:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            self.frame_pins += pins
            self.game_over = True
    
    def _next_frame(self):
        self.frame += 1
        self.balls_in_frame = 0
        self.frame_pins = 0
        if self.frame == 10:
            self.game_over = True  # Wait, this is wrong. Frame 10 still needs rolls.
    
    def score(self):
        if not self.game_over:
            raise ValueError("Cannot score before game is over")
        # Calculate score
        ...
```

Wait, I'm overcomplicating this. Let me reconsider.

The game is over when:
- Frames 1-9 are all complete AND frame 10 is complete
- Frame 10 is complete when:
  - 2 balls thrown and sum < 10 (open)
  - 2 balls thrown and sum = 10 (spare) AND 1 fill ball thrown
  - 1 ball (strike) AND 2 fill balls thrown
  - 2 balls (strike + non-strike) AND 1 fill ball thrown
  - 3 balls (strike + strike + anything)

Actually, the 10th frame always ends after:
- 2 balls if open
- 3 balls if spare or strike

Let me reconsider the state tracking. Let me just use `self.rolls` and track the current state.

Let me restart with a cleaner approach:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.game_over = False
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("Cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")
        
        # Determine current frame and position
        # I need to figure out where we are in the game
        
        # Let me track frame state
        ...
```

Hmm, the problem is I need to know the current state to validate. Let me use explicit state tracking.

Let me think about it as: I track which frame I'm in and what state within that frame.

States for frames 1-9:
- START: beginning of frame
- FIRST_BALL: after first ball (not a strike)
- (STRIKE: frame complete, move to next)

States for frame 10:
- START: beginning of frame
- AFTER_FIRST: after first ball
- AFTER_SECOND: after second ball
- COMPLETE: game over

Let me use a simpler approach:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.game_over = False
        # Track state
        self.frame = 0  # 0-9
        self.balls_in_frame = 0
        self.first_ball_pins = 0  # for current frame
    
    def roll(self, pins):
        if self.game_over:
            raise ValueError("Cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")
        
        if self.frame < 9:
            self._roll_regular_frame(pins)
        else:
            self._roll_tenth_frame(pins)
        
        self.rolls.append(pins)
    
    def _roll_regular_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
            if pins == 10:
                self._advance_frame()
        else:
            if self.first_ball_pins + pins > 10:
                raise ValueError("Frame cannot have more than 10 pins")
            self.balls_in_frame = 2
            self._advance_frame()
    
    def _roll_tenth_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
        elif self.balls_in_frame == 1:
            self.balls_in_frame = 2
            if self.first_ball_pins != 10:
                if self.first_ball_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            # Game not over yet (need fill ball if strike or spare)
            if self.first_ball_pins != 10 and self.first_ball_pins + pins < 10:
                self.game_over = True
        elif self.balls_in_frame == 2:
            self.balls_in_frame = 3
            # Validate third ball
            # If second ball was not a strike (i.e., first was strike, second was not),
            # then second + third <= 10
            if self.rolls and self.rolls[-1] != 10 and self.first_ball_pins == 10:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            self.game_over = True
    
    def _advance_frame(self):
        self.frame += 1
        self.balls_in_frame = 0
        self.first_ball_pins = 0
        if self.frame == 10:
            # Don't set game_over here, frame 10 still needs rolls
            pass
        # Actually, game_over should only be set after frame 10 is complete
    
    def score(self):
        if not self.game_over:
            raise ValueError("Cannot score before game is over")
        total = 0
        roll_index = 0
        for frame in range(10):
            if self.rolls[roll_index] == 10:  # Strike
                if frame < 9:
                    total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 1
                else:  # 10th frame strike
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 3
            elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:  # Spare
                if frame < 9:
                    total += 10 + self.rolls[roll_index + 2]
                    roll_index += 2
                else:  # 10th frame spare
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 3
            else:  # Open
                total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                roll_index += 2
        return total
```

Wait, I need to double-check the 10th frame scoring. In the 10th frame:
- If strike: score = 10 + next two balls (which are the fill balls)
- If spare: score = 10 + next one ball (which is the fill ball)
- If open: score = sum of two balls

But since the 10th frame is the last frame, the "next" balls are just the fill balls in the same frame. So:
- Strike in 10th: total = 10 + ball2 + ball3 (all in 10th frame)
- Spare in 10th: total = 10 + ball3 (all in 10th frame)
- Open in 10th: total = ball1 + ball2

So for the 10th frame, I just sum all the balls in that frame. Let me verify:
- X 1 / → 10 + 1 + 5 = 16? Wait, the problem says "For a tenth frame of X1/ (strike and a spare), the total value is 20." So X, 1, / means 10, 1, 9. Total = 10 + 1 + 9 = 20. Yes, just sum all balls.
- X X X → 10 + 10 + 10 = 30. Yes.

So for the 10th frame, I can just sum all the pins. Let me simplify the scoring:

For frames 1-9:
- Strike: 10 + next 2 rolls
- Spare: 10 + next 1 roll
- Open: sum of 2 rolls

For frame 10:
- Just sum all rolls in that frame

Now let me also think about edge cases for the 10th frame validation:
- Ball 1: 0-10 (any)
- Ball 2 (after non-strike ball 1): 0 to (10 - ball1)
- Ball 2 (after strike ball 1): 0-10 (any)
- Ball 3 (after strike, non-strike): 0 to (10 - ball2)
- Ball 3 (after strike, strike): 0-10 (any)
- Ball 3 (after spare): 0-10 (any)

Let me verify my `_roll_tenth_frame` logic:
- balls_in_frame == 0: first ball, any 0-10. Set first_ball_pins.
- balls_in_frame == 1: second ball.
  - If first was strike: any 0-10 OK.
  - If first was not strike: first + second <= 10.
  - If first not strike and first + second < 10: game over (open frame).
  - Otherwise (strike or spare): need third ball.
- balls_in_frame == 2: third ball.
  - If first was strike and second was NOT strike: second + third <= 10.
  - Otherwise: any 0-10 OK.
  - Game over.

Wait, what about: first was NOT strike, second made it a spare? Then third ball can be 0-10. Let me check my code... In balls_in_frame == 2, I check `if self.rolls and self.rolls[-1] != 10 and self.first_ball_pins == 10`. This checks if the first ball was a strike AND the second ball (last in rolls) was NOT a strike. In that case, validate. Otherwise, no validation needed. This seems correct.

Actually wait, I need to be more careful. When balls_in_frame == 2 in the 10th frame, `self.rolls[-1]` is the second ball of the 10th frame (since we haven't appended the current pins yet). And `self.first_ball_pins` is the first ball. So:
- If first_ball_pins == 10 (strike) and rolls[-1] != 10 (second ball not strike): validate second + third <= 10.
- If first_ball_pins == 10 and rolls[-1] == 10 (two strikes): no validation (third can be 0-10).
- If first_ball_pins != 10 (spare situation): no validation (third can be 0-10).

This looks correct.

Now let me also handle the case where `score()` is called before the game is over. I should raise a ValueError.

Let me also think about whether I need to handle the case where someone tries to roll when the game is already over. Yes, I do.

Let me also reconsider: what if `pins` is negative or > 10? I should raise ValueError.

Let me also think about: what if someone rolls more than 10 pins in a single ball? That's invalid (max 10 pins).

Let me write the final solution:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.game_over = False
        self.frame = 0
        self.balls_in_frame = 0
        self.first_ball_pins = 0

    def roll(self, pins):
        if self.game_over:
            raise ValueError("Cannot roll after game is over")
        if pins < 0 or pins > 10:
            raise ValueError("Pins must be between 0 and 10")

        if self.frame < 9:
            self._roll_regular_frame(pins)
        else:
            self._roll_tenth_frame(pins)

        self.rolls.append(pins)

    def _roll_regular_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
            if pins == 10:
                self._advance_frame()
        else:
            if self.first_ball_pins + pins > 10:
                raise ValueError("Frame cannot have more than 10 pins")
            self._advance_frame()

    def _roll_tenth_frame(self, pins):
        if self.balls_in_frame == 0:
            self.balls_in_frame = 1
            self.first_ball_pins = pins
        elif self.balls_in_frame == 1:
            self.balls_in_frame = 2
            if self.first_ball_pins != 10:
                if self.first_ball_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            if self.first_ball_pins != 10 and self.first_ball_pins + pins < 10:
                self.game_over = True
        elif self.balls_in_frame == 2:
            self.balls_in_frame = 3
            if self.first_ball_pins == 10 and self.rolls[-1] != 10:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
            self.game_over = True

    def _advance_frame(self):
        self.frame += 1
        self.balls_in_frame = 0
        self.first_ball_pins = 0

    def score(self):
        if not self.game_over:
            raise ValueError("Cannot score before game is over")
        total = 0
        roll_index = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[roll_index] == 10:
                    total += 10 + self.rolls[roll_index + 1] + self.rolls[roll_index + 2]
                    roll_index += 1
                elif self.rolls[roll_index] + self.rolls[roll_index + 1] == 10:
                    total += 10 + self.rolls[roll_index + 2]
                    roll_index += 2
                else:
                    total += self.rolls[roll_index] + self.rolls[roll_index + 1]
                    roll_index += 2
            else:
                # 10th frame: sum all remaining rolls
                total += sum(self.rolls[roll_index:])
        return total
```

Wait, I think there might be an issue. Let me trace through the example:
- Frame 1: X (strike) → rolls[0] = 10
- Frame 2: 5/ (spare) → rolls[1] = 5, rolls[2] = 5
- Frame 3: 9 0 (open) → rolls[3] = 9, rolls[4] = 0

Scoring:
- Frame 0 (frame 1): rolls[0] == 10, strike. total += 10 + rolls[1] + rolls[2] = 10 + 5 + 5 = 20. roll_index = 1.
- Frame 1 (frame 2): rolls[1] + rolls[2] == 5 + 5 == 10, spare. total += 10 + rolls[3] = 10 + 9 = 19. roll_index = 3.
- Frame 2 (frame 3): rolls[3] + rolls[4] == 9 + 0 == 9, open. total += 9. roll_index = 5.
- ...

Total = 20 + 19 + 9 = 48. ✓

Let me trace through a full game of all strikes:
- rolls = [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10] (15 rolls)

Scoring:
- Frame 0: strike. total += 10 + 10 + 10 = 30. roll_index = 1.
- Frame 1: strike. total += 10 + 10 + 10 = 30. roll_index = 2.
- ...
- Frame 8: strike. total += 10 + 10 + 10 = 30. roll_index = 9.
- Frame 9: sum(rolls[9:]) = 10 + 10 + 10 = 30.

Total = 9*30 + 30 = 300. ✓

Let me trace through the 10th frame X1/ case:
- Suppose frames 1-9 are all open (0,0): rolls = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]
  Wait, that's 20 rolls for 10 open frames. But we only have 9 frames before the 10th.
  
Let me redo: frames 1-9 all open (0,0) = 18 rolls. Then 10th frame: X, 1, 9.
rolls = [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0, 10, 1, 9]

Scoring:
- Frames 0-8: all open, each adds 0. roll_index = 18.
- Frame 9: sum(rolls[18:]) = 10 + 1 + 9 = 20.

Total = 0 + 20 = 20. ✓

Now let me think about potential issues:

1. What if someone calls `score()` when the game isn't over? I raise ValueError. ✓
2. What if someone rolls after game over? I raise ValueError. ✓
3. What about negative pins or pins > 10? I raise ValueError. ✓
4. What about exceeding 10 pins in a frame? I raise ValueError. ✓

I think this solution is correct. Let me also consider: do I need to handle the case where the 10th frame has only 2 balls (open frame)? Yes, in `_roll_tenth_frame`, when `balls_in_frame == 1` and `first_ball_pins != 10` and `first_ball_pins + pins < 10`, I set `game_over = True`. ✓

One more thing: the problem says "score() is called only at the very end of the game." So I should raise an error if called before the game is complete. I handle this. ✓

Let me also double-check: in the 10th frame, after a strike, the player gets 2 more balls. After a spare, 1 more ball. My code handles this:
- After ball 1 (strike): balls_in_frame becomes 1, game not over.
- After ball 2: if first was strike, game not over (need ball 3). If first was not strike and sum < 10, game over. If first was not strike and sum == 10 (spare), game not over (need ball 3).
- After ball 3: game over.

This is correct.

Actually, wait. I want to double-check one more edge case. In the 10th frame:
- Ball 1: 10 (strike)
- Ball 2: 10 (strike)  
- Ball 3: should be 0-10

In my code, when balls_in_frame == 2:
- `self.first_ball_pins == 10` (True, first was strike)
- `self.rolls[-1] != 10` → rolls[-1] is ball 2 which is 10, so this is False
- So no validation, any 0-10 is fine. ✓

Another edge case:
- Ball 1: 10 (strike)
- Ball 2: 5
- Ball 3: should be 0-5

In my code, when balls_in_frame == 2:
- `self.first_ball_pins == 10` (True)
- `self.rolls[-1] != 10` → rolls[-1] is 5, so True
- Check: `self.rolls[-1] + pins > 10` → 5 + pins > 10 → pins > 5 → raise error. ✓

I'm satisfied this is correct. Let me write the final version.

Actually, one more thought: should I use a specific exception type? The problem says to use `ValueError` for most cases. Let me check the examples:
- `raise IndexError("cannot throw bonus with an open tenth frame")` - this seems like a specific case
- `raise ValueError("invalid fill balls")` - general invalid

I'll use `ValueError` for all cases since they're all about invalid input/state.

Let me finalize my solution.
