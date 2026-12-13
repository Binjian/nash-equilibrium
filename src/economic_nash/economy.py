"""A two-firm experiment where today's payroll helps fund today's purchases.

Each of two households supplies workers to its local firm and owns half of
both firms. Workers accept offers at or above nominal reservation wages.
Identical perishable goods sell cheapest first, with proportional rationing.
Firms can borrow without limit. This is a short-run experiment.
"""

from dataclasses import dataclass
from math import isfinite

from .games import Game, Payoff


@dataclass(frozen=True)
class Offer:
    """A firm's joint choice of salary, unit price and job openings."""

    wage: float
    price: float
    jobs: int

    def __post_init__(self):
        if not all(isfinite(x) and x > 0 for x in (self.price, self.wage)):
            raise ValueError("Wage and price must be positive and finite")
        if type(self.jobs) is not int or self.jobs < 0:
            raise ValueError("Jobs must be a nonnegative integer")


@dataclass(frozen=True)
class Balances:
    """Money held by worker households and firms at a period boundary."""

    households: Payoff = (0.0, 0.0)
    firms: Payoff = (0.0, 0.0)

    def __post_init__(self):
        for pair in (self.households, self.firms):
            if len(pair) != 2 or not all(map(isfinite, pair)):
                raise ValueError("Provide two finite balances per sector")
        if min(self.households) < 0:
            raise ValueError("Households cannot borrow")

    @property
    def total(self) -> float:
        return sum(self.households) + sum(self.firms)


@dataclass(frozen=True)
class Period:
    """Flows for one round, plus the opening balances for the next one."""

    employment: tuple[int, int]
    payroll: Payoff
    output: Payoff
    sales: Payoff  # units sold by each firm
    spending: Payoff  # money spent by each household
    profits: Payoff
    dividends: Payoff  # paid by each firm after sales
    closing: Balances
    tariff_revenue: float = 0.0  # returned to local households after shopping

    @property
    def revenue(self) -> float:
        """Money received by both local firms from all customers."""
        return sum(self.payroll) + sum(self.profits)

    @property
    def net_exports(self) -> float:
        """Exports less imports at producer prices, excluding local duties."""
        return self.revenue - (sum(self.spending) - self.tariff_revenue)


@dataclass(frozen=True)
class Production:
    """Local activity shared by the closed and open goods markets."""

    employment: tuple[int, int]
    payroll: Payoff
    output: Payoff
    prices: Payoff

    def orders(self, opening: Balances, spend: Payoff) -> Payoff:
        a, b = opening.households
        return spend[0] * (a + self.payroll[0]), spend[1] * (b + self.payroll[1])

    def settle(
        self,
        opening: Balances,
        sales: Payoff,
        spending: Payoff,
        payout: float,
        *,
        tariff_revenue: float = 0.0,
    ) -> Period:
        """Split dividends and tariff receipts locally after shopping."""
        payroll = self.payroll
        cash = [x + w for x, w in zip(opening.households, payroll)]
        receipts = [p * q for p, q in zip(self.prices, sales)]
        profits = receipts[0] - payroll[0], receipts[1] - payroll[1]
        dividends = (payout * max(profits[0], 0), payout * max(profits[1], 0))
        each = (sum(dividends) + tariff_revenue) / 2
        closing = Balances(
            households=(cash[0] - spending[0] + each, cash[1] - spending[1] + each),
            firms=(
                opening.firms[0] + profits[0] - dividends[0],
                opening.firms[1] + profits[1] - dividends[1],
            ),
        )
        return Period(
            self.employment,
            payroll,
            self.output,
            sales,
            spending,
            profits,
            dividends,
            closing,
            tariff_revenue,
        )


def _sell(prices: Payoff, output: Payoff, budget: float) -> Payoff:
    if prices[0] == prices[1]:
        value = sum(output) * prices[0]
        fraction = min(1.0, budget / value) if value else 0.0
        return output[0] * fraction, output[1] * fraction
    first = int(prices[1] < prices[0])
    units = [0.0, 0.0]
    for i in (first, 1 - first):
        units[i] = min(output[i], budget / prices[i])
        budget = max(0.0, budget - units[i] * prices[i])
    return units[0], units[1]


@dataclass(frozen=True)
class Economy:
    """Each labor pool has the same reservation wages, one per potential hire."""

    productivity: float = 10.0
    reservations: tuple[float, ...] = (6.0, 8.0)
    spend: Payoff = (0.9, 0.75)
    payout: float = 1.0

    def __post_init__(self):
        if not isfinite(self.productivity) or self.productivity <= 0:
            raise ValueError("Productivity must be positive and finite")
        if not self.reservations or not all(
            isfinite(w) and w >= 0 for w in self.reservations
        ):
            raise ValueError("Provide nonnegative finite reservation wages")
        if len(self.spend) != 2 or not all(
            0 <= x <= 1 for x in (*self.spend, self.payout)
        ):
            raise ValueError("Provide two spending rates and one payout rate in [0, 1]")

    def plan(self, a: Offer, b: Offer) -> Production:
        """Determine local employment, payroll and supply before buyers shop."""

        def hires(offer: Offer) -> int:
            return min(offer.jobs, sum(offer.wage >= w for w in self.reservations))

        n = hires(a), hires(b)
        payroll = a.wage * n[0], b.wage * n[1]
        output = self.productivity * n[0], self.productivity * n[1]
        return Production(n, payroll, output, (a.price, b.price))

    def step(self, opening: Balances, a: Offer, b: Offer) -> Period:
        """Hire, pay, purchase, settle profits, then distribute dividends."""
        plan = self.plan(a, b)
        orders = plan.orders(opening, self.spend)
        sales = _sell(plan.prices, plan.output, sum(orders))
        receipts = sum(p * q for p, q in zip(plan.prices, sales))
        fill = min(1.0, receipts / sum(orders)) if sum(orders) else 0.0
        return plan.settle(
            opening, sales, (orders[0] * fill, orders[1] * fill), self.payout
        )

    def stage_game(self, opening: Balances, offers: list[Offer]) -> Game:
        """Current profits for every pair of offers at the same opening balances."""
        if not offers:
            raise ValueError("At least one offer is required")
        return [[self.step(opening, a, b).profits for b in offers] for a in offers]
