"""Replay the past: what would have happened if we had followed the rule every day?"""
import pandas as pd


def choose(scores, top=10):
    """Split the money equally between the 10 industries with the best scores."""
    best = scores.rank(axis=1, ascending=False) <= top
    return best.astype(float).div(best.sum(axis=1), axis=0).fillna(0)


def once_a_month(weights):
    """Only change what we own on the last trading day of each month."""
    month = weights.index.to_period("M")
    last_day = ~month.duplicated(keep="last")
    return weights[last_day].reindex(weights.index).ffill().fillna(0)


def backtest(returns, weights, wait=1, cost=0.0):
    """wait=1: decide after today closes, earn from tomorrow. wait=0 is the bug: it uses today's result to pick today."""
    owned = weights.shift(wait).fillna(0)
    earned = (owned * returns).sum(axis=1)
    traded = owned.diff().abs().sum(axis=1)  # how much we bought and sold that day
    return pd.DataFrame({"profit": earned - traded * cost, "traded": traded})
