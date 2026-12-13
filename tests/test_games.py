import pytest

from economic_nash.games import (
    WAGE_GAME,
    bertrand_game,
    bertrand_price,
    deviation_gains,
    grim_trigger_threshold,
    pure_nash,
)


def test_wage_dilemma():
    assert pure_nash(WAGE_GAME) == [(1, 1)]
    assert deviation_gains(WAGE_GAME, 0, 0) == (2, 2)
    assert deviation_gains(WAGE_GAME, 0, 1) == (2, 0)
    assert deviation_gains(WAGE_GAME, 1, 1) == (0, 0)
    d = grim_trigger_threshold()
    assert d == pytest.approx(0.4)
    assert 8 / (1 - d) == pytest.approx(10 + 5 * d / (1 - d))


def test_rectangular_game_with_ties():
    game = [[(0, 0), (2, 0), (2, 0)], [(1, 1), (1, 2), (2, 2)]]
    assert pure_nash(game) == [(0, 1), (0, 2), (1, 2)]
    assert deviation_gains(game, 1, 0) == (0, 1)


def test_matching_pennies_has_no_pure_equilibrium():
    game = [[(1, -1), (-1, 1)], [(-1, 1), (1, -1)]]
    assert pure_nash(game) == []
    with pytest.raises(ValueError):
        grim_trigger_threshold(game)


def test_tolerance_is_in_profit_units():
    game = [[(4, 1), (4, 1.000001)]]
    assert pure_nash(game) == [(0, 1)]
    assert pure_nash(game, atol=0.00001) == [(0, 0), (0, 1)]


def test_bertrand_sales_and_profit():
    assert bertrand_price(10_000, 100) == 100
    game = bertrand_game([90, 100, 110, 115], wage=10_000, productivity=100, demand=100)
    assert game[0][1] == (-1000, 0)
    assert game[3][2] == (0, 1000)
    assert game[2][2] == (500, 500)
    assert pure_nash(game) == [(1, 1), (2, 2)]


@pytest.mark.parametrize("tick", [10, 1, 0.25])
def test_grid_can_sustain_two_ticks_above_cost(tick):
    prices = [100 + k * tick for k in range(-1, 4)]
    game = bertrand_game(prices, wage=10_000, productivity=100)
    assert pure_nash(game) == [(1, 1), (2, 2), (3, 3)]
    assert deviation_gains(game, 4, 4) == (tick / 2, tick / 2)


@pytest.mark.parametrize("game", [[], [[]], [[(0, 1)], []], [[(0, float("nan"))]]])
def test_invalid_game(game):
    with pytest.raises(ValueError):
        pure_nash(game)


@pytest.mark.parametrize(
    "prices,wage,productivity,demand",
    [([], 10, 1, 1), ([1], -1, 1, 1), ([1], 10, 0, 1), ([1], 10, 1, 0)],
)
def test_invalid_bertrand_inputs(prices, wage, productivity, demand):
    with pytest.raises(ValueError):
        bertrand_game(prices, wage=wage, productivity=productivity, demand=demand)
