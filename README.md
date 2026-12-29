# A backtest that tries to catch itself lying

It tests two simple trading rules on 49 US industries, day by day, from 1990 to 2026.
My first version said 3,040% a year. That was a bug, and most of this project is about finding out when a backtest is wrong.

This is for learning. It isn't financial advice, and nothing in here is ready for real money.

## Run it
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    python data/get_data.py     # free data from the Kenneth R. French Data Library
    python run.py
    python -m pytest

## What came out
| 1990 to 2026 | a year | Sharpe ratio |
|---|---|---|
| the whole market | 10.9% | 0.52 |
| daily winners, with the look-ahead bug | 3,040% | 16.42 |
| daily winners, bug fixed | 15.9% | 0.73 |
| daily winners, with 0.05% for each trade | -4.4% | below zero |

Then momentum, checked once a month, with costs. I tried 36 versions on 1990 to 2009, kept the best one, and looked at 2010 to 2026 once:

| | old years | new years |
|---|---|---|
| best momentum | 18.5%, Sharpe 0.71 | 14.9%, Sharpe 0.66 |
| the whole market | 8.4%, Sharpe 0.33 | 14.1%, Sharpe 0.75 |

In 2,000 rebuilt histories, it beat the market 58% of the time. That isn't enough to say it works.

## What's where
| File | What it does |
|---|---|
| `quant/load.py` | Reads the daily returns |
| `quant/signals.py` | Gives every industry a score |
| `quant/backtest.py` | Replays the past, with a one-day wait and trading costs |
| `quant/metrics.py` | Yearly return, Sharpe ratio, worst fall, bootstrap |
| `tests/` | No peeking, and no profit on random prices |

## Weak points
You can't buy these industries directly, and the real cost of a trade isn't the same for each of them.

Data: Kenneth R. French Data Library, Dartmouth. It isn't in this repo, the script downloads it.
