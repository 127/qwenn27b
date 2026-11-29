# bowling (mlx)

## Answer



```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.rolls_in_frame = 0
        self.game_complete = False
        self._tenth_state = None

    def roll(self, pins):
        if self.game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0 or pins > 10:
            raise ValueError("Cannot knock down a negative number of pins or more than 10")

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
                    raise ValueError("Frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first == 10:
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
                    self._tenth_state = 'strike'
                else:
                    if first + pins > 10:
                        raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    if first + pins == 10:
                        self.rolls_in_frame = 2
                        self._tenth_state = 'spare'
                    else:
                        self.game_complete = True
                        self.rolls_in_frame = 0
            else:
                if self._tenth_state == 'strike':
                    if self.rolls[-1] != 10:
                        if self.rolls[-1] + pins > 10:
                            raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                else:
                    self.rolls.append(pins)
                self.game_complete = True
                self.rolls_in_frame = 0

    def score(self):
        if not self.game_complete:
            raise ValueError("Cannot score before game is complete")

        total = 0
        idx = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[idx] == 10:
                    total += 10 + self.rolls[idx + 1] + self.rolls[idx + 2]
                    idx += 1
                elif self.rolls[idx] + self.rolls[idx + 1] == 10:
                    total += 10 + self.rolls[idx + 2]
                    idx += 2
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1]
                    idx += 2
            else:
                total += sum(self.rolls[idx:])

        return total
```

## Reasoning

Let me think through the bowling scoring implementation.

I need to track:
1. The rolls made so far
2. The current frame
3. The current frame's first roll (to know if we're on the first or second throw of a frame)

Key rules:
- 10 frames
- Each frame: 1 or 2 throws (max 10 pins total per frame, except 10th frame)
- Strike: first throw knocks down all 10 pins (only 1 throw for that frame)
- Spare: two throws totaling 10 pins
- Open frame: two throws totaling less than 10
- 10th frame: if strike, get 2 fill balls; if spare, get 1 fill ball

Errors to handle:
- Negative pins: ValueError
- More than 10 pins in a single roll: ValueError
- More than 10 pins in a frame (two rolls): ValueError
- More than 20 rolls (max possible): ValueError
- Scoring before game is complete: ValueError
- Scoring after game is complete: ValueError
- Rolling after game is complete: ValueError

Let me think about the scoring algorithm:

I'll keep a list of all rolls. Then for scoring:
- For each frame, I need to determine the pins knocked down in that frame
- For frames 1-9:
  - If strike (first roll is 10): score = 10 + next two rolls
  - If spare (first + second = 10): score = 10 + next roll
  - If open: score = first + second
- For frame 10:
  - Just sum all rolls in that frame (which includes fill balls)

Actually, let me think about this more carefully. I'll track rolls in a flat list and use an index to iterate through frames.

Let me think about validation:
- `pins` must be 0-10
- In a frame (first 9 frames): first roll + second roll cannot exceed 10
- In the 10th frame: first + second cannot exceed 10 (unless first is 10, in which case second + third cannot exceed 10)
- Total rolls cannot exceed 21 (10 strikes = 12 rolls, but max is 12 for all strikes... wait no)

Actually max rolls: 10 frames. Each non-strike frame uses 2 rolls. Each strike uses 1 roll. 10th frame can use up to 3 rolls. So max is 10*2 = 20 if no strikes, or 12 if all strikes (10 + 2 fill). Wait, 10 strikes = 10 rolls + 2 fill = 12 rolls. If 9 strikes and a spare in 10th = 9 + 2 + 1 = 12. If 9 strikes and open in 10th = 9 + 2 = 11. Max is 12 rolls.

Wait, let me reconsider. The maximum number of rolls:
- 10 strikes: 10 + 2 = 12 rolls
- 9 strikes + spare in 10th: 9 + 2 + 1 = 12 rolls
- 9 strikes + open in 10th: 9 + 2 = 11 rolls

So max is 12 rolls.

Let me think about when to raise errors:
- If pins < 0 or pins > 10: ValueError
- If in a frame, the two rolls sum to more than 10: ValueError
- If in the 10th frame, the fill balls are invalid: ValueError
- If trying to roll after the game is complete: ValueError
- If trying to score before the game is complete: ValueError

