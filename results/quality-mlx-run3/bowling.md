# bowling (mlx-run3)

## Attempt 1: PASS 31/31 

### Answer



```python
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")

        if self._is_game_over():
            raise ValueError("cannot roll after game is over")

        self._validate_roll(pins)
        self.rolls.append(pins)

    def score(self):
        if not self._is_game_over():
            raise ValueError("cannot score before game is over")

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
                while i < len(self.rolls):
                    total += self.rolls[i]
                    i += 1
        return total

    def _is_game_over(self):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                return False
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        return False
                    i += 2
            else:
                if i >= len(rolls):
                    return False
                first = rolls[i]
                if first == 10:
                    if i + 2 >= len(rolls):
                        return False
                    i += 3
                else:
                    if i + 1 >= len(rolls):
                        return False
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            return False
                        i += 3
                    else:
                        i += 2
        return i == len(rolls)

    def _validate_roll(self, pins):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                return
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        if rolls[i] + pins > 10:
                            raise ValueError(
                                "frame cannot have more than 10 pins"
                            )
                        return
                    i += 2
            else:
                if i >= len(rolls):
                    return
                first = rolls[i]
                if first == 10:
                    if i + 1 >= len(rolls):
                        return
                    second = rolls[i + 1]
                    if i + 2 >= len(rolls):
                        if second < 10 and second + pins > 10:
                            raise ValueError(
                                "fill balls cannot exceed 10 pins"
                            )
                        return
                    return
                else:
                    if i + 1 >= len(rolls):
                        if first + pins > 10:
                            raise ValueError(
                                "frame cannot have more than 10 pins"
                            )
                        return
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            return
                        return
                    else:
                        return
```

### Test output

```
...............................
----------------------------------------------------------------------
Ran 31 tests in 0.001s

OK

```

### Reasoning

Let me think through the bowling scoring implementation carefully.

Key rules:
1. 10 frames
2. Each frame: 1 or 2 rolls (except 10th frame which can have 3)
3. Open frame: score < 10, just sum the pins
4. Spare: 10 pins with 2 rolls, bonus = next roll
5. Strike: 10 pins with 1 roll, bonus = next 2 rolls
6. 10th frame: if strike, 2 fill balls; if spare, 1 fill ball; total is just sum of all pins in that frame

Validation:
- pins must be 0-10
- In a frame (non-10th), the sum of two rolls can't exceed 10
- In the 10th frame, fill balls have constraints
- Can't roll more than allowed
- Can't call score() before game is complete
- Can't roll after game is complete

Let me think about the structure:

I'll track rolls in a list. I need to figure out:
- How many frames have been completed
- Whether we're in the 10th frame
- How many rolls are in the current frame

Let me think about validation:
- pins must be between 0 and 10
- In frames 1-9: if first roll is 10 (strike), frame is done. If first + second > 10, error.
- In frame 10: if first roll is 10, need 2 more rolls. If first + second = 10 (spare), need 1 more roll. The fill balls: if first was strike, second can be 0-10, and if second is also 10, third can be 0-10, if second < 10, third must make second+third <= 10.
- Can't roll after game complete (more than 10 frames worth of rolls)
- score() can only be called when game is complete (exactly 10 frames done)

Let me think about how to track state:
- `self.rolls`: list of all rolls
- I need to determine which frame we're in and how many rolls in current frame

Actually, let me think about this differently. I'll track rolls in a flat list and compute frames from it.

For validation during roll:
- Check pins is 0-10
- Check we haven't exceeded the maximum number of rolls (21 max for bowling)
- Check frame constraints

Let me think about the maximum rolls: 
- Minimum: 10 strikes = 10 rolls
- Maximum: 10 frames × 2 rolls + 1 fill = 21 rolls (all open frames + spare in 10th)
- Actually max is: 9 frames × 2 + 3 = 21 (9 open frames + spare in 10th with fill)
- Or: 9 frames × 2 + 2 = 20 (9 open frames + open 10th)

Wait, let me reconsider. The max number of rolls:
- If all 9 first frames are open (2 rolls each) = 18 rolls
- 10th frame: open = 2 rolls, spare = 3 rolls, strike = 3 rolls
- So max = 18 + 3 = 21

