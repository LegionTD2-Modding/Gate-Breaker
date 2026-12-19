"""Server scope: the local server runs the mode. Each wave shuts the gates with more life than the
last; a cleared lane's fighters run to their gate, and on to their king once it breaks."""
from proleak import modes

from .rules import LANES, SIDES, defence_point, gate_life, gate_share, side_of

cleared = set()
# The units a held gate stopped, given back to the game as the next wave comes.
held = []
# Each gate's life as a share of its life this wave, as the player last heard it.
shares = {}


def tell_shares(game, changed):
    """The players hear the shares when one changed; the gold bars under the kings' life show them.
    A bot's lane hears nothing."""
    if any(shares.get(side) != share for side, share in changed.items()):
        shares.update(changed)
        for lane in LANES:
            game.tell(lane, "gates", dict(shares))


@modes.on("game.started")
def whole_gates(ev):
    shares.clear()
    tell_shares(ev.game, {side: 1.0 for side in SIDES})


@modes.on("gate.damaged")
def gate_hit(ev):
    tell_shares(ev.game, {ev.side: gate_share(ev.life, False, gate_life(ev.game.wave))})


@modes.on("wave.started")
def shut_gates(ev):
    cleared.clear()
    for unit in held:
        if unit.alive:
            unit.controlled = False
    held.clear()
    for side in SIDES:
        gate = ev.game.gate(side)
        if gate.is_open:
            gate.close()
        gate.life = gate_life(ev.wave)
    tell_shares(ev.game, {side: 1.0 for side in SIDES})


@modes.on("lane.cleared")
def defend(ev):
    cleared.add(ev.lane)
    run_to_defend(ev.game, ev.lane)


@modes.on("gate.opened")
def gate_broken(ev):
    """The gate gave way: the defenders of its side run on to their king."""
    tell_shares(ev.game, {ev.side: 0.0})
    for lane in sorted(cleared):
        if side_of(lane) == ev.side:
            run_to_defend(ev.game, lane)


@modes.on("wave.ended")
def gate_held(ev):
    """The gate held: the defenders and what they summoned stand where they are."""
    for lane in LANES:
        for unit in ev.game.units(owner=lane):
            unit.sprint(False)
            unit.controlled = True
            unit.order_move(unit.x, unit.z)
            held.append(unit)


def run_to_defend(game, lane):
    side = side_of(lane)
    gate, king = game.gate(side), game.king(side)
    x, z = defence_point(gate.is_open, (gate.x, gate.z), (king.x, king.z))
    for unit in game.units(owner=lane):
        if unit.is_fighter:
            unit.sprint()
            unit.order_route(x, z)