Let me code this up:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.current_frame_pins = 0  # pins knocked in current frame (for non-strike)
        self.frame = 0  # current frame number (0-9)
        self.rolls_in_frame = 0  # number of rolls in current frame
        self.game_complete = False

    def roll(self, pins):
        if self.game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0 or pins > 10:
            raise ValueError("Cannot knock down more than 10 pins")
        
        # Check frame constraints
        if self.frame < 9:
            # Frames 1-9
            if self.rolls_in_frame == 0:
                # First roll of frame
                self.rolls.append(pins)
                self.current_frame_pins = pins
                if pins == 10:
                    # Strike - frame complete
                    self.frame += 1
                    self.rolls_in_frame = 0
                    self.current_frame_pins = 0
                else:
                    self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                # Second roll of frame
                if self.current_frame_pins + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
                self.current_frame_pins = 0
        else:
            # Frame 10 (index 9)
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.current_frame_pins = pins
                if pins == 10:
                    self.rolls_in_frame = 1
                    # Need 2 more rolls
                else:
                    self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                if self.current_frame_pins == 10:
                    # First was strike, second is fill ball
                    self.rolls.append(pins)
                    self.current_frame_pins = pins  # reset for third ball
                    if pins == 10:
                        self.rolls_in_frame = 2
                        # Need one more
                    else:
                        self.rolls_in_frame = 2
                        # Need one more (even if not strike)
                else:
                    # First was not strike
                    if self.current_frame_pins + pins > 10:
                        raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    if self.current_frame_pins + pins == 10:
                        # Spare - need one more
                        self.rolls_in_frame = 2
                        self.current_frame_pins = 0
                    else:
                        # Open - game complete
                        self.rolls_in_frame = 2
                        self.game_complete = True
                        self.current_frame_pins = 0
            elif self.rolls_in_frame == 2:
                # Third roll (only possible after strike or spare)
                # Check validity
                if self.rolls[-1] + self.rolls[-2] > 10 and self.rolls[-2] != 10:
                    # Hmm, need to be more careful
                    pass
                self.rolls.append(pins)
                self.game_complete = True
                self.current_frame_pins = 0
                self.rolls_in_frame = 0
```

Hmm, this is getting complicated. Let me think of a cleaner approach.

Actually, let me track it differently. I'll track:
- `rolls`: list of all pins rolled
- `frame`: current frame (0-9)
- `rolls_in_frame`: how many rolls in current frame
- `first_roll`: pins of first roll in current frame (for validation)

Wait, let me think about the 10th frame more carefully:
- If first roll is strike (10): you get 2 more rolls. The second and third rolls together can be at most 10, OR the second can be 10 (strike) and the third can be 0-10.
- If first roll is not strike: you get one more roll. First + second <= 10. If first + second == 10 (spare), you get one more roll (0-10).

So for the 10th frame:
- Roll 1: 0-10
- Roll 2: if roll 1 == 10, then 0-10; otherwise 0-(10-roll1)
- Roll 3 (only if roll 1 == 10 or roll 1 + roll 2 == 10): if roll 2 == 10 (and roll 1 == 10), then 0-10; otherwise 0-(10-roll2) if roll 1 != 10; if roll 1 == 10 and roll 2 != 10, then 0-(10-roll2)

Let me simplify. I'll track the current frame's rolls and validate:

For frames 0-8:
- After 1st roll: if 10, frame done. Otherwise need 2nd roll.
- After 2nd roll: 1st + 2nd <= 10. Frame done.

For frame 9:
- After 1st roll: if 10, need 2 more. Otherwise need 1 more.
- After 2nd roll: if 1st was 10, 2nd can be 0-10. If 1st was not 10, 1st+2nd <= 10. If 1st+2nd == 10 (spare) or 1st == 10, need 1 more. Otherwise done.
- After 3rd roll: if 2nd was 10 (and 1st was 10), 3rd can be 0-10. If 2nd was not 10, 2nd+3rd <= 10. Done.

Let me restructure:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.rolls_in_frame = 0
        self.game_complete = False

    def roll(self, pins):
        if self.game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0 or pins > 10:
            raise ValueError("Cannot knock down more than 10 pins")
        
        if self.frame < 9:
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                if pins == 10:
                    self.frame += 1
                    self.rolls_in_frame = 0
                else:
                    self.rolls_in_frame = 1
            else:  # rolls_in_frame == 1
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:  # frame 10
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                if self.rolls[-1] == 10:
                    # First was strike, second can be anything
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
                else:
                    if self.rolls[-1] + pins > 10:
                        raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    if self.rolls[-1] + pins == 10:
                        # Spare, need one more
                        self.rolls_in_frame = 2
                    else:
                        self.game_complete = True
                        self.rolls_in_frame = 0
            else:  # rolls_in_frame == 2
                # Third roll
                if self.rolls[-1] == 10:
                    # Second was strike (first must have been strike too)
                    self.rolls.append(pins)
                else:
                    if self.rolls[-1] + pins > 10:
                        raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                self.game_complete = True
                self.rolls_in_frame = 0

    def score(self):
        if not self.game_complete:
            raise ValueError("Cannot score before game is complete")
        
        total = 0
        idx = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[idx] == 10:
                    # Strike
                    total += 10 + self.rolls[idx + 1] + self.rolls[idx + 2]
                    idx += 1
                elif self.rolls[idx] + self.rolls[idx + 1] == 10:
                    # Spare
                    total += 10 + self.rolls[idx + 2]
                    idx += 2
                else:
                    # Open
                    total += self.rolls[idx] + self.rolls[idx + 1]
                    idx += 2
            else:
                # 10th frame: just sum remaining rolls
                total += sum(self.rolls[idx:])
        
        return total
```

