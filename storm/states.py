"""Filter states of all assets for a stretch of time, given seasons learned earlier."""

from storm import *


def states(assets, seas, end, i_from):
    """filter states of all assets, seasons given, bars before `end` only"""
    S = {}
    P = {}
    for a in dict.fromkeys(["BTC", "ETH"] + list(assets)):
        px = Px(a, end=end)
        S[a] = State(px, seas(a), None, max(0, px.cols(i_from)))
        P[a] = px
    return P, S
