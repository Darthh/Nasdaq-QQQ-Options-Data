"""Put the monthly files back into the files NasdaqBacktests and OptionsBacktests read.

    python rebuild.py [folder]

`folder` holds clones of NasdaqBacktests and OptionsBacktests (default: the folder above this repository).
Writes their data/ folders: the HistData zips, the Dukascopy days and nas100_m1.pkl for NasdaqBacktests;
qqq_m1.pkl, daily.csv and the raw option files for OptionsBacktests. Needs pandas and pyarrow.
The series start where the projects' own files did (2019); the 2016-2018 months here are left out of them.
"""
import shutil
import sys
import zipfile
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
TO = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent
NB, OB = TO / "NasdaqBacktests" / "data", TO / "OptionsBacktests" / "data"


def months(folder: str, pattern: str) -> list[Path]:
    files = sorted((HERE / folder).glob(f"*/{pattern}"))
    assert files, f"no {pattern} files in {folder}"
    return files


def out(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def m1(folder: str, pattern: str, dest: Path, since: str = "") -> None:
    df = pd.concat([pd.read_parquet(p) for p in months(folder, pattern)])
    df = df[df.index >= since] if since else df
    df.to_pickle(out(dest))
    print(f"{dest}: {len(df):,} bars, {df.index[0]} to {df.index[-1]}")


def csv(folder: str, pattern: str, dest: Path, since: bytes = b"") -> None:
    head, body = None, []
    for p in months(folder, pattern):
        h, *rows = p.read_bytes().splitlines(keepends=True)
        head = head or h
        body += [r for r in rows if r >= since]  # rows start with their date
    out(dest).write_bytes(head + b"".join(body))
    print(f"{dest}: {len(body):,} rows")


def table(folder: str, pattern: str, dest: Path) -> None:
    t = pa.concat_tables([pq.read_table(p) for p in months(folder, pattern)])
    pq.write_table(t, out(dest))
    print(f"{dest}: {t.num_rows:,} rows")


# NasdaqBacktests: yearly HistData zips as its fetch_data.py requests them (2026 stays monthly)
for year in sorted(p.name for p in (HERE / "nasdaq100/histdata-m1").iterdir()):
    zips = sorted((HERE / "nasdaq100/histdata-m1" / year).glob("NSXUSD_*.zip"))
    if year == "2026":
        for z in zips:
            shutil.copy2(z, out(NB / "raw" / z.name))
        continue
    with zipfile.ZipFile(out(NB / "raw" / f"NSXUSD_{year}.zip"), "w", zipfile.ZIP_DEFLATED) as dst:
        rows = b""
        for z in zips:
            with zipfile.ZipFile(z) as src:
                rows += src.read(src.namelist()[0])
        dst.writestr(f"DAT_ASCII_NSXUSD_M1_{year}.csv", rows)
        for txt in (HERE / "nasdaq100/histdata-m1" / year).glob("*.txt"):
            dst.write(txt, txt.name)
print(f"{NB / 'raw'}: HistData zips")
for d in (NB / "raw" / "dukascopy", OB / "raw" / "dukascopy"):
    for f in (HERE / "nasdaq100/dukascopy-m1").glob("*/*/*.bi5"):
        shutil.copy2(f, out(d / f.name))
m1("nasdaq100/nas100-m1", "nas100_m1_*.parquet", NB / "nas100_m1.pkl", since="2019-01-01")

# OptionsBacktests
m1("qqq/qqq-m1", "qqq_m1_*.parquet", OB / "qqq_m1.pkl", since="2019-01-02 16:00")
m1("qqq/yahoo-m1", "qqq_1m_yahoo_*.parquet", OB / "raw" / "qqq_1m_yahoo.pkl")
csv("qqq/daily", "qqq_daily_*.csv", OB / "daily.csv", since=b"2018-12-24")
csv("qqq-options/opra-0dte", "opra_0dte_*.csv", OB / "raw" / "opra-0dte" / "0dte_real_opra_v6_grid.csv")
for year in sorted(p.name for p in (HERE / "qqq-options/dubach-eod/chains").iterdir()):
    table("qqq-options/dubach-eod/chains", f"qqq_options_{year}-*.parquet", OB / "raw" / "dubach-qqq" / f"options_{year}.parquet")
table("qqq-options/dubach-eod/underlying", "qqq_underlying_*.parquet", OB / "raw" / "dubach-qqq" / "underlying_prices.parquet")
shutil.copytree(HERE / "qqq-options/yahoo-chains", OB / "raw" / "oceanyang-qqq-option" / "data", dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("LICENSE"))
print(f"{OB / 'raw' / 'oceanyang-qqq-option'}: Yahoo chains")
