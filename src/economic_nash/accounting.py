"""A one-good, one-period production account. All monetary amounts use one currency."""

from dataclasses import dataclass
from math import isfinite


def real_wage(productivity: float, markup: float) -> float:
    """Units purchasable with one salary at a markup on unit labor cost."""
    if not isfinite(productivity) or productivity <= 0:
        raise ValueError("productivity must be finite and positive")
    if not isfinite(markup) or markup < 0:
        raise ValueError("markup must be finite and nonnegative")
    return productivity / (1 + markup)


@dataclass(frozen=True)
class Account:
    """Quantities and monetary flows conditional on the posted price."""

    price: float
    output: float
    payroll: float
    wage_units: float
    full_sales_profit: float

    @property
    def labor_share(self) -> float:
        """Wages divided by the posted value of production."""
        return self.wage_units / self.output

    def spending_gap(
        self, *, wage_spent: float = 1, profit_spent: float = 0, other_demand: float = 0
    ) -> float:
        """Extra money needed to sell all output, negative for excess demand.

        This checks a candidate full-sales allocation. It cannot finance
        purchases with profits that sellers have not yet earned.
        """
        if not (0 <= wage_spent <= 1 and 0 <= profit_spent <= 1):
            raise ValueError("spending fractions must be in [0, 1]")
        if not isfinite(other_demand) or other_demand < 0:
            raise ValueError("other_demand must be finite and nonnegative")
        return (
            (1 - wage_spent) * self.payroll
            + (1 - profit_spent) * self.full_sales_profit
            - other_demand
        )


def account(
    wage: float, productivity: float, markup: float, workers: int = 1
) -> Account:
    """Compute the benchmark with labor as the only cost, per common period."""
    if not isfinite(wage) or wage <= 0:
        raise ValueError("wage must be finite and positive")
    if type(workers) is not int or workers < 1:
        raise ValueError("workers must be a positive integer")
    affordable = real_wage(productivity, markup)
    payroll = workers * wage
    return Account(
        price=wage / affordable,
        output=workers * productivity,
        payroll=payroll,
        wage_units=workers * affordable,
        full_sales_profit=markup * payroll,
    )


def log_welfare(labor_share: float, worker_weight: float) -> float:
    """Weighted log utility of two groups' shares of a fixed consumption pie.

    Workers receive only salaries and owners only profits in this benchmark.
    All output is purchased. At zero consumption, log utility tends to -inf.
    """
    from math import log, log1p

    if not 0 < worker_weight < 1 or not 0 <= labor_share <= 1:
        raise ValueError("Use a weight in (0, 1) and a share in [0, 1]")
    if labor_share in (0, 1):
        return float("-inf")
    return worker_weight * log(labor_share) + (1 - worker_weight) * log1p(-labor_share)
