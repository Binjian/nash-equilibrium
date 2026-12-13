from itertools import pairwise

import pytest

from economic_nash.dynamics import simulate
from economic_nash.economy import Balances, Economy, Offer

MENU = [
    Offer(6, 1, 0),
    Offer(6, 1, 1),
    Offer(6, 1.25, 1),
    Offer(8, 1, 2),
    Offer(8, 1.25, 2),
]


@pytest.mark.parametrize(
    "cash, gain, profile, spending",
    [(14, 2.5, (4, 4), 270 / 11), (4, 1.75, (1, 1), 90 / 11)],
)
def test_offers_settle_before_household_spending(cash, gain, profile, spending):
    opening = Balances((cash, cash))
    path = simulate(Economy(), opening, MENU, initial=(2, 2), periods=20)
    assert len(path) == 20
    assert path[0].opening == opening
    assert path[0].profile == (2, 2)
    assert path[0].gains == pytest.approx((gain, gain))
    for previous, current in pairwise(path):
        assert current.opening == previous.flows.closing
        assert current.profile == profile
        assert current.gains == pytest.approx((0, 0))
    assert path[1].flows.spending != pytest.approx((spending, spending))
    assert path[-1].flows.spending == pytest.approx((spending, spending))


def test_retaining_profit_changes_the_high_cash_path():
    economy = Economy(payout=0.8)
    path = simulate(economy, Balances((14, 14)), MENU, initial=(2, 2), periods=120)
    assert path[1].profile == (4, 4)
    assert path[1].gains == pytest.approx((0, 0))
    assert all(r.profile == (1, 1) for r in path[7:])
    assert path[-1].flows.spending == pytest.approx((6, 6))
    assert path[-1].flows.closing.total == pytest.approx(28)


def test_both_respond_to_previous_offers_with_current_cash():
    path = simulate(Economy(), Balances((10, 10)), MENU, initial=(0, 3), periods=3)
    # Using stale balances gives (4, 4). Updating A before B gives (2, 2).
    assert [r.profile for r in path] == [(0, 3), (2, 4), (4, 2)]
    assert path[1].gains == pytest.approx((4 / 95, 63 / 190))


def test_keep_current_best_offer_or_choose_first_best():
    # A can switch to 1 or 3. B can keep 2 or switch to 1.
    path = simulate(Economy(), Balances((2, 2)), MENU, initial=(0, 2), periods=2)
    assert path[1].profile == (1, 2)


@pytest.mark.parametrize(
    "initial, periods, atol",
    [
        ((-1, 0), 1, 0),
        ((0, len(MENU)), 1, 0),
        ((0, 0), 0, 0),
        ((0, 0), 1, -1),
        ((0, 0), 1, float("nan")),
    ],
)
def test_invalid_inputs(initial, periods, atol):
    with pytest.raises(ValueError):
        simulate(
            Economy(), Balances(), MENU, initial=initial, periods=periods, atol=atol
        )
