# FixPoint 📱🔧

**Phone repair kiosk next to the college: screens, batteries and charging ports fixed while you are in class.**

One month of work (2026-10-24 … 2026-11-23): 41 repairs, 102,900 som of revenue, 87,000 som kept after refunds.

![chart](chart.png)

## Files

| File | What it is |
|---|---|
| `design.txt` | Data design: what one row means, columns, business question, secret problem |
| `data.csv` | 41 repairs, one row = one repair |
| `make_data.py` | Script that generated `data.csv` |
| `report.py` | Reads `data.csv`, makes the report, charts and alerts |
| `report.xlsx` | Summary by repair type (sheet *Summary*) and all rows (sheet *Data*) |
| `chart.png` | Money by repair type, refunds in red |
| `chart_weekday.png` | Bonus: money by day of the week |
| `alerts.txt` | Returned repairs, bad supplier week, very slow repairs |
| `check.txt` | Hand check of one Excel total |
| `prompts.txt` | Prompts used with Claude Code |

## How to run

```bash
pip install pandas openpyxl matplotlib
python report.py
```

`report.py` creates `report.xlsx`, `chart.png`, `chart_weekday.png` and `alerts.txt`.
To make new data, run `python make_data.py` first.

## Bonus: best day of the week

![weekday chart](chart_weekday.png)

## Investor update

1. **What works:** People break their screens a lot, and this is where my money is. In one month screens gave me 47,500 som after refunds, almost two times more than batteries (26,200 som).
2. **What doesn't work:** I wanted to save money and bought cheap screens from a new seller for one week (9–15 Nov). Bad idea: 4 out of 4 phones came back and I gave back 15,900 som.
3. **Next month:** No more cheap screens, I go back to my old seller even if it costs more. Friday is my best day (24,100 som), so on Fridays I will work until the evening.
4. **Working with AI:** When I ran `report.py` the first time, the terminal showed a pandas warning that `dt.weekday` is old and will be removed. The code still worked, but I asked Claude to change it to `dt.day_of_week` so there are no warnings.
