"""Run the whole story, one step at a time: python run.py"""
import json
from pathlib import Path

from quant.backtest import backtest, choose, once_a_month
from quant.load import load_industries, load_market
from quant.metrics import luck_test, sharpe, worst_fall, yearly_return
from quant.signals import momentum, yesterday_winner

COST = 0.0005         # 0.05% every time we buy or sell
OLD, NEW = slice("1990", "2009"), slice("2010", "2026")  # we may look at OLD as often as we like, at NEW only once

returns, (market, safe) = load_industries(), load_market()
saved = {}


def show(name, profit, period=slice("1990", "2026")):
    profit = profit[period]
    row = {"return": yearly_return(profit), "sharpe": sharpe(profit, safe), "fall": worst_fall(profit)}
    saved[name] = row
    print(f"{name:<34}{row['return']:>10.1%} a year   Sharpe {row['sharpe']:>5.2f}   worst fall {row['fall']:>6.1%}")


if __name__ == "__main__":
    daily = choose(yesterday_winner(returns))
    show("the whole market", market)
    show("daily winners, with the bug", backtest(returns, daily, wait=0)["profit"])
    show("daily winners, bug fixed", backtest(returns, daily)["profit"])
    show("daily winners, with costs", backtest(returns, daily, cost=COST)["profit"])

    print("\nMomentum, checked once a month, tried on the old years:")
    tries = {}
    for days in (63, 126, 189, 252, 315, 378):
        for skip in (0, 21):
            for top in (5, 10, 15):
                weights = once_a_month(choose(momentum(returns, days, skip), top))
                tries[days, skip, top] = backtest(returns, weights, cost=COST)["profit"]
    ranked = sorted(tries, key=lambda t: sharpe(tries[t][OLD], safe), reverse=True)
    for t in ranked[:3] + ranked[-1:]:
        print(f"  {t[0]:>3} days, skip {t[1]:>2}, top {t[2]:>2}: old Sharpe {sharpe(tries[t][OLD], safe):.2f}")
    best = tries[ranked[0]]
    print(f"\nBest of {len(tries)}: {ranked[0]}")
    show("market, old years", market, OLD)
    show("best momentum, old years", best, OLD)
    show("market, new years", market, NEW)
    show("best momentum, new years", best, NEW)
    beat = sum(sharpe(p[NEW], safe) > sharpe(market[NEW], safe) for p in tries.values())
    print(f"{beat} of {len(tries)} versions have a better Sharpe than the market in the new years")
    luck = luck_test(best[NEW], market)
    print(f"Luck test, new years: beats the market in {luck['wins']:.0%} of 2,000 rebuilt histories, "
          f"by {luck['low']:+.1%} to {luck['high']:+.1%} a year")
    saved["luck"], saved["best"], saved["beat"] = {k: float(v) for k, v in luck.items()}, list(ranked[0]), beat
    Path("out").mkdir(exist_ok=True)
    Path("out/results.json").write_text(json.dumps(saved, indent=1, default=float))
