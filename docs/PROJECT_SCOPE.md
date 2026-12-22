MarketPulse - Git Commit Liquidity
ESILV IF2 - Team 92

Team:
Roman Cianci (RomanCianci)
Romain (romainduale)
Mederic (Mederic-dc)
Tino (tinobnr)

Objective

We want to compare the performance of two software companies, Palantir and Datadog, with the NASDAQ-100 over one year. Both companies work with data but have different activities, which makes the comparison interesting.

Instruments:

- Palantir (PLTR)
- Datadog (DDOG)
- NASDAQ-100 (^NDX)

The selection was validated on December 18, 2026.

Data

We will use Yahoo Finance to get daily closing prices in USD for the two stocks and index points for the NASDAQ-100. All three instruments are compared on their common trading dates.

We remove missing observations instead of filling them artificially. We use closing prices adjusted for stock splits but without dividend reinvestment.

Analytics

We compute daily returns, cumulative performance, base 100 and the performance difference between each stock and the index.

The dashboard will display these results and allow the user to change the period. If the data is unavailable, an error message will be displayed.

Organisation

Roman: project scope, analytics and integration.
Romain: data acquisition and alignment.
Mederic: Dash application.
Tino: tests and continuous integration.

Each task has a GitHub issue and a dedicated branch. Pull requests are reviewed by another member before merging.

Backlog: https://github.com/RomanCianci/esilv-marketpulse-if2-t92/issues

Files

src/data: data acquisition
src/analytics: financial calculations
src/app: dashboard
tests: tests with local data
scripts: application launch

Installation

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

Execution: python -m src.app.dashboard
Tests: python -m pytest -q

Python 3.12 is used for the CI.

Limitations

Historical data depends on Yahoo Finance availability. Tests will use local synthetic data to avoid external requests.

Bloomberg and online deployment are outside the scope of this project.
