# Nasdaq-QQQ-Options-Data

Every Nasdaq-100 and QQQ data file collected for two backtest projects, in one place, so anyone can rerun them without hunting down the sources:

- [NasdaqBacktests](https://github.com/Darthh/NasdaqBacktests): an intraday NAS100 trend strategy on one-minute bars, 2019 to Nov 2026.
- [OptionsBacktests](https://github.com/Darthh/OptionsBacktests): the same signals traded as same-day (0DTE) QQQ debit spreads.

The data was collected up to 9 December 2026. **Every dataset is cut into one file per month, in a folder per year**, so you can go straight to, say, `nasdaq100/nas100-m1/2024/nas100_m1_2024-03.parquet`. [`rebuild.py`](rebuild.py) joins the months back into the files the backtests read.

The NAS100 and QQQ minute bars and the daily closes go back to January 2016. The projects started in 2019, so 2016–2018 were built afterwards with their own code (see [2016 to 2018](#2016-to-2018)).

**Credit for the data belongs to its sources, listed under [Sources and credits](#sources-and-credits).** This repository only gathers the files. Each source keeps its own licence or terms.

## What is here

| Folder | One file per month | Months | Source | Licence / terms |
|---|---|---|---|---|
| `nasdaq100/histdata-m1/YYYY/` | `NSXUSD_YYYYMM.zip`: NAS100 CFD one-minute **bid** bars, as HistData names its monthly files. Each year folder up to 2025 also has HistData's gap report for the year (`.txt`). | Jan 2016 – Nov 2026 (to the 13th) | [HistData.com](https://www.histdata.com) | HistData's free-download terms |
| `nasdaq100/dukascopy-m1/YYYY/MM/` | `USATECHIDXUSD_YYYYMMDD.bi5`: one-minute bid candles, one file per UTC day (112 days), used where HistData has gaps | Mar 2016 – Nov 2026 | [Dukascopy](https://www.dukascopy.com) datafeed | Dukascopy's terms |
| `nasdaq100/nas100-m1/YYYY/` | `nas100_m1_YYYY-MM.parquet`: the built series, HistData bars in New York time with gap sessions filled from Dukascopy (feed and ticks) | Jan 2016 – Nov 2026, 3.7 M bars | built by NasdaqBacktests `fetch_data.py`; 2016–2018 [added later](#2016-to-2018) | as its sources |
| `nasdaq100/spread_samples.json` | Median NAS100 bid/ask spread per 5-minute slot, keyed by month (`YYYYMM`) | Sep of each year, 2020 – 2026 | built from HistData ticks by `fetch_spreads.py` | as its source |
| `nasdaq100/sources.json`, `sources_2016-2018.json` | Which sessions came from Dukascopy or the ticks, which are short, which are pending | | NasdaqBacktests | |
| Release [`ustech-ticks`](https://github.com/Darthh/Nasdaq-QQQ-Options-Data/releases/tag/ustech-ticks) | `USTECH-YYYY-MM-partNNNN.parquet`: Dukascopy USTECH bid/ask ticks, 132 files (2.3 GB), too large for the repository itself | Jan 2023 – May 2026 | [CarlosSilva1/ustech-ticks](https://huggingface.co/datasets/CarlosSilva1/ustech-ticks) on Hugging Face | CC BY 4.0 |
| `qqq/qqq-m1/YYYY/` | `qqq_m1_YYYY-MM.parquet`: NAS100 bars scaled to QQQ by the previous close ratio, then real Yahoo QQQ bars | Jan 2016 – Dec 2026 (4 Jan 2016 to 8 Dec 2026), 3.7 M bars | built by OptionsBacktests `fetch_data.py`; 2016–2018 [added later](#2016-to-2018) | as its sources |
| `qqq/yahoo-m1/YYYY/` | `qqq_1m_yahoo_YYYY-MM.parquet`: real QQQ one-minute bars, pre-market to after-hours | Nov – Dec 2026 (13 Nov – 8 Dec) | Yahoo Finance (served for 30 days only) | Yahoo's terms |
| `qqq/daily/YYYY/` | `qqq_daily_YYYY-MM.csv`: QQQ close, VXN, NAS100 close and their ratio per day. `nas_close` and `ratio` are blank for 24–31 Dec 2018, as in the file OptionsBacktests used. | Dec 2015 – Dec 2026 | Yahoo Finance + the NAS100 series | Yahoo's terms |
| `qqq/vol_profile.json`, `qqq/sources.json` | Intraday volatility profile and data-coverage log | | OptionsBacktests | |
| `qqq-options/dubach-eod/chains/YYYY/` | `qqq_options_YYYY-MM.parquet`: QQQ end-of-day option chains (4 PM snapshot, bid/ask/size, IV, greeks, all expiries). OptionsBacktests used 2024–2025; 2016–2023 come from the same mirror. The source lacks one session in 2016 and in each of 2018–2021: 14 Jan 2016, 6 Nov 2018, 3 Sep 2019, 23 Jun 2020 and 4 Nov 2021. | Jan 2016 – Dec 2025 (to the 15th) | Philipp Dubach's dataset, via the [anahatsingh-ui](https://github.com/anahatsingh-ui/options-dataset-hist) mirror | MIT (`LICENSE` in `dubach-eod/`) |
| `qqq-options/dubach-eod/underlying/YYYY/` | `qqq_underlying_YYYY-MM.parquet`: QQQ daily prices from the same dataset | Nov 1999 – Dec 2025 | as above | MIT |
| `qqq-options/yahoo-chains/YYYY/MM/DD/` | Yahoo's full QQQ option chain saved after each close: one folder per run date, one CSV per expiry, named by expiry date (229 days) | Jan – Dec 2026 (18 Jan – 9 Dec) | [oceanyang2024/qqq-option](https://github.com/oceanyang2024/qqq-option) | MIT (`LICENSE` in the folder) |
| `qqq-options/opra-0dte/YYYY/` | `opra_0dte_YYYY-MM.csv`: real OPRA 0DTE QQQ **call** asks at 10:00–14:45, used to calibrate the option model. Its `exit_bid` column is not at the close. | Nov 2025 – Jun 2026 (96 sessions) | [aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS), built from Databento OPRA | none published (see [below](#about-the-opra-file)) |

Which month a row belongs to: New York time for the minute bars, HistData's own clock for its zips, the UTC day for Dukascopy, and the session date for daily data and option chains.

The projects saved the minute series as pandas pickles. They are Parquet here, which is safe to open from a download; `rebuild.py` writes the pickles back.

## Rerun a project with this data

Clone the projects and this repository side by side, then rebuild their `data/` folders:

```bash
git clone https://github.com/Darthh/Nasdaq-QQQ-Options-Data.git
git clone https://github.com/Darthh/NasdaqBacktests.git
git clone https://github.com/Darthh/OptionsBacktests.git
python Nasdaq-QQQ-Options-Data/rebuild.py
```

`rebuild.py` needs pandas and pyarrow. It writes the yearly HistData zips, the Dukascopy days and `nas100_m1.pkl` into `NasdaqBacktests/data/`, and `qqq_m1.pkl`, `daily.csv` and the raw option files into `OptionsBacktests/data/`. Give it another folder as its argument if your clones live elsewhere. The rebuilt files equal the originals: the HistData zips and `daily.csv` byte for byte, the minute series and option tables value for value. The OPRA grid has the same rows, grouped by month. The series start where the projects' own files did (NAS100 and QQQ in January 2019, `daily.csv` on 24 Dec 2018), so the 2016–2018 months are left out of them.

To rebuild the NAS100 series from scratch instead, NasdaqBacktests' `fetch_data.py` also reads the tick files, in their `year=YYYY/month=MM/` folders. Run this from the folder that holds the clones:

```bash
gh release download ustech-ticks -R Darthh/Nasdaq-QQQ-Options-Data -D ticks
for f in ticks/USTECH-*.parquet; do n=$(basename "$f"); d="NasdaqBacktests/data/raw/ustech-ticks/year=${n:7:4}/month=${n:12:2}"; mkdir -p "$d"; mv "$f" "$d/"; done
```

## 2016 to 2018

The projects started in 2019. The NAS100 and QQQ series were extended back to January 2016 afterwards with the projects' own `fetch_data.py` code:

- **NAS100:** HistData's 2016–2018 yearly zips, with the 9 sessions HistData cannot trade taken from Dukascopy (`nasdaq100/sources_2016-2018.json`). All 748 full sessions are complete. Built the same way, 2019 comes out identical to NasdaqBacktests' file.
- **Clock:** HistData stamped 2016–2018 in New York time, not London time minus 5 hours as it does from 2019. The two differ only in the weeks when the US is on summer time and Europe is not, where the newer rule puts the 09:30 open at 10:30. The 2016–2018 bars use New York time, and the 09:30 bar is the widest of the open in all 36 months.
- **Feeds:** from 2019, HistData's bars equal Dukascopy's. Before 2019 they move together (minute returns correlate 0.85–1.00) but sit about 1–2 points apart, and 13.6 points apart on 5 Apr 2018. The 9 sessions filled from Dukascopy can show that step where they join HistData.
- **QQQ:** the NAS100 bars scaled by the previous session's NAS100/QQQ close ratio, with QQQ and VXN daily closes from Yahoo Finance from 22 Dec 2015. The first session, 4 Jan 2016, has no earlier ratio and is missing. The first session of 2019, which OptionsBacktests' file starts after, is now included. January 2019 is otherwise identical to OptionsBacktests' file.

## Formats and clocks

| Data | Format | Clock |
|---|---|---|
| HistData zips | `DAT_ASCII_NSXUSD_M1_YYYYMM.csv`, `;`-separated: `YYYYMMDD HHMMSS;open;high;low;close;volume` | London time minus 5 hours from 2019 (it follows European summer time), not a fixed UTC−5; New York time in the 2016–2018 files |
| Dukascopy `.bi5` | LZMA; 24-byte big-endian records: seconds from midnight, open, close, low, high (u4, ÷1000), volume (f4) | UTC |
| Tick Parquet | Bid and ask per tick | UTC |
| `nas100_m1`, `qqq_m1`, `qqq_1m_yahoo` | Parquet, columns `open high low close`, index `time` | New York time, no time zone attached |
| Dubach chains | Parquet, Alpha Vantage-style columns: `symbol expiration strike type last mark bid bid_size ask ask_size volume open_interest date implied_volatility delta gamma theta vega rho in_the_money` | `date` is the session; the snapshot is taken at 4 PM |
| Yahoo chains | CSV per expiry, Yahoo columns: `contractSymbol lastTradeDate strike lastPrice bid ask ... impliedVolatility type` | Folder is the run date; use `lastTradeDate` (UTC) for the session |
| OPRA grid | CSV: `date entry_hour strike qqq_entry qqq_close otm_pct_entry entry_ask exit_bid intrinsic_close max_bid_seen max_intrinsic` | New York time |

## About the OPRA file

The `qqq-options/opra-0dte/` files are `data/0dte_real_opra_v6_grid.csv` from [aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS) by Ayman Amarouche, cut by month and otherwise unchanged. That repository publishes no licence, and the quotes come from Databento's OPRA feed, so no licence is granted for these files here. All credit is the author's. They will be removed if the author or Databento asks.

## Sources and credits

- **Philipp D. Dubach** ([philippdubach](https://github.com/philippdubach)): *Historic Options Dataset: SPY, IWM, and QQQ Options 2008–2025*, MIT. The QQQ 2016 to 2025 end-of-day chains and QQQ daily prices.
- **anahatsingh-ui** ([anahatsingh-ui/options-dataset-hist](https://github.com/anahatsingh-ui/options-dataset-hist)): the preservation mirror of Dubach's dataset after the original went offline; the files here came from it.
- **oceanyang2024** ([oceanyang2024/qqq-option](https://github.com/oceanyang2024/qqq-option)), MIT: a GitHub Action that saves Yahoo's QQQ option chain after every close in 2026.
- **aymanokoji** ([aymanokoji/0DTE_QQQ_OPTIONS](https://github.com/aymanokoji/0DTE_QQQ_OPTIONS)): the OPRA 0DTE grid used for calibration (no licence published; see [About the OPRA file](#about-the-opra-file)).
- **CarlosSilva1** ([ustech-ticks](https://huggingface.co/datasets/CarlosSilva1/ustech-ticks) on Hugging Face), CC BY 4.0: Dukascopy USTECH ticks, used to rebuild 63 NAS100 gap sessions.
- **[HistData.com](https://www.histdata.com)**: free NSXUSD one-minute bars and ticks.
- **[Dukascopy](https://www.dukascopy.com)**: the USATECHIDXUSD minute-candle datafeed.
- **[Yahoo Finance](https://finance.yahoo.com)**: QQQ one-minute and daily bars, VXN, and the option chains saved by oceanyang2024.

If you hold rights to any of these files and want them removed, open an issue.

## Licence

This repository adds no licence of its own to the data. Each file stays under its source's licence or terms, listed in the table above: MIT for the Dubach and oceanyang chains (their licence files sit next to the data), CC BY 4.0 for the ticks, the provider's terms for HistData, Dukascopy and Yahoo data, and no published licence for the OPRA file. `rebuild.py` is free to use. Nothing here is investment advice.
