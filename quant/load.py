"""Turn the two downloaded files into clean tables of daily returns."""
import io
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "data" / "raw"


def read_table(lines):
    """One row per day, one column per industry. 0.56 in the file means 0.56%, so we divide by 100."""
    table = pd.read_csv(io.StringIO("\n".join(lines)), index_col=0)
    table.columns = table.columns.str.strip()
    table.index = pd.to_datetime(table.index.astype(str).str.strip(), format="%Y%m%d")
    return table.astype(float).replace([-99.99, -999], np.nan) / 100  # -99.99 means "no data"


def load_industries(start="1989"):
    lines = (RAW / "49_Industry_Portfolios_Daily.csv").read_text().splitlines()
    first = next(n for n, line in enumerate(lines) if "Average Value Weighted" in line)
    last = next(n for n, line in enumerate(lines) if "Average Equal Weighted" in line)
    return read_table([line for line in lines[first + 1:last] if line.strip()])[start:]


def load_market(start="1989"):
    """The whole US stock market: its return above the safe rate, plus the safe rate."""
    lines = (RAW / "F-F_Research_Data_Factors_daily.csv").read_text().splitlines()
    rows = [line for line in lines if line[:8].isdigit()]
    table = read_table([",Mkt-RF,SMB,HML,RF"] + rows)[start:]
    return table["Mkt-RF"] + table["RF"], table["RF"]
