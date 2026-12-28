# MarketPulse · Git Commit Liquidity

ESILV IF2 · Team 92 · [Repository](https://github.com/RomanCianci/esilv-marketpulse-if2-t92) · [Backlog](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues)

The instruments were validated on 18 December 2026. The [original specification](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/blob/54086caced9a4d0eb341b6a0556c4a2ea49da36d/docs/PROJECT_SCOPE.md) records the initial plan.

## Financial question

Which stock outperformed the NASDAQ-100, by how much, and does the answer change with the investment horizon?

The dashboard is designed for an analyst comparing two Nasdaq-listed software companies. Palantir (PLTR) sells data integration and decision tools. Datadog (DDOG) helps teams monitor applications and infrastructure. The NASDAQ-100 (^NDX) provides a common benchmark for large non-financial Nasdaq companies.

## Data and comparison

At startup, the app requests one year of daily closes from Yahoo Finance through yfinance. The two stocks are quoted in USD and the index in points. We use split-adjusted closing prices without dividend reinvestment for consistency with a price index.

Dates follow the local trading calendar. We remove incomplete rows and compare all three series on the same dates. A missing close can make a return span several sessions. We show the actual sample dates and flag incomplete observations.

## Dashboard

The analyst chooses 1, 3, 6 or 12 months. A summary table gives cumulative returns and each stock's gap against the index in percentage points. The first chart rebases all three series to 100 on the first common date in the window. The second tracks the gaps over time. Three bar panels show returns between successive common closes.

## Work and acceptance criteria

| Issue | Owner | How to check the result |
|---|---|---|
| [1 · Specification](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/1) | Roman Cianci, team contact | Identify the instruments, source, assumptions and responsibilities. |
| [2 · Prices](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/2) | Romain Duale | Check sorted common dates and positive finite prices. |
| [3 · Analytics](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/3) | Roman Cianci | Check base 100, returns and both gaps against hand calculations. |
| [4 · Dashboard](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/4) | Médéric de Cibeins | Change the period and check the table, plots and error messages. |
| [5 · Tests and CI](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/5) | Tino Bonnier | Run Ruff and pytest with deterministic local fixtures. |
| [6 · Integration](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues/6) | Roman Cianci | Install in a clean environment, start the app and reproduce the comparison. |

The author opens a pull request linked to the issue. Another team member checks the changes before merge. The [pull requests](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/pulls?q=is%3Apr) record reviews and the [CI runs](https://github.com/RomanCianci/esilv-marketpulse-if2-t92/actions) record automated checks.

## Reproduction

Follow the [installation instructions](../README.md#run-locally) with Python 3.12. Run `python -m pytest -q` for offline tests and `bash scripts/run.sh` for the local Dash server. The server needs internet access to download prices. If Yahoo Finance is unavailable, the page displays the error and the user can restart the server to retry.
