# Quant Challenge 2 · Can we trust these credit risk models?

A bank predicts the delinquency of three portfolios with macro variables. The goal here is not to build the best model, but to be the **examiner**: see if they predict well, if they make sense and what should change.

## Results

Average error (%) when predicting the next 8 quarters, in **normal times**:

| Portfolio | Original | Proposal | Proposal without unemployment | Doing nothing |
|---|---|---|---|---|
| Mortgages | 61 | **10** | 11 | 23 |
| Business loans | 63 | 20 | **19** | 20 |
| Credit cards | **10** | 14 | 11 | 12 |

"Doing nothing" means leaving delinquency at its last value. It is the average of 6 moments in the past where the 8 quarters to predict do not touch COVID. The other 3 are apart, because there **no model that uses unemployment in a sensible way works** (the proposals fail by about 40%): the government aid could not be foreseen.

In the final test, with the last 8 quarters, the proposals fail by 7-8%, about the same as doing nothing (4-9%), and the originals by 18-48%. Without unemployment, the proposals fail by 1-7%.

![Data](figures/data.png)

## What I found

- **Mortgages:** the model compares levels that carry a trend. In 2020 it predicts a crisis that never happened, and in 2022 it even gives a negative delinquency.
- **Business loans:** unemployment explains very little. I tried how hard the banks make it to get credit: it had worked for 30 years (correlation of 0.68), and it stopped working in 2020.
- **Credit cards, the most interesting case:** it is the best model in the backtest and it still should not be used. It says that with more unemployment there is less delinquency. It is not absurd: when unemployment goes up, delinquency goes up, but when it is already high, people start to recover (from 2009 to 2012, delinquency went from 6.3% to 3.1% with unemployment still above 8%). The model only learns that second part, so in a crisis it would say that delinquency **goes down** (from 3.7% to 1.5%).

![Lending standards](figures/lending.png)

**The proposal:** model the changes instead of the levels (ARIMAX). It clearly wins in mortgages, and in the other two it is about as good as doing nothing. The improvement comes from using the changes, **not from unemployment**, which hardly helps to predict. I keep it because without it the model would say the same in a crisis as in a good year, and a bank needs it for that.

![Proposal and its interval](figures/oot.png)

**My own mistake:** in a first version I removed the COVID data from the whole series at once, and the backtest used information that nobody had at that moment. My proposal seemed to fail by 14% in mortgages and it was 21%. Now each forecast only uses what was known that day.

## Limitations

- The 6 moments share quarters, so they are not 6 independent tests, and I separated COVID after seeing the errors.
- The models get the real unemployment of the period they predict. In practice it would be a scenario, and the error would be different.
- The 90% intervals allow negative values, which are impossible, and they fall short in a crisis like COVID.
- The adverse scenario (5 points more of unemployment) is mine, not an official one.
- The data is the whole US banking system, with the figures of today, that may have been corrected since they were published.

## Structure

```
├── model_validation.ipynb           full analysis, already executed
├── data/us_delinquency_macro.csv    quarterly data, 1991 – 2026
├── download_data.py                 downloads the data from FRED
├── tests/                           checks that the backtest does not see the future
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
| `lending_standards` | [DRTSCILM](https://fred.stlouisfed.org/series/DRTSCILM) | Federal Reserve |
