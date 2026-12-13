from itertools import product

import pytest

from economic_nash.economy import Balances, Economy
from economic_nash.trade import TradeGame
from economic_nash.trade_policy import Policy, equilibria, simulate, step

GAME = TradeGame(Economy(spend=(0.90, 0.80)))
OPENING = Balances((14, 14)), Balances((4, 4))
INHERITED = (4, 4, 1, 1)
LARGE = (4, 4, 4, 4)


def test_open_borders_match_free_trade_for_every_offer_profile():
    for profile in product(range(len(GAME.offers)), repeat=4):
        free = GAME.step(OPENING, profile)
        market = step(GAME, OPENING, profile, Policy())
        for actual, expected in zip(market.flows, free):
            assert actual.sales == pytest.approx(expected.sales)
            assert actual.spending == pytest.approx(expected.spending)
            assert actual.tariff_revenue == 0
        assert sum(market.consumption) == pytest.approx(sum(sum(t.sales) for t in free))


def test_bilateral_ban_matches_separate_domestic_markets():
    profile = (2, 3, 4, 2)
    market = step(GAME, OPENING, profile, Policy(eu_quota=0, china_quota=0))
    assert market.imports == (0, 0)
    for i, actual in enumerate(market.flows):
        offers = [GAME.offers[k] for k in profile[2 * i : 2 * i + 2]]
        closed = GAME.economy.step(OPENING[i], *offers)
        assert actual.profits == pytest.approx(closed.profits)
        assert actual.closing.households == pytest.approx(closed.closing.households)
        assert market.consumption[i] == pytest.approx(sum(closed.sales))


def test_european_ban_still_allows_exports_to_china():
    opening = Balances(), Balances((14, 14))
    policy = Policy(eu_quota=0, china_tariff=0.20)
    market = step(GAME, opening, INHERITED, policy)
    # China spends 20 at home, then spends 14 at a delivered price of 1.50.
    assert market.imports == pytest.approx((0, 14 / 1.50))
    assert market.flows[1].tariff_revenue == pytest.approx(14 / 6)
    assert market.flows[0].net_exports == pytest.approx(14 / 1.20)


def test_quota_is_in_units_and_tariff_is_rebated_after_shopping():
    opening = Balances((14, 14)), Balances()
    policy = Policy(china_factor=0.8, eu_tariff=0.10, eu_quota=5)
    market = step(GAME, opening, LARGE, policy)
    eu, china = market.flows
    assert market.imports == pytest.approx((5, 0))
    assert eu.tariff_revenue == pytest.approx(0.50)
    assert eu.spending == pytest.approx((27, 24))
    assert market.consumption[0] == pytest.approx(5 + (51 - 5.50) / 1.25)
    assert eu.closing.households == pytest.approx(
        [30 - spend + (sum(eu.dividends) + 0.50) / 2 for spend in eu.spending]
    )
    assert eu.net_exports == pytest.approx(-5)
    assert china.net_exports == pytest.approx(5)
    assert eu.closing.total + china.closing.total == pytest.approx(28)


def test_chinese_quote_at_threshold_is_exempt():
    market = step(GAME, OPENING, LARGE, Policy(eu_tariff=0.50))
    assert market.imports[0] > 0
    assert market.flows[0].tariff_revenue == 0


def test_quota_limits_deliveries_after_sellers_ration_scarce_stock():
    open_market = step(GAME, OPENING, LARGE, Policy(china_factor=0.85))
    # Chinese firms can supply 40 of the 80 units requested. Europe's
    # proportional allocation is 24, even though it initially orders 48.
    assert open_market.imports[0] == pytest.approx(24)
    capped = step(GAME, OPENING, LARGE, Policy(china_factor=0.85, eu_quota=24))
    assert capped.imports == pytest.approx(open_market.imports)
    assert capped.consumption == pytest.approx(open_market.consumption)


def test_price_disadvantage_can_stop_imports_before_quota_reaches_zero():
    opening = Balances((9, 9)), Balances((9, 9))
    below = Policy(china_factor=0.85, eu_tariff=0.175, eu_quota=2)
    above = Policy(china_factor=0.85, eu_tariff=0.180, eu_quota=2)
    assert step(GAME, opening, LARGE, below).imports[0] == pytest.approx(2)
    market = step(GAME, opening, LARGE, above)
    assert market.imports[0] == 0
    assert market.flows[0].tariff_revenue == 0
    assert market.consumption[0] == pytest.approx(42.5 / 1.25)


def test_equilibria_with_open_borders_match_the_four_firm_game():
    assert equilibria(GAME, OPENING, Policy()) == GAME.equilibria(OPENING)


def test_policy_change_uses_carried_cash_and_current_rules_for_both_replies_and_gains():
    change = Policy(china_factor=0.9, eu_tariff=0.05, china_tariff=0.03)
    policies = [Policy()] * 4 + [change]
    path = simulate(GAME, OPENING, initial=INHERITED, policies=policies)
    free = GAME.simulate(OPENING, initial=INHERITED, periods=4)
    assert [r.profile for r in path[:-1]] == [r.profile for r in free]
    last = path[-1]
    for state, t in zip(last.opening, free[-1].flows):
        assert state.households == pytest.approx(t.closing.households)
        assert state.firms == pytest.approx(t.closing.firms)

    def profits(profile, i):
        for k in range(len(GAME.offers)):
            candidate = profile[:i] + (k,) + profile[i + 1 :]
            trade = step(GAME, last.opening, candidate, change)
            yield trade.flows[i // 2].profits[i % 2]

    for i, choice in enumerate(last.profile):
        forecast = list(profits(path[-2].profile, i))
        assert forecast[choice] == pytest.approx(max(forecast))
        earned = last.market.flows[i // 2].profits[i % 2]
        assert last.gains[i] == pytest.approx(max(profits(last.profile, i)) - earned)
