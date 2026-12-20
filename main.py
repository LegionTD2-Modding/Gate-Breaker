"""Gate breaker: a 2v2 mode on ProLeak's local server. The corridor gates stay shut: each wave must
break its gate before it can reach the king, and the gate grows sturdier every wave. The fighters
of a lane that clears its wave stay on the map: they run down to their gate to stop the attackers
breaking it, or on to their king once it is broken.

The server scope (server.py) runs the gates and the defenders on the local server; the client
scope (client.py) draws each gate's life under the kings' health bars."""
from proleak import modes

# Importing the two scopes registers their handlers.
from . import client, server
from .rules import seat_lanes

__all__ = ["client", "server"]

TOOLTIP = ("The waves stop at the gate and must break it to reach the king. Clear your lane and your "
           "fighters run down to the gate to defend it.")


def seat(lobby):
    # Friends take the lanes of the slots they picked, and the bots the leader added play theirs. A
    # player alone gets bots on the other three lanes.
    seated = modes.seat_default(lobby)
    if isinstance(seated, modes.Refusal):
        return seated
    lanes = seat_lanes(seated, lobby.solo, modes.bots.basic)
    return lanes if lanes is not None else modes.refuse("Gate breaker is for up to 2 players and bots a team.")


@modes.mode("gate-breaker", title="Gate breaker", subtitle="Units break the gate to reach the King, no teleportation.",
            tooltip=TOOLTIP, map="legiontd2_2v2", hue=215, seat=seat)
def setup(game):
    # Cleared lanes keep their fighters, which head for the gate.
    game.movement.warps = lambda lane: False
