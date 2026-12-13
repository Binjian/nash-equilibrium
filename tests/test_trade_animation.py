import pytest

from economic_nash.economy import Balances, Economy
from economic_nash.trade import TradeGame
from economic_nash.trade_animation import snapshot

OPENING = Balances((14, 14)), Balances((4, 4))
INHERITED = (4, 4, 1, 1)


def test_isolation_keeps_purchases_and_prices_local():
    game = TradeGame()
    large, small = game.offers[4], game.offers[1]
    flows = (
        game.economy.step(OPENING[0], large, large),
        game.economy.step(OPENING[1], small, small),
    )
    europe, china = snapshot(flows, integrated=False)
    for region in (europe, china):
        assert region.exports == region.imports == 0
        assert region.domestic == pytest.approx(2 * region.expenses)
        assert region.buyer_price == pytest.approx(region.seller_price)
    assert (europe.consumption, china.consumption) == pytest.approx((19.8, 8.25))


def test_opening_trade_distinguishes_buyer_and_seller_prices():
    flows = TradeGame().step(OPENING, INHERITED)
    europe, china = snapshot(flows, integrated=True)
    assert (europe.domestic, europe.imports) == pytest.approx((34.5, 15))
    assert (china.domestic, china.imports) == pytest.approx((5, 11.5))
    assert (europe.seller_price, china.seller_price) == pytest.approx((1.25, 1))
    assert (europe.buyer_price, china.buyer_price) == pytest.approx((66 / 56.8,) * 2)
    assert (europe.consumption, china.consumption) == pytest.approx((21.3, 7.1))
    assert (europe.cash, china.cash) == pytest.approx((24.5, 11.5))


@pytest.mark.parametrize("payout", [1, 0.8])
def test_regional_payments_and_production_follow_each_round(payout):
    game = TradeGame(Economy(payout=payout))
    path = game.simulate(OPENING, initial=INHERITED, periods=12)
    for r in path:
        regions = snapshot(r.flows, integrated=True)
        for i, region in enumerate(regions):
            t = r.flows[i]
            assert region.imports == pytest.approx(regions[1 - i].exports)
            assert region.domestic + region.exports == pytest.approx(t.revenue)
            assert region.domestic + region.imports == pytest.approx(
                2 * region.expenses
            )
            assert region.cash - r.opening[i].total == pytest.approx(t.net_exports)
            assert region.jobs == sum(t.employment)
            assert region.wage * region.jobs == pytest.approx(sum(t.payroll))
            assert region.productivity == 10
            assert region.output == 10 * region.jobs


def test_common_start_uses_actual_expenses_when_goods_run_out():
    game = TradeGame(Economy(spend=(0.90, 0.80)))
    flows = game.step(OPENING, (2, 2, 2, 2))
    europe, china = snapshot(flows, integrated=True)
    # Buyers budget 51, but all 40 units sell for a total of 50.
    assert (europe.expenses, china.expenses) == pytest.approx((50 / 3, 25 / 3))
    assert 2 * (europe.consumption + china.consumption) == pytest.approx(40)


def test_balanced_trade_still_has_cross_border_sales():
    game = TradeGame(Economy(spend=(0.90, 0.80)))
    last = game.simulate(OPENING, initial=INHERITED, periods=120)[-1]
    for region in snapshot(last.flows, integrated=True):
        assert region.imports == pytest.approx(360 / 17)
        assert region.exports == pytest.approx(region.imports)
        assert region.consumption == pytest.approx(288 / 17)
        assert region.cash == pytest.approx(18)


def test_without_ffmpeg_the_notebook_still_has_an_animation(monkeypatch):
    from base64 import b64decode
    from io import BytesIO

    from PIL import Image

    from economic_nash.trade_animation import Scene, movie

    game = TradeGame()
    path = game.simulate(OPENING, initial=INHERITED, periods=2)
    reference = snapshot(path[0].flows, integrated=True)
    scenes = [
        Scene(
            i,
            0.75,
            "Trade",
            "Goods and payments",
            1,
            snapshot(r.flows, integrated=True),
            reference,
        )
        for i, r in enumerate(path, 1)
    ]
    monkeypatch.setattr("shutil.which", lambda _: None)
    output = movie(scenes)
    assert "text/html" not in output
    with Image.open(BytesIO(b64decode(output["image/png"]))) as image:
        assert image.is_animated and image.n_frames == 2
        image.seek(1)
        assert image.info["duration"] == 1000
