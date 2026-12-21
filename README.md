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

1. **What works:** Screen repairs are my best product. They brought 47,500 som net, that is more than half of all the money I kept (87,000 som), and 1.8 times more than battery repairs.
2. **What doesn't work:** In the week of 9–15 November I used a new cheap screen supplier, and all 4 screen repairs from that week came back broken. I refunded 15,900 som, which is 25% of all screen money.
3. **Next month:** I go back to my old screen supplier and test every new screen for one hour before I give the phone back. I also stay open longer on Fridays, my best day (24,100 som).
4. **Working with AI:** Claude Code's first `report.py` used `dt.weekday`, and when I ran it pandas printed a warning that this is deprecated. I saw it in the terminal and asked to change it to `dt.day_of_week`.
