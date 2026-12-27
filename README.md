# Quant Challenge 2 · Can we trust these credit risk models?

A bank predicts the delinquency of three portfolios with macro variables. The goal here is not to build the best model, but to be the **examiner**: see if they predict well, if they make sense and what should change.

## Results

Average error (%) when predicting the next 8 quarters:

| Portfolio | Original (backtest) | Proposal (backtest) | Doing nothing (backtest) | Original (final test) | Proposal (final test) | Doing nothing (final test) |
|---|---|---|---|---|---|---|
| Mortgages | 76 | **14** | 21 | 48 | 7 | **4** |
| Business loans | 73 | 20 | **18** | 28 | **8** | 9 |
| Credit cards | **10** | 16 | 14 | 18 | **7** | 8 |

"Doing nothing" means leaving delinquency at its last value. The backtest covers 9 moments in the past, and the final test is the last 8 quarters.

![Data](figures/data.png)

## What I found

- **Mortgages:** the model compares levels that carry a trend. In 2020 it predicts a crisis that never happened, and in 2022 it even gives a negative delinquency.
- **Business loans:** unemployment explains very little. The fix cuts the error a lot, but it does not beat doing nothing: another variable is missing.
- **Credit cards, the most interesting case:** it is the best model in the backtest and it still should not be used. The sign of unemployment is the wrong way round, so in a crisis it would say that delinquency **goes down** (from 3.7% to 1.5%).

**The proposal:** model the changes instead of the levels (ARIMAX) and remove the unemployment data of COVID, when government aid broke the link between unemployment and delinquency. In calm times it does about as well as doing nothing. Its advantage is that it reacts in a sensible way when the economy gets worse.

## Structure

```
├── model_validation.ipynb           full analysis, already executed
├── data/us_delinquency_macro.csv    quarterly data, 1991 – 2026
└── figures/
```

## How to run it

```bash
pip install -r requirements.txt
jupyter notebook model_validation.ipynb
```

It takes less than a minute.

## Where it comes from

It is my own adaptation of a technical case from a recruitment process. The type of exercise is similar, but the data and the models under review are different, and the code was written again.

US data taken from FRED in December 2026:

| Column | Series | Source |
|---|---|---|
| `mortgages` | [DRSFRMACBS](https://fred.stlouisfed.org/series/DRSFRMACBS) | Federal Reserve |
| `business` | [DRBLACBS](https://fred.stlouisfed.org/series/DRBLACBS) | Federal Reserve |
| `cards` | [DRCCLACBS](https://fred.stlouisfed.org/series/DRCCLACBS) | Federal Reserve |
| `unemployment` (ages 15-64, rounded to 2 decimals) | [LRUN64TTUSQ156S](https://fred.stlouisfed.org/series/LRUN64TTUSQ156S) | OECD |
| `house_price_index` and `house_prices` (yearly change) | [USSTHPI](https://fred.stlouisfed.org/series/USSTHPI) | FHFA |