Wait, I need to check: can the game be "complete" without all 10 frames being done? No, the game is only complete when frame 10 is done. But can `score()` be called before the game is complete? Yes, and it should raise an error.

But what about the case where the game IS complete? The game is complete when we've finished frame 10. Let me verify my logic handles all cases.

Actually wait - there's an issue. What if someone tries to roll negative pins? Let me add that check.

Also, what about the case where pins > 10? That should be an error.

Let me also think about edge cases:
- What if the game isn't complete and someone calls score()? Should raise ValueError.
- What if the game is complete and someone calls roll()? Should raise ValueError.

Let me also consider: what if `pins` is not an integer? The problem says `pins : int`, so I'll assume it's always an int.

Let me also double-check the 10th frame logic:
- X X X: rolls_in_frame goes 0→1→2→complete. Valid.
- X X 5: rolls_in_frame goes 0→1→2→complete. Valid (second is strike, third is 5).
- X 5 /: rolls_in_frame goes 0→1→2→complete. Valid (first is strike, second is 5, third is 5, 5+5=10).
- X 5 4: rolls_in_frame goes 0→1→2→complete. Valid (first is strike, second is 5, third is 4, 5+4=9 ≤ 10).
- X 10 0: rolls_in_frame goes 0→1→2→complete. Valid (first is strike, second is 10, third is 0).
- 5 / X: rolls_in_frame goes 0→1→2→complete. Valid (first is 5, second is 5 making spare, third is 10).
- 5 / 5: rolls_in_frame goes 0→1→2→complete. Valid.
- 9 0: rolls_in_frame goes 0→1→complete (open). Valid.

Wait, in the 10th frame, if rolls_in_frame == 1 and the first roll was NOT a strike:
- If first + second == 10 (spare): rolls_in_frame = 2 (need one more)
- If first + second < 10 (open): game_complete = True

And if rolls_in_frame == 1 and the first roll WAS a strike:
- Second can be 0-10
- rolls_in_frame = 2 (need one more)

Then rolls_in_frame == 2:
- If the previous roll (second) was 10: third can be 0-10
- Otherwise: second + third <= 10
- game_complete = True

This looks correct.

Now let me also think about whether I need to handle the case where someone tries to roll more than allowed. In my implementation, once game_complete is True, any further roll raises an error. And within the 10th frame, the logic handles the maximum of 3 rolls.

Let me also think about whether the error messages need to be specific. The instructions say:
- `raise IndexError("cannot throw bonus with an open tenth frame")` - this seems like an example, not a required message
- `raise ValueError("invalid fill balls")` - also an example

The instructions say "The tests will only pass if you both raise the exception and include a message with it." So I just need to raise with some message. Let me use descriptive messages.

Actually, looking more carefully at the instructions, it says to use `ValueError` for most cases. Let me use `ValueError` consistently.

Let me also handle the edge case where `pins` could be negative.

One more thing: I should make sure that in frames 1-9, if the first roll is not a strike, the second roll can't make the total exceed 10.

I think my implementation is correct. Let me clean it up.

