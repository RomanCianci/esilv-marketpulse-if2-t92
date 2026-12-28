# MarketPulse · Git Commit Liquidity

ESILV · IF2 · Team 92 | [Project specification](docs/PROJECT_SCOPE.md) · [Issues](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues) · [CI runs](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/actions/workflows/ci.yml)

How did Palantir and Datadog perform against the NASDAQ-100 over the same trading dates?
Both companies sell software for working with data. Palantir focuses on operational decisions and Datadog on monitoring applications and infrastructure. The index gives us a common benchmark for large Nasdaq-listed companies.

## Run locally

Use Python 3.12 and Git. From a Linux terminal or Codespace run

```bash
git clone https://github.com/RomanCianci/esilv-marketpulse-if2-t92.git
cd esilv-marketpulse-if2-t92
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash scripts/run.sh
```

On Windows, from the repository root in PowerShell, run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.app.dashboard
```

Open http://127.0.0.1:8050 or the forwarded port 8050 in Codespaces. Stop with Ctrl+C.

## Reading the dashboard

Start with 12 months. The table shows each return over the selected period and the gap against the index.
Switch to 1 month and check the new start date. All three curves start again at 100.
The second chart shows when each stock gained or lost ground against the index. The bars show individual returns between consecutive common trading dates.

| Yahoo Finance symbol | Instrument | Market | Quote |
|---|---|---|---|
| [PLTR](https://finance.yahoo.com/quote/PLTR/) | Palantir Technologies | Nasdaq | USD |
| [DDOG](https://finance.yahoo.com/quote/DDOG/) | Datadog | Nasdaq | USD |
| [^NDX](https://finance.yahoo.com/quote/%5ENDX/) | NASDAQ-100 | Nasdaq index | Points |

At startup, yfinance requests one year of daily Close prices with auto_adjust=False.
We use split-adjusted prices without reinvesting dividends to compare with a price index.
We keep local trading dates, sort them and exclude dates missing from any series.
Weekends and holidays are skipped. A missing quote can make a return span several sessions.
If any dates are dropped, the dashboard reports the count for the full download. A warning appears when the first common date is more than seven calendar days after the requested start, allowing for weekends and holidays. The window ends on the last common date. The app displays the actual dates and observation count.

For a price P, the return between two dates is P(t) / P(t-1) - 1.
Cumulative performance uses the first selected price as denominator. Base 100 equals 100 times P(t) / P(start), so we can compare USD prices and index points.
If PLTR gains 12% and the index gains 8%, the gap is +4 percentage points.

Yahoo Finance requires internet access and may limit requests. If a download fails, check connectivity and restart the app. A window needs at least two common observations. Switching periods reuses the downloaded prices. Restart to refresh them.

## Checks

On Windows, use `.\.venv\Scripts\python.exe` followed by `-m ruff check .`, `-m ruff format --check .` or `-m pytest -q`.

From the repository root with the virtual environment active, run

```bash
ruff check .
ruff format --check .
python -m pytest -q
```

The [workflow](.github/workflows/ci.yml) runs these checks on pull requests and pushes to main.
Tests use synthetic data and mocked downloads. They cover alignment, invalid prices, calculations, period changes and error messages.

## Example calculation

In the three-date test fixture, PLTR rises from 100 to 110 and then to 121.
Two daily gains of 10% compound to 21%. The index rises from 200 to 220, a gain of 10%.
The final PLTR gap is +11 percentage points. DDOG moves from 50 to 45 to 60, ending 10 points ahead of the index.
These numbers come from [the unit tests](tests/test_metrics.py). The dashboard uses Yahoo Finance prices.

## Contributions

| Team member | Pull request | Implementation |
|---|---|---|
| Roman Cianci | [Specification #7](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pull/7) and [analytics #9](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pull/9) | Cumulative returns and benchmark gaps. |
| Romain Duale | [Provider #8](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pull/8) | Alignment of closing prices. |
| Tino Bonnier | [Tests and CI #10](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pull/10) | Local fixtures and GitHub Actions. |
| Médéric de Cibeins | [Dashboard #11](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pull/11) | Period selection and interactive charts. |

[Final integration #6](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/6) covers the launch script, documentation and clean checkout test.

## Reproducing a submitted version

Use the commit or tag recorded at submission to recover the code with `git checkout <commit-or-tag>`.
The one-year market data window moves with the download date. The offline tests keep the same expected results across runs.
