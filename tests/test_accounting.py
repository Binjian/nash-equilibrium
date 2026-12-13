import pytest

from economic_nash.accounting import account, real_wage


@pytest.mark.parametrize("markup", [0, 0.1, 0.25, 0.5, 1])
def test_full_sales_identities(markup):
    a = account(10_000, 100, markup, workers=50)
    assert a.price == pytest.approx(100 * (1 + markup))
    assert a.price * a.output == pytest.approx(a.payroll + a.full_sales_profit)
    assert a.wage_units * a.price == pytest.approx(a.payroll)
    assert a.labor_share == pytest.approx(1 / (1 + markup))
    assert a.spending_gap() == pytest.approx(a.full_sales_profit)
    assert a.spending_gap(profit_spent=1) == 0


def test_nominal_scale_and_spending():
    a = account(10_000, 100, 0.25)
    b = account(20_000, 100, 0.25)
    assert a.wage_units == b.wage_units == 80
    assert b.price == 2 * a.price == 250
    assert a.spending_gap(wage_spent=0.9, profit_spent=0.4) == pytest.approx(2500)
    assert a.spending_gap(other_demand=3000) == -500
    assert real_wage(100, 0.25) == 80


@pytest.mark.parametrize(
    "args",
    [
        (0, 100, 0),
        (1, -1, 0),
        (1, 0, 1),
        (1, 5, -1),
        (1, 10, float("nan")),
        (1, 1, 0, 0),
        (1, 2, 0, 3.5),
    ],
)
def test_invalid_account(args):
    with pytest.raises(ValueError):
        account(*args)


@pytest.mark.parametrize(
    "kwargs",
    [{"wage_spent": 1.2}, {"profit_spent": -1}, {"other_demand": float("inf")}],
)
def test_invalid_spending(kwargs):
    with pytest.raises(ValueError):
        account(10, 10, 0.2).spending_gap(**kwargs)


def test_welfare_depends_on_distributional_weights():
    from economic_nash.accounting import log_welfare

    for weight in (0.5, 0.8):
        best = max(range(101), key=lambda i: log_welfare(i / 100, weight))
        assert best / 100 == weight
    assert log_welfare(1, 0.8) == float("-inf")
    with pytest.raises(ValueError):
        log_welfare(0.5, 1.5)