Actually, I realize there might be an issue with my 10th frame logic. When `rolls_in_frame == 1` and the first roll was a strike (10), I set `rolls_in_frame = 2`. But then when `rolls_in_frame == 2`, I check `self.rolls[-1]`. At that point, `self.rolls[-1]` is the second roll. If the second roll is 10, the third can be 0-10. If the second roll is not 10, then second + third <= 10.

But wait, what if the first roll was NOT a strike? Then rolls_in_frame can only become 2 if it's a spare. In that case, the third roll can be 0-10 (it's a fill ball after a spare, no constraint other than 0-10).

Hmm, actually let me reconsider. After a spare in the 10th frame, the fill ball can be anything 0-10. After a strike in the 10th frame, the second fill ball: if the first fill ball was a strike, the second fill can be 0-10. If the first fill ball was not a strike, the second fill must make first_fill + second_fill <= 10.

So in my code, when rolls_in_frame == 2:
- I check `self.rolls[-1]` which is the most recent roll (the second roll of the 10th frame)
- If it's 10: third can be 0-10 (no additional constraint)
- If it's not 10: I need to check if the constraint applies

But wait, if the first roll was a strike and the second was, say, 5, then the third must be 0-5 (5+3rd <= 10). If the first was a strike and second was 10, third can be 0-10. If the first was NOT a strike (so it was a spare situation), the second made it a spare, and the third can be 0-10.

So the constraint for the third roll depends on the context:
- If first was strike AND second was not strike: second + third <= 10
- If first was strike AND second was strike: third can be 0-10
- If first was not strike (spare): third can be 0-10

In my code, I check `self.rolls[-1]` (the second roll). If it's 10, no constraint. If it's not 10, I check `self.rolls[-1] + pins > 10`.

But this is wrong! If the first was a strike and second was 5, I should check 5 + third <= 10. My code does check `self.rolls[-1] + pins > 10` which is `5 + pins > 10`. That's correct!

If the first was NOT a strike (spare), second made it 10 total. So second = 10 - first. The third can be 0-10. But my code would check `self.rolls[-1] + pins > 10`. Since `self.rolls[-1]` is the second roll (which is 10 - first), this would be `(10 - first) + pins > 10`, i.e., `pins > first`. That's WRONG! After a spare, the fill ball can be anything 0-10.

So I need to distinguish between the two cases. Let me track whether we're in a "strike-then-non-strike" situation or a "spare" situation.

Let me restructure the 10th frame logic:

```python
else:  # frame 10
    if self.rolls_in_frame == 0:
        self.rolls.append(pins)
        self.rolls_in_frame = 1
    elif self.rolls_in_frame == 1:
        first_of_frame = self.rolls[-1]  # the first roll of 10th frame
        if first_of_frame == 10:
            # Strike, second fill can be 0-10
            self.rolls.append(pins)
            self.rolls_in_frame = 2
            self._tenth_frame_state = 'strike'  # need to track this
        else:
            if first_of_frame + pins > 10:
                raise ValueError("Frame cannot have more than 10 pins")
            self.rolls.append(pins)
            if first_of_frame + pins == 10:
                self.rolls_in_frame = 2
                self._tenth_frame_state = 'spare'
            else:
                self.game_complete = True
                self.rolls_in_frame = 0
    else:  # rolls_in_frame == 2
        if self._tenth_frame_state == 'strike':
            # After strike: if second was strike, third is free; if not, second+third <= 10
            if self.rolls[-1] == 10:
                self.rolls.append(pins)
            else:
                if self.rolls[-1] + pins > 10:
                    raise ValueError("Frame cannot have more than 10 pins")
                self.rolls.append(pins)
        else:  # spare
            # Third can be 0-10
            self.rolls.append(pins)
        self.game_complete = True
        self.rolls_in_frame = 0
```

Hmm, but I need to initialize `_tenth_frame_state`. Let me add that to `__init__`.

Actually, let me think about this differently. I can determine the state from the rolls themselves. When I'm at rolls_in_frame == 2 in the 10th frame:
- The first roll of the 10th frame is at some index. Let me figure out where the 10th frame starts.

Actually, it's easier to just track it explicitly. Let me add a variable.

Let me rewrite more carefully:

