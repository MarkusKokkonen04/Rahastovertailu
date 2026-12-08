# Fund risk–return comparison (5 years)

[Suomeksi](README.md)

I compared five euro-denominated index funds over five years. The equity funds returned
7–11% a year, and world, US and European equities were nearly level on a risk-adjusted
basis (Sharpe 0.58–0.63). Euro area government bonds returned −2.8% a year. When interest
rates rose in 2022, the bonds fell more than any of the equity funds and did not protect an
equity portfolio.

*Markus Kokkonen, Accounting and Finance student, University of Vaasa ·
[LinkedIn](https://www.linkedin.com/in/markus-kokkonen/). A student project, not investment advice.*

![Growth of a €100 investment in five funds from 26 Nov 2021 to 26 Nov 2026](kuvat/en/1_kasvu_100e.png)

The figures are based on closing prices from 26 Nov 2021 to 26 Nov 2026, and the period
is fixed in the script. I compare return, risk, risk-adjusted return, drawdowns and
correlations, and look at 2022 separately.

The code and output files are in Finnish. Charts are in `kuvat/` (English versions in
`kuvat/en/`) and results in `tulokset/`. Prices are saved to `data/` when the script is
run (not included in the repository).

## Funds compared

| Asset class | ETF | Ticker (Xetra, EUR) |
|---|---|---|
| Global equities | iShares Core MSCI World | EUNL.DE |
| US equities | iShares Core S&P 500 | SXR8.DE |
| European equities | iShares Core MSCI Europe | IQQY.DE |
| Emerging markets | iShares Core MSCI EM IMI | IS3N.DE |
| Euro area government bonds | iShares Core € Govt Bond | EUNH.DE |
| *Risk-free rate* | Xtrackers EUR Overnight Rate Swap (€STR) | XEON.DE |

All funds trade on the same exchange in the same currency, so these are the returns a
euro investor gets, including the effect of exchange rates.

## Method

- **Data:** daily closing prices from Yahoo Finance (`yfinance`, `auto_adjust=True`), so
  dividends are reinvested. Prices are net of fund fees.
- **Annual return (CAGR):** (end value / start value)^(1/years) − 1.
- **Volatility:** standard deviation of daily returns × √252.
- **Sharpe ratio:** mean daily excess return (fund return − €STR) divided by its standard
  deviation, annualised by multiplying by √252. The risk-free rate is the realised €STR
  return, not a constant, because rates moved from about 0% to over 3% during the period.
- **Sortino ratio:** like Sharpe, but risk is measured only from negative excess returns.
- **Maximum drawdown:** the deepest fall from a previous peak, with the peak, trough and
  recovery dates. **Calmar ratio** = CAGR / |maximum drawdown|.
- **Correlations:** from weekly returns (Friday to Friday) to reduce day-to-day noise.

## Results

| Fund | Total return | CAGR | Volatility | Sharpe | Max drawdown | Recovered |
|---|---:|---:|---:|---:|---:|---|
| US (S&P 500) | 71.9% | 11.4% | 15.4% | **0.63** | −23.3% | 10/2025 |
| World (MSCI World) | 64.9% | 10.5% | 14.4% | 0.61 | −21.7% | 10/2025 |
| Europe (MSCI Europe) | 60.8% | 10.0% | 14.1% | 0.58 | −19.3% | 5/2023 |
| Emerging (MSCI EM IMI) | 38.7% | 6.8% | 17.6% | 0.33 | −21.3% | 7/2024 |
| € government bonds | −13.0% | −2.8% | 6.4% | −0.74 | −20.9% | not yet |

Period: 26 Nov 2021 to 26 Nov 2026. Risk-free rate (€STR): 2.2% a year. All figures are in
`tulokset/*.csv` and `tulokset/tuloste.txt`.

### 2022

| Fund | Return 2022 | Max drawdown 2022 |
|---|---:|---:|
| Europe | −9.1% | −19.3% |
| World | −13.6% | −16.8% |
| Emerging | −13.8% | −21.3% |
| US | −14.3% | −17.1% |
| € government bonds | **−18.3%** | −18.5% |

### Charts

![Risk vs. return](kuvat/en/2_riski_tuotto.png)
![Correlations](kuvat/en/3_korrelaatiot.png)
![Drawdowns](kuvat/en/4_arvonlasku.png)

## Conclusions

### 1. Which fund was best on a risk-adjusted basis?

By the Sharpe and Sortino ratios the best was the US (S&P 500: Sharpe 0.63, Sortino 0.88);
by the Calmar ratio it was Europe (0.52, US 0.49). The measures treat risk differently:
Sharpe measures day-to-day swings, Calmar the deepest fall. The US fund's maximum drawdown
(−23.3% in spring 2025) was the deepest in the comparison and Europe's (−19.3%) the
shallowest.

The differences (0.58–0.63) are small, though. A Sharpe ratio estimated from five years of
data is uncertain enough that the ranking should not be trusted too much. The ranking also
changes from year to year. The US returned the most in 2023 and 2024, but in
2025 Europe returned 20.5% and the US only 4.7%. Only emerging markets (Sharpe 0.33) and
government bonds (−0.74) were clearly behind the rest.

### 2. Why did government bonds fall in 2022?

At the start of the period euro area government bond yields were close to zero, and the
German 10-year yield was negative. Inflation picked up in 2022, and the ECB began raising
its policy rate in July 2022. The German 10-year yield rose from −0.4% in December 2021
to 2.1% in December 2022, about 2.5 percentage points. When yields rise, the prices of
existing bonds fall, and the longer their duration, the more they fall. The fund's
duration is about 7 years (6.8 years in October 2026), so the price
effect is roughly 7 × 2.5 pp ≈ −17%. The actual fall was −18.3%. With yields near zero
there was almost no interest income to cushion the fall.

The fund did not bottom until 28 Sep 2023, around the time the ECB stopped raising rates,
and it is still about 14% below its December 2021 peak. Over the whole period government
bonds returned −2.8% a year and the risk-free €STR +2.2%. Bonds therefore trailed cash by
about five percentage points a year and lost to it every year except 2023.

### 3. What does 2022 say about diversifying between stocks and bonds?

Diversifying between stocks and bonds rests on the assumption that bonds rise when stocks
fall. In 2022 both fell, and their correlation increased (MSCI World and government bonds:
0.23 over the whole period, 0.32 in 2022). A 60/40 portfolio (60% MSCI World, 40%
government bonds, rebalanced monthly) fell 15.3% in 2022, more than the equity fund alone
(−13.6%).

In spring 2025 MSCI World fell 21.7% between 19 Feb and 9 Apr 2025, but government bonds
fell only 0.4%. So bonds protected the portfolio when stocks were hit by a growth or
confidence shock, but not when the cause was inflation and rising rates,
because those weigh on both stocks and bonds. Over the whole period the 60/40 portfolio's
maximum drawdown was −15.8% (equities −21.7%) and its annual return 5.2% (equities 10.5%).
Portfolio risk is therefore worth assessing scenario by scenario, especially for an
inflation and interest rate shock, instead of relying on the average correlation alone.

### 4. Is it worth holding an S&P 500 fund alongside MSCI World?

Not for diversification. The correlation of weekly returns is 0.98 both over the whole
period and in 2022, because about 73% of MSCI World is US stocks. An S&P 500 fund only
increases the weight of the US and its largest technology companies in the portfolio. It
makes sense only as a deliberate US overweight, and even then the first decision is how
large the US weight in the portfolio should be.

Emerging markets, which are not part of MSCI World, added more diversification in this
period (correlation with MSCI World 0.68), as did Europe (0.76). Europe also did better
than the US in 2022 (−9.1% vs. −14.3%) and 2025 (20.5% vs. 4.7%).

### 5. What is this comparison useful for?

The comparison describes how asset classes and indices behave. It helps when deciding
which asset classes a portfolio holds and in what weights, or when choosing a benchmark
for a fund. It is not enough for choosing a specific fund. For that you also need to look
at fees, how closely the fund tracks its index, and how it has performed against the index
over several different periods.

*The 60/40 portfolio figures are in `tulokset/salkku_60_40.csv` and the spring 2025 returns
in `tulokset/maailman_suurin_lasku.csv`. The script calculates every fund figure.*

## Sources

- Fund prices: Yahoo Finance, downloaded with the `yfinance` library
- German 10-year yield (monthly averages): OECD, FRED series
  [IRLTLT01DEM156N](https://fred.stlouisfed.org/series/IRLTLT01DEM156N)
- The ECB's first rate hike on
  [21 Jul 2022](https://www.ecb.europa.eu/press/pr/date/2022/html/ecb.mp220721~53e5bdd317.en.html)
  and its last on
  [14 Sep 2023](https://www.ecb.europa.eu/press/pr/date/2023/html/ecb.mp230914~aab39f8c21.en.html)
- Bond fund duration (6.8 years): iShares Core € Govt Bond UCITS ETF,
  [fact sheet October 2026](https://www.ishares.com/gls-download/literature/fact-sheet/iega-ishares-core-govt-bond-ucits-etf-fund-fact-sheet-en-gb.pdf)
- US weight in MSCI World (72.85%):
  [MSCI World Index fact sheet](https://www.msci.com/documents/10199/255599/msci-world-index.pdf)

## Limitations

- Five years is one market cycle, and the start date is close to the low point for
  interest rates. This penalises the bond fund unusually heavily. A different start or end
  date could change the ranking.
- The Sharpe ratio assumes that volatility describes risk well. It ignores how deep the
  falls are and how skewed the return distribution is (which is why Sortino and Calmar
  are included).
- Past returns do not predict future returns.

## Running the analysis

You need Python 3.11 or newer.

Windows (PowerShell or Command Prompt):

```bash
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python analyysi.py
```

macOS (Terminal):

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python analyysi.py
```

The first run downloads prices from 26 Nov 2021 to 26 Nov 2026 from Yahoo Finance and
saves them to `data/hinnat_2021-11-26_2026-11-26.csv`, which is not under version control.
Later runs use this file, so the figures stay the same. Yahoo sometimes corrects historical
data after the fact. To get the latest data, delete the file and run the script again; the
figures can then change in the far decimal places. The period can be changed with the
`LOPPUPAIVA` constant in `analyysi.py`. It must start before 2022, because 2022 is
examined separately.

Tests: `.venv\Scripts\python test_analyysi.py` (macOS: `.venv/bin/python test_analyysi.py`).
