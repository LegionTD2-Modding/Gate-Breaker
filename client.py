"""Client scope: the gold bars under the kings' life bars, on the player's screen."""
from proleak import game, modes, ui


@modes.told("gates")
def gates_told(ev):
    for side, (share, health) in ev.data.items():
        ui.king_bar(side, share, tooltip=health)


@game.on_end
def no_bars():
    for side in ("west", "east"):
        ui.king_bar(side, None)
