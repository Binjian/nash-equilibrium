"""Destination-specific tariffs and quotas in the four-firm goods market."""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from functools import cache, partial
from itertools import product
from math import inf, isclose, isfinite

from .dynamics import _reply
from .economy import Period
from .games import Payoff
from .trade import TOL, Gains, Profile, TradeGame, World


@dataclass(frozen=True)
class Policy:
    """Price multiplier for Chinese sellers, ad valorem duties and unit caps.

    Europe taxes only quotes below a fixed reference price. China applies
    its retaliatory duty to all European goods. Import quotas reset each round.
    """

    china_factor: float = 1.0
    eu_tariff: float = 0.0
    china_tariff: float = 0.0
    eu_quota: float = inf
    china_quota: float = inf
    reference: float = 1.25

    def __post_init__(self):
        if not all(isfinite(x) and x > 0 for x in (self.china_factor, self.reference)):
            raise ValueError("Price factor and reference must be finite and positive")
        if not all(isfinite(x) and x >= 0 for x in (self.eu_tariff, self.china_tariff)):
            raise ValueError("Tariffs must be finite and nonnegative")
        if not all(x >= 0 for x in (self.eu_quota, self.china_quota)):
            raise ValueError("Import caps must be nonnegative")


@dataclass(frozen=True)
class Market:
    """Quantities by destination and local accounts in European, Chinese order."""

    flows: tuple[Period, Period]
    imports: Payoff
    consumption: Payoff

    @property
    def profits(self) -> Gains:
        return self.flows[0].profits + self.flows[1].profits


@dataclass(frozen=True)
class PolicyRound:
    opening: World
    policy: Policy
    profile: Profile
    market: Market
    gains: Gains


def _clear(prices, output, budgets, quotas):
    """Route purchases to the cheapest accessible sellers in each destination.

    Rows are buyers, columns are firms. Buyers request a share of each tied
    seller's remaining stock. Sellers ration in proportion to requested units.
    Import quotas then cap actual allocations, releasing unused stock for resale.
    """
    stock, cash, room = list(output), list(budgets), list(quotas)
    bought = [[0.0] * 4 for _ in range(2)]
    # Each pass exhausts a seller, a budget, or a quota, or ends the market.
    for _ in range(4 + 2 + 2):
        requests = [[0.0] * 4 for _ in range(2)]
        for r, row in enumerate(prices):
            available = [
                i for i in range(4) if stock[i] > TOL and (i // 2 == r or room[r] > TOL)
            ]
            if cash[r] <= TOL or not available:
                continue
            lowest = min(row[i] for i in available)
            sellers = [i for i in available if isclose(row[i], lowest, rel_tol=1e-12)]
            fraction = cash[r] / sum(stock[i] * row[i] for i in sellers)
            for i in sellers:
                requests[r][i] = stock[i] * fraction
        if not any(map(any, requests)):
            break
        for i, (a, b) in enumerate(zip(*requests)):
            if a + b > 0 and a + b > stock[i]:
                fill = stock[i] / (a + b)
                requests[0][i], requests[1][i] = a * fill, b * fill
        for r, allocation in enumerate(requests):
            imports = sum(q for i, q in enumerate(allocation) if i // 2 != r)
            cap = min(1.0, room[r] / imports) if imports else 1.0
            for i, units in enumerate(allocation):
                if i // 2 != r:
                    units *= cap
                    room[r] -= units
                bought[r][i] += units
                stock[i] -= units
                cash[r] -= units * prices[r][i]
    return bought


def step(game: TradeGame, opening: World, profile: Profile, policy: Policy) -> Market:
    """Clear both destinations together and rebate each duty where collected."""
    if len(profile) != 4 or any(not 0 <= k < len(game.offers) for k in profile):
        raise ValueError("Provide four valid offer indices")
    economy = game.economy
    a, b, c, d = (game.offers[k] for k in profile)
    eu = economy.plan(a, b)
    cn = economy.plan(
        replace(c, price=c.price * policy.china_factor),
        replace(d, price=d.price * policy.china_factor),
    )
    quotes = eu.prices + cn.prices
    landed = (
        eu.prices
        + tuple(
            p * (1 + policy.eu_tariff) if p < policy.reference else p for p in cn.prices
        ),
        tuple(p * (1 + policy.china_tariff) for p in eu.prices) + cn.prices,
    )
    orders = [
        plan.orders(state, economy.spend)
        for plan, state in zip((eu, cn), opening, strict=True)
    ]
    budgets = [sum(pair) for pair in orders]
    bought = _clear(
        landed, eu.output + cn.output, budgets, (policy.eu_quota, policy.china_quota)
    )
    sales = [sum(pair) for pair in zip(*bought)]

    def settle(r, plan):
        gross = sum(q * p for q, p in zip(bought[r], landed[r]))
        duty = sum(q * (p - base) for q, p, base in zip(bought[r], landed[r], quotes))
        fill = min(1.0, gross / budgets[r]) if budgets[r] else 0.0
        spending = orders[r][0] * fill, orders[r][1] * fill
        return plan.settle(
            opening[r],
            (sales[2 * r], sales[2 * r + 1]),
            spending,
            economy.payout,
            tariff_revenue=duty,
        )

    return Market(
        (settle(0, eu), settle(1, cn)),
        (sum(bought[0][2:]), sum(bought[1][:2])),
        (sum(bought[0]), sum(bought[1])),
    )


def _responses(profile, market, size):
    """Each possible switch changes both payroll and the entire sales allocation."""
    replies, gains = [], []
    for i, current in enumerate(profile):
        profits = [
            market(profile[:i] + (k,) + profile[i + 1 :]).profits[i]
            for k in range(size)
        ]
        replies.append(_reply(profits, current, TOL))
        gains.append(max(profits) - profits[current])
    return tuple(replies), tuple(gains)


def equilibria(game: TradeGame, opening: World, policy: Policy) -> list[Profile]:
    """All pure firm equilibria at given balances and fixed government policies."""
    size = len(game.offers)
    markets = {
        p: step(game, opening, p, policy) for p in product(range(size), repeat=4)
    }
    return [
        p for p in markets if max(_responses(p, markets.__getitem__, size)[1]) <= TOL
    ]


def simulate(
    game: TradeGame, opening: World, *, initial: Profile, policies: Iterable[Policy]
) -> list[PolicyRound]:
    """Use the previous offers and the announced policy at each new opening."""
    profile = initial
    history = []
    for policy in policies:
        # Reuse deviations only within this policy and these opening balances.
        market = cache(partial(step, game, opening, policy=policy))
        if history:
            profile, _ = _responses(profile, market, len(game.offers))
        result = market(profile)
        _, gains = _responses(profile, market, len(game.offers))
        history.append(PolicyRound(opening, policy, profile, result, gains))
        opening = result.flows[0].closing, result.flows[1].closing
    return history