For score():
- Game must be complete (all 10 frames done)

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
    
    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        # Check if game is already over
        if self._is_game_over():
            raise ValueError("cannot roll after game is over")
        
        # Check frame constraints
        self._validate_roll(pins)
        
        self.rolls.append(pins)
    
    def _is_game_over(self):
        # Check if all 10 frames are complete
        rolls = self.rolls
        frame = 0
        i = 0
        while frame < 10 and i < len(rolls):
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    i += 2
            else:  # 10th frame
                i += 3  # if game is over, 10th frame should have 3 rolls if strike/spare
                # Actually this isn't right for open frames
            frame += 1
        
        return i >= len(rolls) and self._frames_complete()
    
    def _frames_complete(self):
        # Check if all 10 frames are properly complete
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if frame < 9:
                if i >= len(rolls):
                    return False
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        return False
                    i += 2
            else:
                # 10th frame
                if i >= len(rolls):
                    return False
                first = rolls[i]
                if first == 10:
                    # Need 2 more rolls
                    if i + 2 >= len(rolls):
                        return False
                    i += 3
                elif i + 1 >= len(rolls):
                    return False
                second = rolls[i + 1]
                if first + second == 10:
                    # Need 1 more roll
                    if i + 2 >= len(rolls):
                        return False
                    i += 3
                else:
                    i += 2
        
        return i == len(rolls)
```

Hmm, this is getting complex. Let me think of a cleaner approach.

I'll track:
- `self.rolls`: flat list of all pin counts
- Use helper methods to determine frame boundaries

For validation, I need to know:
1. What frame am I in?
2. How many rolls have I made in the current frame?

Let me use a different approach - track the current frame and rolls within it:

Actually, let me just use the flat list and compute everything from it.

For `_is_game_over()`: I need to check if we've completed all 10 frames.

For `_validate_roll()`: I need to check that the new roll doesn't violate rules.

Let me think about what "game over" means:
- We've completed exactly 10 frames (no more rolls possible)

For frames 1-9:
- Strike (10): 1 roll
- Otherwise: 2 rolls, and sum must be <= 10

For frame 10:
- Strike (10): 3 rolls (10, then 2 fill balls)
- Spare (sum = 10): 3 rolls (x, 10-x, 1 fill ball)
- Open (sum < 10): 2 rolls

Let me restructure:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
    
    def roll(self, pins):
        if not isinstance(pins, int) or pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        if self._is_game_over():
            raise ValueError("cannot roll after game is over")
        
        self._validate_roll(pins)
        self.rolls.append(pins)
    
    def _is_game_over(self):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                return False
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    i += 2
            else:
                # 10th frame
                if i >= len(rolls):
                    return False
                first = rolls[i]
                if first == 10:
                    if i + 1 >= len(rolls):
                        return False
                    second = rolls[i + 1]
                    if second == 10:
                        if i + 2 >= len(rolls):
                            return False
                    else:
                        if i + 2 >= len(rolls):
                            return False
                    i += 3
                else:
                    if i + 1 >= len(rolls):
                        return False
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            return False
                        i += 3
                    else:
                        i += 2
        
        return i == len(rolls)
```

Wait, I'm overcomplicating this. Let me think again.

After adding a roll, I need to check if the game is over. The game is over when all 10 frames are complete.

Let me write a helper that, given the rolls list, returns the number of complete frames and whether there are extra rolls.

Actually, let me simplify. I'll track things more explicitly:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
    
    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        if self._is_game_over():
            raise ValueError("cannot roll after game is over")
        
        self._validate_roll(pins)
        self.rolls.append(pins)
    
    def score(self):
        if not self._is_game_over():
            raise ValueError("cannot score before game is over")
        
        total = 0
        i = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[i] == 10:  # strike
                    total += 10 + self.rolls[i+1] + self.rolls[i+2]
                    i += 1
                elif self.rolls[i] + self.rolls[i+1] == 10:  # spare
                    total += 10 + self.rolls[i+2]
                    i += 2
                else:  # open
                    total += self.rolls[i] + self.rolls[i+1]
                    i += 2
            else:  # 10th frame
                # Just sum all rolls in the 10th frame
                while i < len(self.rolls):
                    total += self.rolls[i]
                    i += 1
        
        return total
