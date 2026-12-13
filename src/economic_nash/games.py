"""Two-firm games. Each cell holds (row firm's profit, column firm's profit)."""

from collections.abc import Sequence
from math import isfinite

Payoff = tuple[float, float]
Game = Sequence[Sequence[Payoff]]

# Hypothetical profits from the salary example, independent of the pricing model.
WAGE_ACTIONS = ("High", "Low")
WAGE_GAME = (
    ((8, 8), (3, 10)),
    ((10, 3), (5, 5)),
)


def _best_payoffs(game: Game) -> tuple[list[float], list[float]]:
    """Maximize each firm's profit while holding its rival's action fixed."""
    if len(game) == 0 or len(game[0]) == 0 or any(len(r) != len(game[0]) for r in game):
        raise ValueError("A game needs a nonempty rectangular payoff matrix")
    if any(
        len(pair) != 2 or not all(map(isfinite, pair)) for row in game for pair in row
    ):
        raise ValueError("Each cell must contain two finite payoffs")
    row_best = [max(pair[0] for pair in column) for column in zip(*game, strict=True)]
    col_best = [max(pair[1] for pair in row) for row in game]
    return row_best, col_best


def deviation_gains(game: Game, row: int, col: int) -> Payoff:
    """Maximum profit improvement for each firm from switching alone, including staying."""
    row_best, col_best = _best_payoffs(game)
    if not (0 <= row < len(game) and 0 <= col < len(game[0])):
        raise IndexError("Action index outside the game")
    a, b = game[row][col]
    return row_best[col] - a, col_best[row] - b


def pure_nash(game: Game, *, atol: float = 0.0) -> list[tuple[int, int]]:
    """Enumerate pure profiles with both gains at most atol, in payoff units."""
    if not isfinite(atol) or atol < 0:
        raise ValueError("atol must be finite and nonnegative")
    row_best, col_best = _best_payoffs(game)
    return [
        (i, j)
        for i, row in enumerate(game)
        for j, (a, b) in enumerate(row)
        if row_best[j] - a <= atol and col_best[i] - b <= atol
    ]


def grim_trigger_threshold(game: Game = WAGE_GAME) -> float:
    """Minimum discount factor sustaining High under infinite, observed repetition.

    Both firms play High until any Low, then play Low forever. For a symmetric
    prisoner's dilemma, R/(1-d) >= T + d*P/(1-d) iff d >= (T-R)/(T-P).
    """
    _best_payoffs(game)
    if len(game) != 2 or len(game[0]) != 2:
        raise ValueError("Expected two actions, High then Low")
    (reward, other_reward), (sucker, temptation) = game[0]
    (other_temptation, other_sucker), (punishment, other_punishment) = game[1]
    if (reward, sucker, temptation, punishment) != (
        other_reward,
        other_sucker,
        other_temptation,
        other_punishment,
    ) or not temptation > reward > punishment > sucker:
        raise ValueError("Expected a symmetric prisoner's dilemma")
    return (temptation - reward) / (temptation - punishment)


def bertrand_price(wage: float, productivity: float) -> float:
    """Continuous-price equilibrium with constant labor cost and identical firms."""
    if (
        not isfinite(wage)
        or wage < 0
        or not isfinite(productivity)
        or productivity <= 0
    ):
        raise ValueError(
            "Use a finite nonnegative wage and finite positive productivity"
        )
    return wage / productivity


def bertrand_game(
    prices: Sequence[float], *, wage: float, productivity: float, demand: float = 1.0
) -> tuple[tuple[Payoff, ...], ...]:
    """Profits on a shared price grid with fixed, positive market quantity.

    Either firm can supply all demand at constant marginal cost. Buyers choose
    the cheaper firm and split equally at a tie. Indices follow input order.
    """
    cost = bertrand_price(wage, productivity)
    if len(prices) == 0 or any(not isfinite(p) or p < 0 for p in prices):
        raise ValueError("Supply a nonempty grid of finite nonnegative prices")
    if not isfinite(demand) or demand <= 0:
        raise ValueError("Demand must be finite and positive")

    def profits(a: float, b: float) -> Payoff:
        total = (min(a, b) - cost) * demand
        if a < b:
            return total, 0.0
        if b < a:
            return 0.0, total
        return total / 2, total / 2

    return tuple(tuple(profits(a, b) for b in prices) for a in prices)
