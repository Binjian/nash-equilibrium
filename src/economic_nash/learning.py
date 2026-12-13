"""Independent Q-learning and best responses in the repeated salary game.

Policies prescribe High (0) or Low (1) after each public state, in the order
HH, HL, LH, LL. The first letter always denotes firm A. Initial state is HH.
"""

from dataclasses import dataclass
from itertools import product
from random import Random

from .games import WAGE_GAME, Payoff

Policy = tuple[int, ...]


@dataclass(frozen=True)
class Evaluation:
    """Discounted payoffs and best unilateral gains, normalized by 1 - discount."""

    payoffs: Payoff
    gains: Payoff


def _check_discount(discount: float) -> None:
    if not 0 <= discount < 1:
        raise ValueError("discount must be in [0, 1)")


def _payoffs(a: Policy, b: Policy, discount: float) -> Payoff:
    """Sum a deterministic path using its finite prefix and repeating cycle."""
    state = 0
    seen = {}
    path = []
    while state not in seen:
        seen[state] = len(path)
        i, j = a[state], b[state]
        path.append(WAGE_GAME[i][j])
        state = 2 * i + j

    start = seen[state]
    cycle = path[start:]
    weights = [discount**t for t in range(len(cycle))]

    def value(player: int) -> float:
        # The geometric series for the normalized cycle reduces to a weighted mean.
        total = sum(w * r[player] for w, r in zip(weights, cycle)) / sum(weights)
        for reward in reversed(path[:start]):
            total = (1 - discount) * reward[player] + discount * total
        return total

    return value(0), value(1)


def evaluate(a: Policy, b: Policy, *, discount: float = 0.9) -> Evaluation:
    """Evaluate two frozen policies and test deviations from the initial HH state.

    Against a fixed memory-one rival the decision problem is a finite discounted
    Markov decision process. A deterministic stationary best response exists,
    so the 16 possible policies suffice. This test concerns the initial state
    only. It does not establish optimality after every off-path history.
    """
    _check_discount(discount)
    for policy in (a, b):
        if len(policy) != 4 or any(
            type(i) is not int or i not in (0, 1) for i in policy
        ):
            raise ValueError("Each policy needs four integer actions from {0, 1}")
    payoffs = _payoffs(a, b, discount)
    responses = list(product((0, 1), repeat=4))
    best_a = max(_payoffs(p, b, discount)[0] for p in responses)
    best_b = max(_payoffs(a, p, discount)[1] for p in responses)
    return Evaluation(payoffs, (best_a - payoffs[0], best_b - payoffs[1]))


def train(
    *,
    seed: int = 0,
    steps: int = 20_000,
    discount: float = 0.9,
    alpha: float = 0.1,
    epsilon: float = 0.1,
) -> tuple[Policy, Policy]:
    """Learn simultaneously on one continuing trajectory, then freeze greedy play.

    Each firm explores uniformly with probability epsilon and otherwise chooses
    its highest Q action (High on ties). Each learns from its own stage profits.
    The rival changes during training, so convergence to Nash is not guaranteed.
    """
    _check_discount(discount)
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    if not 0 < alpha <= 1 or not 0 <= epsilon <= 1:
        raise ValueError("alpha must be in (0, 1] and epsilon in [0, 1]")

    rng = Random(seed)
    tables = [[[0.0, 0.0] for _ in range(4)] for _ in range(2)]

    def greedy(row: list[float]) -> int:
        return int(row[1] > row[0])

    state = 0
    for _ in range(steps):
        actions = [
            rng.randrange(2) if rng.random() < epsilon else greedy(q[state])
            for q in tables
        ]
        i, j = actions
        next_state = 2 * i + j
        for q, action, reward in zip(tables, actions, WAGE_GAME[i][j]):
            target = reward + discount * max(q[next_state])
            q[state][action] += alpha * (target - q[state][action])
        state = next_state

    return tuple(map(greedy, tables[0])), tuple(map(greedy, tables[1]))