```

Now for validation. Let me think about what can go wrong:
1. pins < 0 or pins > 10
2. Game already over
3. In frames 1-9: if we already rolled the first ball (not a strike), and first + new > 10
4. In frame 10: 
   - If first was strike and second < 10, then third must make second + third <= 10
   - If first was strike and second == 10, third can be 0-10
   - If first + second == 10 (spare), third can be 0-10
   - If first + second < 10, no third roll allowed (but game isn't over yet, so this would be caught by frame count)

Wait, actually for the 10th frame, if first + second < 10, the frame is complete with 2 rolls. So a third roll shouldn't be possible. But how do I know we're trying to make a third roll in the 10th frame?

Let me think about this differently. I'll figure out what frame and what roll-in-frame we're at:

```python
def _current_frame_info(self):
    """Returns (frame_number, rolls_in_current_frame)"""
    rolls = self.rolls
    i = 0
    for frame in range(10):
        if i >= len(rolls):
            return (frame, 0)
        if frame < 9:
            if rolls[i] == 10:
                i += 1
            else:
                if i + 1 >= len(rolls):
                    return (frame, 1)  # in current frame, 1 roll done
                i += 2
        else:
            # 10th frame
            if i >= len(rolls):
                return (10, 0)
            first = rolls[i]
            if first == 10:
                if i + 1 >= len(rolls):
                    return (10, 1)
                second = rolls[i+1]
                if second == 10:
                    if i + 2 >= len(rolls):
                        return (10, 2)
                    # 3 rolls done, frame complete
                    return (10, 3)  # but this means game over
                else:
                    if i + 2 >= len(rolls):
                        return (10, 2)
                    return (10, 3)  # game over
            else:
                if i + 1 >= len(rolls):
                    return (10, 1)
                second = rolls[i+1]
                if first + second == 10:
                    if i + 2 >= len(rolls):
                        return (10, 2)
                    return (10, 3)  # game over
                else:
                    return (10, 2)  # game over (open frame)
    return (10, 3)  # game over
```

Hmm, this is getting complex. Let me try a cleaner approach.

I'll track the rolls and use a helper to determine the state.

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
    
    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")
        
        if self._is_game_over():
            raise ValueError("cannot roll after game is over")
        
        self._validate_roll(pins)
        self.rolls.append(pins)
    
    def _is_game_over(self):
        """Check if all 10 frames are complete."""
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                return False
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        return False
                    i += 2
            else:
                # 10th frame
                if i >= len(rolls):
                    return False
                first = rolls[i]
                if first == 10:
                    # need 2 more
                    if i + 2 >= len(rolls):
                        return False
                    i += 3
                else:
                    if i + 1 >= len(rolls):
                        return False
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            return False
                        i += 3
                    else:
                        i += 2
        
        return i == len(rolls)
    
    def _validate_roll(self, pins):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                # We're in this frame, about to make first roll
                if frame < 9:
                    # First roll of a non-10th frame: just check 0-10 (already done)
                    return
                else:
                    # First roll of 10th frame: just check 0-10 (already done)
                    return
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        # About to make second roll of this frame
                        if rolls[i] + pins > 10:
                            raise ValueError("frame cannot have more than 10 pins")
                        return
                    i += 2
            else:
                # 10th frame
                if i >= len(rolls):
                    return
                first = rolls[i]
                if first == 10:
                    if i + 1 >= len(rolls):
                        # About to make second roll (first fill ball)
                        return  # any 0-10 is valid
                    second = rolls[i + 1]
                    if i + 2 >= len(rolls):
                        # About to make third roll (second fill ball)
                        if second < 10 and second + pins > 10:
                            raise ValueError("fill balls cannot exceed 10 pins")
                        return
                    # Frame complete (shouldn't reach here if game not over)
                    return
                else:
                    if i + 1 >= len(rolls):
                        # About to make second roll
                        if first + pins > 10:
                            raise ValueError("frame cannot have more than 10 pins")
                        return
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            # About to make third roll (fill ball)
                            return  # any 0-10 is valid
                        return
                    else:
                        # Open frame, no more rolls
                        return
        # Should not reach here if game not over
        return
```

Wait, I think there's an issue. Let me reconsider.

When I'm in frame `f` (0-indexed) and I'm about to make a roll:
- For frames 0-8:
  - If it's the first roll: no constraint beyond 0-10
  - If it's the second roll: first + new <= 10
  - If it's a strike (first roll = 10): frame is done, move to next
- For frame 9 (10th):
  - If it's the first roll: no constraint beyond 0-10
  - If it's the second roll:
    - If first was 10: no constraint (can be 0-10)
    - If first < 10: first + new <= 10
  - If it's the third roll:
    - Only exists if first was 10 or first+second was 10
    - If first was 10 and second was 10: no constraint (0-10)
    - If first was 10 and second < 10: second + new <= 10
    - If first+second was 10 (spare): no constraint (0-10)

Let me also think about the "game over" check more carefully.

Actually, I realize I should also handle the case where `_is_game_over` returns False but we're trying to roll in a completed frame. For example, if we have 9 open frames (18 rolls) and the 10th frame is open (2 rolls, sum < 10), that's 20 rolls total and the game is over. If someone tries to roll again, `_is_game_over()` should return True.

