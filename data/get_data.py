"""Download free daily returns since 1926 from the Kenneth R. French Data Library (Dartmouth)."""
import io
import urllib.request
import zipfile
from pathlib import Path

SITE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = ["49_Industry_Portfolios_daily_CSV.zip", "F-F_Research_Data_Factors_daily_CSV.zip"]
RAW = Path(__file__).parent / "raw"

if __name__ == "__main__":
    for name in FILES:
        request = urllib.request.Request(SITE + name, headers={"User-Agent": "Mozilla/5.0"})
        zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(request).read())).extractall(RAW)
        print("saved", name)
