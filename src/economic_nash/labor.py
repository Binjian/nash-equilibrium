"""A reduced-form wage-setting (WS) and price-setting (PS) model.

Real wages, the baseline and beta are in goods per worker per period.
The quadratic WS curve is an illustrative assumption. It does not specify a
strategic wage bargaining game or pin down a nominal wage or price level.
"""

from dataclasses import dataclass
from math import isclose, isfinite, sqrt

from .accounting import real_wage


@dataclass(frozen=True)
class LaborEquilibrium:
    """Intersection of the WS and PS schedules."""

    employment: float
    real_wage: float


def wage_setting(employment: float, baseline: float, beta: float) -> float:
    """Real wage required at a given employment rate in [0, 1].

    The bargaining pressure parameter beta sets the rise in the required
    real wage between zero and full employment.
    """
    if not 0 <= employment <= 1:
        raise ValueError("employment must be in [0, 1]")
    if not isfinite(baseline) or baseline < 0:
        raise ValueError("baseline must be finite and nonnegative")
    if not isfinite(beta) or beta <= 0:
        raise ValueError("beta must be finite and positive")
    return baseline + beta * employment**2


def equilibrium(
    productivity: float, markup: float, baseline: float, beta: float
) -> LaborEquilibrium | None:
    """Solve baseline + beta * e² = productivity / (1 + markup).

    Both endpoints are feasible. Return None when the PS wage lies outside
    the WS range. At an interior solution, a larger markup or stronger wage
    pressure lowers employment, holding the other parameters fixed.
    """
    wage = real_wage(productivity, markup)
    upper = wage_setting(1.0, baseline, beta)
    if baseline < wage < upper:
        employment = sqrt((wage - baseline) / beta)
    # Allow for rounding when the two schedules meet at an endpoint.
    elif wage <= baseline and isclose(wage, baseline, rel_tol=1e-15):
        employment = 0.0
    elif wage >= upper and isclose(wage, upper, rel_tol=1e-15):
        employment = 1.0
    else:
        return None
    return LaborEquilibrium(employment, wage)