Let me trace through:
- 9 open frames: rolls = [5,5, 5,5, 5,5, 5,5, 5,5, 5,5, 5,5, 5,5, 5,5] (18 rolls)
- 10th frame open: rolls = [..., 5, 5] (20 rolls)
- `_is_game_over()`: 
  - frames 0-8: each takes 2 rolls, so after 9 frames i = 18
  - frame 9: first = 5, second = 5, 5+5 = 10? No, it's 10. Wait, 5+5=10, that's a spare!
  
Let me redo: 10th frame open: rolls = [..., 3, 4] (sum = 7 < 10)
- `_is_game_over()`:
  - frames 0-8: i goes from 0 to 18
  - frame 9: first = 3, not 10. second = 4. 3+4 = 7 ≠ 10. i += 2 → i = 20
  - i == len(rolls) = 20. Return True. ✓

OK so my `_is_game_over` logic seems right. Let me also handle the edge case where we have exactly the right number of rolls.

Let me also think about what happens if someone tries to roll after the game is over. The `_is_game_over()` check at the top of `roll()` handles that.

Now let me also think about the score() validation. The problem says score() is called only at the very end. So I should raise an error if the game isn't complete.

Let me also double-check my scoring logic:

For the example:
- Frame 1: X (strike) → 10 + next two rolls
- Frame 2: 5/ (spare) → 10 + next roll  
- Frame 3: 9 0 (open) → 9

Rolls: [10, 5, 5, 9, 0]

Frame 1 (i=0): rolls[0]=10 (strike) → 10 + rolls[1] + rolls[2] = 10 + 5 + 5 = 20. i becomes 1.
Frame 2 (i=1): rolls[1]=5, rolls[2]=5, sum=10 (spare) → 10 + rolls[3] = 10 + 9 = 19. i becomes 3.
Frame 3 (i=3): rolls[3]=9, rolls[4]=0, sum=9 (open) → 9. i becomes 5.

Total = 20 + 19 + 9 = 48. ✓

For the 10th frame scoring:
- X1/: 10 + 1 + 9 = 20. Just sum all rolls in 10th frame.
- XXX: 10 + 10 + 10 = 30. Just sum all rolls in 10th frame.

So for the 10th frame, I just sum all the rolls that belong to it. That's simpler.

Let me now write the final clean version:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []

    def roll(self, pins):
        if pins < 0 or pins > 10:
            raise ValueError("pin count must be between 0 and 10")

        if self._is_game_over():
            raise ValueError("cannot roll after game is over")

        self._validate_roll(pins)
        self.rolls.append(pins)

    def score(self):
        if not self._is_game_over():
            raise ValueError("cannot score before game is over")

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
                while i < len(self.rolls):
                    total += self.rolls[i]
                    i += 1
        return total

    def _is_game_over(self):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                return False
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        return False
                    i += 2
            else:
                if i >= len(rolls):
                    return False
                first = rolls[i]
                if first == 10:
                    if i + 2 >= len(rolls):
                        return False
                    i += 3
                else:
                    if i + 1 >= len(rolls):
                        return False
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            return False
                        i += 3
                    else:
                        i += 2
        return i == len(rolls)

    def _validate_roll(self, pins):
        rolls = self.rolls
        i = 0
        for frame in range(10):
            if i >= len(rolls):
                # First roll of this frame - no additional constraint
                return
            if frame < 9:
                if rolls[i] == 10:
                    i += 1
                else:
                    if i + 1 >= len(rolls):
                        # Second roll of this frame
                        if rolls[i] + pins > 10:
                            raise ValueError("frame cannot have more than 10 pins")
                        return
                    i += 2
            else:
                # 10th frame
                if i >= len(rolls):
                    return
                first = rolls[i]
                if first == 10:
                    if i + 1 >= len(rolls):
                        # Second roll (first fill) - any value 0-10
                        return
                    second = rolls[i + 1]
                    if i + 2 >= len(rolls):
                        # Third roll (second fill)
                        if second < 10 and second + pins > 10:
                            raise ValueError("fill balls cannot exceed 10 pins")
                        return
                    return
                else:
                    if i + 1 >= len(rolls):
                        # Second roll
                        if first + pins > 10:
                            raise ValueError("frame cannot have more than 10 pins")
                        return
                    second = rolls[i + 1]
                    if first + second == 10:
                        if i + 2 >= len(rolls):
                            # Third roll (fill) - any value 0-10
                            return
                        return
                    else:
                        # Open frame - no more rolls possible
                        return
