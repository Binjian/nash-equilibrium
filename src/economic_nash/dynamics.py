"""Simultaneous, myopic best responses in the worker-consumer economy."""

from dataclasses import dataclass
from math import isfinite

from .economy import Balances, Economy, Offer, Period
from .games import Payoff, deviation_gains


@dataclass(frozen=True)
class Round:
    """Offer indices and realized flows, with gains at this round's opening cash."""

    opening: Balances
    profile: tuple[int, int]
    flows: Period
    gains: Payoff


def _reply(profits: list[float], current: int, atol: float) -> int:
    """Keep a tied incumbent offer, otherwise take the first best offer."""
    best = max(profits)
    if best - profits[current] <= atol:
        return current
    return next(k for k, profit in enumerate(profits) if best - profit <= atol)


def simulate(
    economy: Economy,
    opening: Balances,
    offers: list[Offer],
    *,
    initial: tuple[int, int],
    periods: int,
    atol: float = 1e-9,
) -> list[Round]:
    """Trade on the initial offers once, then revise both offers before each trade.

    Each firm forecasts that its rival will repeat its previous offer. It evaluates
    current profit at today's balances. Gains use the offers actually played by
    both firms, so they can be positive even after simultaneous best responses.
    """
    if type(periods) is not int or periods < 1:
        raise ValueError("Periods must be a positive integer")
    if not isfinite(atol) or atol < 0:
        raise ValueError("Provide a finite nonnegative profit tolerance")
    if len(initial) != 2 or any(
        type(k) is not int or not 0 <= k < len(offers) for k in initial
    ):
        raise ValueError("Provide two valid initial offer indices")

    i, j = initial
    history = []
    for t in range(periods):
        game = economy.stage_game(opening, offers)
        if t > 0:
            # Both profit lists use the previous offers, before either firm moves.
            profits_a = [row[j][0] for row in game]
            profits_b = [cell[1] for cell in game[i]]
            i, j = _reply(profits_a, i, atol), _reply(profits_b, j, atol)
        flows = economy.step(opening, offers[i], offers[j])
        gains = deviation_gains(game, i, j)
        history.append(Round(opening, (i, j), flows, gains))
        opening = flows.closing
    return history
