from itertools import product

import pytest

from economic_nash.economy import Balances, Economy, Offer
from economic_nash.games import pure_nash

IDLE = Offer(6, 1, 0)
SMALL = Offer(6, 1, 1)
LARGE = Offer(8, 1.25, 2)
MENU = [IDLE, SMALL, Offer(6, 1.25, 1), Offer(8, 1, 2), LARGE]


def test_cheapest_first_and_profit_timing():
    opening = Balances()
    m = Economy(spend=(1, 1))
    t = m.step(opening, SMALL, LARGE)
    assert t.employment == (1, 2)
    assert t.payroll == t.spending == (6, 16)
    assert t.output == (10, 20)
    assert t.sales == pytest.approx((10, 12 / 1.25))
    assert t.profits == (4, -4)
    assert t.dividends == (4, 0)
    assert t.closing == Balances((2, 2), (0, -4))
    assert m.step(t.closing, IDLE, IDLE).closing == t.closing


def test_jobs_reservations_and_rationing():
    m = Economy(spend=(1, 1))
    t = m.step(Balances(), Offer(6, 1, 5), Offer(8, 1, 2))
    assert t.employment == (1, 2)
    assert t.sales == pytest.approx((22 / 3, 44 / 3))
    assert m.step(Balances(), Offer(5, 1, 2), SMALL).employment == (0, 1)
    t = m.step(Balances((20, 20)), SMALL, SMALL)
    assert t.sales == (10, 10)
    assert t.spending == pytest.approx((10, 10))
    assert t.closing.households == pytest.approx((20, 20))


@pytest.mark.parametrize("payout", [0, 0.5, 1])
def test_cash_and_goods_conservation(payout):
    m = Economy(payout=payout)
    state = Balances((1.5, 7.0), (-5, 2))
    for a, b in product(MENU, repeat=2):
        t = m.step(state, a, b)
        assert t.closing.total == pytest.approx(state.total)
        assert all(0 <= q <= y for q, y in zip(t.sales, t.output))
        assert sum(t.spending) == pytest.approx(sum(t.payroll) + sum(t.profits))
        assert sum(t.spending) == pytest.approx(
            a.price * t.sales[0] + b.price * t.sales[1]
        )
        state = t.closing


def test_nash_depends_on_opening_purchasing_power():
    for cash, profile in [(0, (0, 0)), (2, (1, 1)), (10, (4, 2)), (16, (4, 4))]:
        g = Economy().stage_game(Balances((cash, cash)), MENU)
        assert pure_nash(g, atol=1e-9) == [profile]


@pytest.mark.parametrize(
    "bad",
    [
        lambda: Offer(-1, 1, 0),
        lambda: Offer(1, 0, 0),
        lambda: Offer(1, 1, -1),
        lambda: Balances((-1, 0)),
        lambda: Balances((1,)),
        lambda: Economy(spend=(2, 0)),
        lambda: Economy(payout=-1),
        lambda: Economy(reservations=()),
        lambda: Economy().stage_game(Balances(), []),
    ],
)
def test_bad_inputs(bad):
    with pytest.raises(ValueError):
        bad()


def test_expanded_offer_menu_permits_joint_deviations():
    from economic_nash.games import deviation_gains

    m = Economy()
    state = Balances((10, 10))
    game = m.stage_game(state, MENU + [Offer(6, 1.24, 1), Offer(8, 1.24, 2)])
    assert deviation_gains(game, 4, 2) == pytest.approx((1.2, 3))
    assert pure_nash(game, atol=1e-9) == [(6, 5)]
    other_game = m.stage_game(state, MENU + [Offer(6, 1.15, 1), Offer(8, 1.15, 2)])
    assert pure_nash(other_game, atol=1e-9) == []