```

Wait, I need to double-check the `_validate_roll` for the 10th frame. If first == 10 and second < 10, then third must satisfy second + third <= 10. If first == 10 and second == 10, third can be anything 0-10.

Let me trace through some examples:

Example: 10th frame, rolls so far: [10, 5]
- frame = 9, i points to first roll of 10th frame
- first = 10, i+1 < len(rolls) (second exists = 5)
- second = 5, i+2 >= len(rolls) (no third roll yet)
- second < 10, so check: 5 + pins > 10? If pins > 5, error.

Example: 10th frame, rolls so far: [10, 10]
- first = 10, second = 10
- i+2 >= len(rolls)
- second == 10, so no constraint on third. Return.

Example: 10th frame, rolls so far: [5, 5]
- first = 5, not 10
- i+1 < len(rolls), second = 5
- first + second = 10 (spare)
- i+2 >= len(rolls)
- Return (any value 0-10 for fill)

Example: 10th frame, rolls so far: [5, 3]
- first = 5, not 10
- i+1 < len(rolls), second = 3
- first + second = 8 ≠ 10
- Open frame, no more rolls. Return.

But wait - if the 10th frame is open (sum < 10), the game IS over. So `_is_game_over()` would return True, and we'd never get to `_validate_roll`. Let me verify:

If rolls = [..., 5, 3] (20 rolls total, 9 open frames + 10th open):
- `_is_game_over()`: frames 0-8 take 18 rolls, frame 9: first=5, second=3, 5+3=8≠10, i+=2 → i=20. i==len(rolls)=20. Return True.

So yes, if the 10th frame is open, the game is over and we can't roll again. Good.

What about 10th frame with [5, 5] (spare, no fill yet)? 20 rolls:
- `_is_game_over()`: frames 0-8 take 18 rolls, frame 9: first=5, second=5, 5+5=10, need i+2 < len(rolls) → i+2 = 20, len=20, so 20 >= 20 → return False.

Good, game not over yet, need one more roll.

What about 10th frame with [10, 5] (strike, first fill)? 20 rolls:
- `_is_game_over()`: frames 0-8 take 18 rolls, frame 9: first=10, need i+2 < len(rolls) → i+2 = 20, len=20, so 20 >= 20 → return False.

Good, need one more roll.

What about 10th frame with [10, 5, 5]? 21 rolls:
- `_is_game_over()`: frames 0-8 take 18 rolls, frame 9: first=10, i+2=20 < 21, i+=3 → i=21. i==len(rolls)=21. Return True.

Good.

Now let me think about edge cases for `_validate_roll`:

What if we're in frame 0 (first frame), no rolls yet, and we roll 10? 
- `_is_game_over()`: i=0, frame=0, i < len(rolls)=0? No, i=0 >= 0 is False... wait.

Hmm, `i >= len(rolls)` when rolls is empty: 0 >= 0 is True. So it returns False. Good, game not over.

Then `_validate_roll(10)`: i=0, frame=0, i >= len(rolls) → 0 >= 0 → True. Return. Good, no constraint.

What about frame 0, rolls = [3], rolling 8?
- `_is_game_over()`: i=0, frame=0, i < len(rolls)=1. rolls[0]=3≠10. i+1=1 >= len(rolls)=1 → return False.
- `_validate_roll(8)`: i=0, frame=0, rolls[0]=3≠10. i+1=1 >= len(rolls)=1. 3+8=11 > 10 → raise ValueError. ✓

What about frame 0, rolls = [3], rolling 7?
- `_validate_roll(7)`: 3+7=10, not > 10. Return. ✓

OK I think the logic is correct. Let me also make sure the error messages are reasonable. The problem says to include meaningful messages.

Let me also consider: what if pins is not an integer? The problem says `pins : int`, so I'll assume it's always an int. But I should handle negative values and values > 10.

Actually, re-reading the requirements: "raise a ValueError with a message". Let me make sure I'm using ValueError for all cases.

Let me also think about whether I need to handle the case where `score()` is called with an incomplete game. The problem says "score() is called only at the very end of the game", but I should still validate and raise an error.

I think my solution is solid. Let me clean it up and write the final version.

One more thought: the problem mentions `IndexError` in one example and `ValueError` in another. Let me re-read...

"To raise a ValueError with a message..." - it seems like they want ValueError for most cases. The IndexError example is just showing syntax. I'll use ValueError for all validation errors.

Actually wait, looking more carefully at the examples:
```python
raise IndexError("cannot throw bonus with an open tenth frame")
raise ValueError("invalid fill balls")
```

These are just examples of syntax. I think for this problem, ValueError is the appropriate exception for all rule violations. Let me use ValueError consistently.

Let me finalize my solution.

