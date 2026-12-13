import pytest

from economic_nash.games import WAGE_GAME, deviation_gains
from economic_nash.learning import evaluate, train

HIGH = (0, 0, 0, 0)
LOW = (1, 1, 1, 1)
PUNISH = (0, 1, 1, 1)


@pytest.mark.parametrize("a", [HIGH, LOW])
@pytest.mark.parametrize("b", [HIGH, LOW])
def test_myopic_payoffs_and_gains_match_stage_game(a, b):
    result = evaluate(a, b, discount=0)
    assert result.payoffs == WAGE_GAME[a[0]][b[0]]
    assert result.gains == deviation_gains(WAGE_GAME, a[0], b[0])


@pytest.mark.parametrize("discount", [0.2, 0.4, 0.9])
def test_punishment_discourages_unilateral_defection(discount):
    # After one unilateral Low the rival plays Low forever.
    result = evaluate(PUNISH, PUNISH, discount=discount)
    assert result.payoffs == (8, 8)
    gain = max(0, (1 - discount) * 10 + discount * 5 - 8)
    assert result.gains == pytest.approx((gain, gain))


def test_prefix_then_two_state_cycle():
    # A plays Low. B plays Low after LH and High otherwise.
    # Starting after HH, the resulting path repeats LH, LL.
    result = evaluate(LOW, (0, 0, 1, 0), discount=0.5)
    assert result.payoffs == pytest.approx(((10 + 0.5 * 5) / 1.5, (3 + 0.5 * 5) / 1.5))
    assert result.gains[1] == pytest.approx(5 - result.payoffs[1])
    delayed = evaluate(LOW, PUNISH, discount=0.5)
    assert delayed.payoffs == pytest.approx((7.5, 4))
    assert delayed.gains == pytest.approx((0.5, 1))


def test_train_reproducible_and_evaluable():
    profile = train(seed=42, steps=2000)
    assert profile == train(seed=42, steps=2000)
    assert min(evaluate(*profile).gains) >= 0
    assert train(epsilon=0) == (HIGH, HIGH)
    assert evaluate(HIGH, HIGH).gains == (2, 2)


@pytest.mark.parametrize(
    "kwargs", [{"steps": 0}, {"alpha": 0}, {"epsilon": 1.1}, {"discount": 1}]
)
def test_bad_training_inputs(kwargs):
    with pytest.raises(ValueError):
        train(**kwargs)


def test_bad_evaluation_inputs():
    with pytest.raises(ValueError):
        evaluate(LOW, (0, 1))
    with pytest.raises(ValueError):
        evaluate((0, 0, 0, -1), HIGH)
    with pytest.raises(ValueError):
        evaluate(LOW, HIGH, discount=float("nan"))
