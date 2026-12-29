"""The four numbers people ask about first."""
import numpy as np

DAYS = 252  # trading days in a year


def yearly_return(profit):
    return (1 + profit).prod() ** (DAYS / len(profit)) - 1


def sharpe(profit, safe):
    """Return above the safe rate, for each unit of risk."""
    extra = profit - safe.reindex(profit.index)
    return extra.mean() / extra.std() * np.sqrt(DAYS)


def worst_fall(profit):
    """The biggest drop from a high point."""
    money = (1 + profit).cumprod()
    return (money / money.cummax() - 1).min()


def luck_test(profit, market, tries=2000, block=21, seed=0):
    """Rebuild history from random months, many times. How often does the strategy beat the market?"""
    extra = (np.log1p(profit) - np.log1p(market.reindex(profit.index))).to_numpy()
    random = np.random.default_rng(seed)
    starts = random.integers(0, len(extra) - block, size=(tries, len(extra) // block))
    sums = np.concatenate([[0], extra.cumsum()])
    yearly = (sums[starts + block] - sums[starts]).sum(axis=1) / (starts.shape[1] * block) * DAYS
    return {"wins": (yearly > 0).mean(), "low": np.quantile(yearly, 0.025), "high": np.quantile(yearly, 0.975)}
