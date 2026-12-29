"""A signal gives every industry a score, every day. A higher score means we'd rather own it."""


def yesterday_winner(returns):
    """Score = how much it went up today."""
    return returns


def momentum(returns, days=252, skip=21):
    """Score = how much it went up over the last year, leaving out the last month."""
    prices = (1 + returns).cumprod()
    return prices.shift(skip) / prices.shift(days) - 1
