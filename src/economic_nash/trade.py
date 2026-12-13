"""Four firms compete for a shared goods market. Labor and ownership stay local."""

from dataclasses import dataclass, field
from functools import cached_property
from itertools import product

from .dynamics import _reply
from .economy import Balances, Economy, Offer, Period

Profile = tuple[int, int, int, int]  # European A, European B, Chinese A, Chinese B
World = tuple[Balances, Balances]
Gains = tuple[float, float, float, float]
TOL = 1e-9


@dataclass(frozen=True)
class TradeRound:
    opening: World
    profile: Profile
    flows: tuple[Period, Period]
    gains: Gains


@dataclass(frozen=True)
class _Seller:
    """For a fixed profile only the budget from opening cash varies over time."""

    payroll: float
    output: float
    price: float
    wage_demand: float
    cheaper_value: float
    tier_value: float

    def sold(self, cash_demand: float) -> float:
        remaining = cash_demand + self.wage_demand - self.cheaper_value
        if remaining <= 0 or not self.tier_value:
            return 0.0
        return self.output * min(1.0, remaining / self.tier_value)

    def profit(self, cash_demand: float) -> float:
        return self.price * self.sold(cash_demand) - self.payroll


@dataclass(frozen=True)
class TradeGame:
    """Two regions with the same technology, spending rules and offer menu."""

    economy: Economy = field(default_factory=Economy)
    offers: tuple[Offer, ...] = (
        Offer(6, 1, 0),
        Offer(6, 1, 1),
        Offer(6, 1.25, 1),
        Offer(8, 1, 2),
        Offer(8, 1.25, 2),
    )

    def __post_init__(self):
        if not self.offers:
            raise ValueError("At least one offer is required")

    @cached_property
    def _plans(self):
        return {
            (i, j): self.economy.plan(a, b)
            for i, a in enumerate(self.offers)
            for j, b in enumerate(self.offers)
        }

    @cached_property
    def _markets(self):
        # Cache production and price priorities, never the outcomes at a given cash level.
        markets = {}
        for profile in product(range(len(self.offers)), repeat=4):
            a, b = self._plans[profile[:2]], self._plans[profile[2:]]
            prices = a.prices + b.prices
            output = a.output + b.output
            payroll = a.payroll + b.payroll
            wage_demand = sum(w * s for w, s in zip(payroll, self.economy.spend * 2))
            values = [p * q for p, q in zip(prices, output)]
            sellers = []
            for w, q, p in zip(payroll, output, prices):
                cheaper = sum(v for k, v in zip(prices, values) if k < p)
                tier = sum(v for k, v in zip(prices, values) if k == p)
                sellers.append(_Seller(w, q, p, wage_demand, cheaper, tier))
            markets[profile] = tuple(sellers)
        return markets

    def _cash_demand(self, opening: World) -> float:
        if len(opening) != 2:
            raise ValueError("Provide opening balances for both regions")
        a, b = self.economy.spend
        return sum(a * h.households[0] + b * h.households[1] for h in opening)

    def step(self, opening: World, profile: Profile) -> tuple[Period, Period]:
        """Clear one market, then pay each firm's dividends to its home households."""
        if profile not in self._markets:
            raise ValueError("Provide four valid offer indices")
        plans = self._plans[profile[:2]], self._plans[profile[2:]]
        cash = self._cash_demand(opening)
        sellers = self._markets[profile]
        sales = tuple(firm.sold(cash) for firm in sellers)
        receipts = sum(firm.price * q for firm, q in zip(sellers, sales))
        budget = cash + sellers[0].wage_demand
        fill = min(1.0, receipts / budget) if budget else 0.0

        def settle(region: int) -> Period:
            plan, state = plans[region], opening[region]
            a, b = plan.orders(state, self.economy.spend)
            units = sales[2 * region], sales[2 * region + 1]
            return plan.settle(state, units, (a * fill, b * fill), self.economy.payout)

        return settle(0), settle(1)

    def responses(self, opening: World, profile: Profile) -> tuple[Profile, Gains]:
        """Check each firm against the other three, including demand from new payroll."""
        markets = self._markets
        if profile not in markets:
            raise ValueError("Provide four valid offer indices")
        cash = self._cash_demand(opening)
        replies, gains = [], []
        for i, current in enumerate(profile):
            left, right = profile[:i], profile[i + 1 :]
            profits = [
                markets[left + (k,) + right][i].profit(cash)
                for k in range(len(self.offers))
            ]
            replies.append(_reply(profits, current, TOL))
            gains.append(max(profits) - profits[current])
        return tuple(replies), tuple(gains)

    def equilibria(self, opening: World) -> list[Profile]:
        """Enumerate every pure profile with no profitable unilateral deviation."""
        return [p for p in self._markets if max(self.responses(opening, p)[1]) <= TOL]

    def simulate(
        self, opening: World, *, initial: Profile, periods: int
    ) -> list[TradeRound]:
        """Trade on inherited offers once, then revise simultaneously at current cash."""
        if type(periods) is not int or periods < 1:
            raise ValueError("Periods must be a positive integer")
        profile = initial
        history = []
        for t in range(periods):
            proposed, gains = self.responses(opening, profile)
            if t and proposed != profile:
                profile = proposed
                # The realized rivals may differ from the ones each firm forecast.
                _, gains = self.responses(opening, profile)
            flows = self.step(opening, profile)
            history.append(TradeRound(opening, profile, flows, gains))
            opening = flows[0].closing, flows[1].closing
        return history
