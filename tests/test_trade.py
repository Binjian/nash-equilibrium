from itertools import product

import pytest

from economic_nash.economy import Balances, Economy
from economic_nash.trade import TradeGame

OPENING = Balances((14, 14)), Balances((4, 4))
INHERITED = (4, 4, 1, 1)
COMMON = (2, 2, 2, 2)
LARGE = (4, 4, 4, 4)


def test_cheaper_imports_sell_first_and_dividends_stay_local():
    game = TradeGame()
    europe, china = game.step(OPENING, INHERITED)
    # The world spends 66. China sells all 20 units, then Europe receives 46.
    assert china.sales == pytest.approx((10, 10))
    assert europe.sales == pytest.approx((18.4, 18.4))
    assert europe.profits == pytest.approx((7, 7))
    assert china.profits == pytest.approx((4, 4))
    assert europe.closing.households == pytest.approx((10, 14.5))
    assert china.closing.households == pytest.approx((5, 6.5))
    assert europe.net_exports == pytest.approx(-3.5)
    assert china.net_exports == pytest.approx(3.5)
    reply, gains = game.responses(OPENING, INHERITED)
    assert reply == (4, 4, 4, 2)
    assert gains == pytest.approx((0, 0, 5 / 3, 1.2))


@pytest.mark.parametrize(
    "profile", [(0, 0, 0, 0), (1, 0, 0, 0), INHERITED, (4, 2, 4, 4)]
)
def test_world_accounting_with_retention(profile):
    game = TradeGame(Economy(payout=0.8))
    flows = game.step(OPENING, profile)
    sales = flows[0].sales + flows[1].sales
    receipts = sum(game.offers[k].price * q for k, q in zip(profile, sales))
    assert sum(sum(t.spending) for t in flows) == pytest.approx(receipts)
    assert sum(t.closing.total for t in flows) == pytest.approx(36)
    for t in flows:
        assert all(0 <= q <= y for q, y in zip(t.sales, t.output))
        assert t.dividends == pytest.approx([0.8 * max(0, p) for p in t.profits])


def test_baseline_has_two_equilibria_at_one_price():
    game = TradeGame()
    pairs = game.equilibria(OPENING)
    assert sorted(pairs) == [(4, 2, 4, 4), (4, 4, 4, 2)]
    for profile in pairs:
        reply, gains = game.responses(OPENING, profile)
        assert reply == profile
        assert gains == pytest.approx((0, 0, 0, 0))
        for t in game.step(OPENING, profile):
            assert t.sales == pytest.approx([y * 6 / 7 for y in t.output])


def test_all_deviation_gains_agree_with_replaying_trades():
    game = TradeGame()
    choices = range(len(game.offers))
    profits = {}
    for profile in product(choices, repeat=4):
        europe, china = game.step(OPENING, profile)
        profits[profile] = europe.profits + china.profits
    for profile, earned in profits.items():
        replies, gains = game.responses(OPENING, profile)
        for i, reply in enumerate(replies):
            alternatives = [
                profits[profile[:i] + (k,) + profile[i + 1 :]][i] for k in choices
            ]
            assert alternatives[reply] == pytest.approx(max(alternatives))
            assert gains[i] == pytest.approx(max(alternatives) - earned[i])


def test_replies_use_updated_cash_and_last_period_offers():
    game = TradeGame()
    initial = (0, 3, 2, 3)
    assert game.responses(OPENING, initial)[0] == LARGE
    first, second = game.simulate(OPENING, initial=initial, periods=2)
    assert first.profile == initial
    assert second.opening == tuple(t.closing for t in first.flows)
    assert second.profile == (2, 4, 4, 4)
    assert second.gains == pytest.approx(
        game.responses(second.opening, second.profile)[1]
    )


def test_baseline_dynamics_depend_on_start():
    game = TradeGame()
    inherited = game.simulate(OPENING, initial=INHERITED, periods=20)
    assert all(r.profile == (4, 4, 4, 2) and max(r.gains) < 1e-9 for r in inherited[1:])
    common = game.simulate(OPENING, initial=COMMON, periods=21)
    assert [r.profile for r in common[1:]] == [LARGE, (4, 2, 4, 2)] * 10
    assert all(max(r.gains) > 0.1 for r in common[1:])


@pytest.mark.parametrize("initial", [INHERITED, COMMON])
def test_higher_spending_supports_one_equilibrium(initial):
    game = TradeGame(Economy(spend=(0.90, 0.80)))
    assert game.equilibria(OPENING) == [LARGE]
    path = game.simulate(OPENING, initial=initial, periods=120)
    assert all(r.profile == LARGE and max(r.gains) < 1e-9 for r in path[1:])
    for t in path[-1].flows:
        assert t.spending == pytest.approx((360 / 17, 360 / 17))