```python
class BowlingGame:
    def __init__(self):
        self.rolls = []
        self.frame = 0
        self.rolls_in_frame = 0
        self.game_complete = False
        self._tenth_state = None  # 'strike' or 'spare' for 10th frame

    def roll(self, pins):
        if self.game_complete:
            raise ValueError("Cannot roll after game is complete")
        if pins < 0 or pins > 10:
            raise ValueError("Cannot knock down more than 10 pins or negative pins")
        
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
                    raise ValueError("Frame cannot have more than 10 pins")
                self.rolls.append(pins)
                self.frame += 1
                self.rolls_in_frame = 0
        else:
            if self.rolls_in_frame == 0:
                self.rolls.append(pins)
                self.rolls_in_frame = 1
            elif self.rolls_in_frame == 1:
                first = self.rolls[-1]
                if first == 10:
                    self.rolls.append(pins)
                    self.rolls_in_frame = 2
                    self._tenth_state = 'strike'
                else:
                    if first + pins > 10:
                        raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                    if first + pins == 10:
                        self.rolls_in_frame = 2
                        self._tenth_state = 'spare'
                    else:
                        self.game_complete = True
                        self.rolls_in_frame = 0
            else:
                if self._tenth_state == 'strike':
                    if self.rolls[-1] != 10:
                        if self.rolls[-1] + pins > 10:
                            raise ValueError("Frame cannot have more than 10 pins")
                    self.rolls.append(pins)
                else:  # spare
                    self.rolls.append(pins)
                self.game_complete = True
                self.rolls_in_frame = 0

    def score(self):
        if not self.game_complete:
            raise ValueError("Cannot score before game is complete")
        
        total = 0
        idx = 0
        for frame in range(10):
            if frame < 9:
                if self.rolls[idx] == 10:
                    total += 10 + self.rolls[idx + 1] + self.rolls[idx + 2]
                    idx += 1
                elif self.rolls[idx] + self.rolls[idx + 1] == 10:
                    total += 10 + self.rolls[idx + 2]
                    idx += 2
                else:
                    total += self.rolls[idx] + self.rolls[idx + 1]
                    idx += 2
            else:
                total += sum(self.rolls[idx:])
        
        return total
```

Wait, I need to double check: in the 10th frame, after a strike, if the second roll is NOT 10, I check `self.rolls[-1] + pins > 10`. At that point, `self.rolls[-1]` is the second roll of the 10th frame. So I'm checking if second + third > 10. That's correct.

After a spare in the 10th frame, the third roll can be 0-10, no additional constraint. My code just appends it. Correct.

Let me trace through the example:
- Frame 1: X (strike) → rolls = [10], frame becomes 1
- Frame 2: 5, / (spare) → rolls = [10, 5, 5], frame becomes 3
- Frame 3: 9, 0 (open) → rolls = [10, 5, 5, 9, 0], frame becomes 4

Score:
- Frame 0 (idx=0): rolls[0]=10 (strike) → 10 + rolls[1] + rolls[2] = 10 + 5 + 5 = 20, idx=1
- Frame 1 (idx=1): rolls[1]=5, rolls[2]=5, 5+5=10 (spare) → 10 + rolls[3] = 10 + 9 = 19, idx=3
- Frame 2 (idx=3): rolls[3]=9, rolls[4]=0, 9+0=9 (open) → 9, idx=5

Total = 20 + 19 + 9 = 48. ✓

Now let me think about potential issues:
1. What if someone calls score() when the game is not complete? → ValueError ✓
2. What if someone rolls after game complete? → ValueError ✓
3. What if pins < 0? → ValueError ✓
4. What if pins > 10? → ValueError ✓
5. What if frame exceeds 10 pins? → ValueError ✓

I think this is solid. Let me also consider: what if the game has fewer than 10 frames completed? The `game_complete` flag would be False, so score() would raise an error. Good.

One more edge case: what about a game with all zeros? 20 rolls of 0. Score should be 0.
- rolls = [0]*20
- Each frame: open (0+0=0), total += 0
- Total = 0 ✓

All strikes: 12 rolls of 10.
- rolls = [10]*12
- Frame 0: 10 + 10 + 10 = 30, idx=1
- Frame 1: 10 + 10 + 10 = 30, idx=2
- ...
- Frame 8: 10 + 10 + 10 = 30, idx=9
- Frame 9: sum(rolls[9:]) = 10+10+10 = 30
- Total = 9*30 + 30 = 300 ✓

I'm satisfied this is correct. Let me write the final version.

