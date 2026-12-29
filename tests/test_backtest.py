import numpy as np
import pandas as pd

from quant.backtest import backtest, choose, once_a_month
from quant.metrics import worst_fall, yearly_return
from quant.signals import momentum


def fake(days=600, names=20, seed=1):
    dates = pd.bdate_range("2020-01-01", periods=days)
    return pd.DataFrame(np.random.default_rng(seed).normal(0, 0.01, (days, names)), dates, [f"s{n}" for n in range(names)])


def test_no_peeking():
    """Change everything after day 400. What we own up to day 400 must stay the same."""
    past, changed = fake(), fake()
    changed.iloc[401:] = fake(seed=2).iloc[401:]
    a = once_a_month(choose(momentum(past))).shift(1)
    b = once_a_month(choose(momentum(changed))).shift(1)
    pd.testing.assert_frame_equal(a.iloc[:401], b.iloc[:401])


def test_random_prices_make_no_money():
    """On random prices nothing should work. The bug makes a fortune anyway, and that's how you catch it."""
    returns = fake(days=2500, names=49)
    honest = backtest(returns, choose(returns), wait=1)["profit"]
    peeking = backtest(returns, choose(returns), wait=0)["profit"]
    assert abs(yearly_return(honest)) < 0.05
    assert yearly_return(peeking) > 5


def test_weights_add_up_to_all_our_money():
    assert np.allclose(choose(fake()).sum(axis=1), 1)


def test_costs_only_when_we_trade():
    returns = fake(days=5, names=2) * 0
    weights = pd.DataFrame({"s0": [1, 1, 0, 0, 0], "s1": [0, 0, 1, 1, 1]}, returns.index, dtype=float)
    result = backtest(returns, weights, cost=0.001)
    assert result["traded"].tolist()[1:] == [1, 0, 2, 0]  # buy once, then swap everything
    assert np.isclose(result["profit"].sum(), -0.003)


def test_worst_fall():
    assert np.isclose(worst_fall(pd.Series([0.10, -0.50, 0.20])), -0.5)
