"""The mode's numbers, apart so they can be tested without the game."""
import math

# The 2v2 map's lanes, the first player's first, and its two sides.
LANES = (1, 2, 5, 6)
SIDES = ("west", "east")

BASE_LIFE = 600
LIFE_PER_WAVE = 150


def seat_lanes(seated, solo, bot):
    """The lanes the mode plays from what the lobby asks for (lane to player or bot): None when a
    side holds more than its two lanes. A player alone gets bots on the other three."""
    if any(lane not in LANES for lane in seated):
        return None
    lanes = dict(seated)
    if solo:
        for lane in LANES:
            lanes.setdefault(lane, bot())
    return lanes


def gate_life(wave):
    """The life a gate starts each wave with."""
    return BASE_LIFE + LIFE_PER_WAVE * max(wave, 1)


def side_of(lane):
    """The gate a lane's fighters defend: the west one for lanes 1 to 4."""
    return "west" if lane <= 4 else "east"


def gate_share(life, is_open, whole):
    """What the gold bar shows of a gate: its life as a share of `whole`, 1 for a closed gate
    the wave has no life to break yet, 0 for an open one."""
    if is_open:
        return 0.0
    if life is None:
        return 1.0
    return round(max(0.0, min(1.0, life / whole)), 3)


def gate_health(life, is_open, whole):
    """The gold bar's tooltip: a gate's exact health out of its life this wave."""
    shown = 0 if is_open else whole if life is None else math.ceil(life)
    return f"{shown} / {whole}"


# The defenders stand this far above the gate (the waves' side, in the corridor top): a fighter
# that gets below a closed gate is warped down to the catch area, away from the fight.
ABOVE_GATE = 3.0


def defence_point(gate_open, gate_at, king_at):
    """Where a cleared lane's fighters run: just above their gate while it stands, their king once
    it is broken. `gate_at` and `king_at` are map points `(x, z)`."""
    return king_at if gate_open else (gate_at[0], gate_at[1] + ABOVE_GATE)
