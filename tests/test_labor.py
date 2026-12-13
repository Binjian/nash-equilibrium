import math

import pytest

from economic_nash.labor import LaborEquilibrium, equilibrium, wage_setting


def test_interior_intersection():
    result = equilibrium(100, 0.25, baseline=48, beta=50)
    assert result is not None
    assert result.employment == pytest.approx(0.8)
    assert result.real_wage == pytest.approx(80)
    assert wage_setting(result.employment, 48, 50) == pytest.approx(result.real_wage)


def test_endpoints_and_absent_intersections():
    assert equilibrium(48, 0, 48, 50) == LaborEquilibrium(0, 48)
    assert equilibrium(98, 0, 48, 50) == LaborEquilibrium(1, 98)
    assert equilibrium(47, 0, 48, 50) is None
    assert equilibrium(99, 0, 48, 50) is None


def test_comparative_statics_at_fixed_productivity():
    base = equilibrium(100, 0.25, 48, 50)
    markup_rise = equilibrium(100, 0.5, 48, 50)
    pressure_rise = equilibrium(100, 0.25, 48, 60)
    assert markup_rise.employment < base.employment
    assert markup_rise.real_wage < base.real_wage
    assert pressure_rise.employment < base.employment
    assert pressure_rise.real_wage == base.real_wage


@pytest.mark.parametrize("employment", [-0.01, 1.01, math.inf, math.nan])
def test_invalid_employment(employment):
    with pytest.raises(ValueError, match="employment"):
        wage_setting(employment, 48, 50)


@pytest.mark.parametrize(
    "baseline,beta", [(-1, 50), (math.nan, 50), (48, 0), (48, -1), (48, math.inf)]
)
def test_invalid_wage_curve(baseline, beta):
    with pytest.raises(ValueError):
        equilibrium(100, 0.25, baseline, beta)
