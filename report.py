"""FixPoint monthly report.

Reads data.csv and saves:
  report.xlsx      - summary by repair type (+ raw data on a second sheet)
  chart.png        - money by repair type, returns shown in red
  chart_weekday.png - money by day of the week (bonus chart)
  alerts.txt       - returned repairs (secret problem) and very slow repairs
"""
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl.styles import Font, PatternFill, Alignment

SLOW_HOURS = 3.0        # a repair this long blocks the kiosk for half a day
WEEK_RETURN_LIMIT = 0.3  # more than 30% of screens returned in a week = supplier problem

df = pd.read_csv("data.csv", parse_dates=["date"])
df["refunded_som"] = df["price_som"].where(df["returned"] == "yes", 0)

# ---------- Task 3: summary table ----------
summary = (
    df.groupby("problem")
    .agg(
        repairs=("price_som", "size"),
        returned=("returned", lambda s: (s == "yes").sum()),
        revenue_som=("price_som", "sum"),
        refunded_som=("refunded_som", "sum"),
        hours=("hours", "sum"),
    )
    .reset_index()
)
summary["net_revenue_som"] = summary["revenue_som"] - summary["refunded_som"]
summary = summary.sort_values("net_revenue_som", ascending=False).reset_index(drop=True)

total = {
    "problem": "TOTAL",
    "repairs": summary["repairs"].sum(),
    "returned": summary["returned"].sum(),
    "revenue_som": summary["revenue_som"].sum(),
    "refunded_som": summary["refunded_som"].sum(),
    "hours": summary["hours"].sum(),
    "net_revenue_som": summary["net_revenue_som"].sum(),
}
summary_out = pd.concat([summary, pd.DataFrame([total])], ignore_index=True)
summary_out = summary_out[
    ["problem", "repairs", "returned", "revenue_som", "refunded_som", "net_revenue_som", "hours"]
]
summary_out.columns = [
    "Repair type", "Repairs", "Returned", "Revenue (som)",
    "Refunded (som)", "Net revenue (som)", "Hours worked",
]

raw = df.copy()
raw["date"] = raw["date"].dt.strftime("%Y-%m-%d")

with pd.ExcelWriter("report.xlsx", engine="openpyxl") as xw:
    summary_out.to_excel(xw, sheet_name="Summary", index=False)
    raw.to_excel(xw, sheet_name="Data", index=False)

    header_fill = PatternFill("solid", fgColor="1F4E78")
    for ws in xw.book.worksheets:
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        for col in ws.columns:
            width = max(len(str(c.value)) for c in col) + 2
            ws.column_dimensions[col[0].column_letter].width = width
            for c in col[1:]:
                if isinstance(c.value, (int, float)) and "som" in str(col[0].value):
                    c.number_format = "#,##0"
    ws = xw.book["Summary"]
    for cell in ws[ws.max_row]:  # TOTAL row in bold
        cell.font = Font(bold=True)

# ---------- Task 4: chart with a conclusion in the title ----------
best, second = summary.iloc[0], summary.iloc[1]
ratio = best["net_revenue_som"] / second["net_revenue_som"]
lost_share = best["refunded_som"] / best["revenue_som"]

fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(summary["problem"], summary["net_revenue_som"], color="#2E7D32", label="Kept (net revenue)")
ax.bar(summary["problem"], summary["refunded_som"], bottom=summary["net_revenue_som"],
       color="#C62828", label="Refunded (returned repairs)")
for i, row in summary.iterrows():
    ax.text(i, row["net_revenue_som"] / 2, f"{row['net_revenue_som']:,.0f}",
            ha="center", va="center", color="white", fontweight="bold")
    if row["refunded_som"] > 0:
        ax.text(i, row["revenue_som"] + 800, f"-{row['refunded_som']:,.0f} refunded",
                ha="center", color="#C62828", fontweight="bold")
ax.set_title(
    f"{best['problem'].capitalize()} repairs earn {ratio:.1f}x more than {second['problem']},\n"
    f"but {lost_share:.0%} of {best['problem']} money was refunded",
    fontsize=13, fontweight="bold",
)
ax.set_ylabel("Money, som")
ax.set_xlabel("Repair type")
ax.set_ylim(0, summary["revenue_som"].max() * 1.15)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.legend(loc="upper right")
fig.tight_layout()
fig.savefig("chart.png", dpi=120)
plt.close(fig)

# ---------- Bonus: second chart, money by day of the week ----------
days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
df["weekday"] = df["date"].dt.day_name()
by_day = (df["price_som"] - df["refunded_som"]).groupby(df["weekday"]).sum().reindex(days, fill_value=0)
top_day = by_day.idxmax()

fig, ax = plt.subplots(figsize=(8, 4.5))
colors = ["#1F4E78" if d == top_day else "#9DB4CC" for d in days]
ax.bar([d[:3] for d in days], by_day.values, color=colors)
for i, v in enumerate(by_day.values):
    ax.text(i, v + 300, f"{v:,.0f}", ha="center")
ax.set_title(f"{top_day} is the best day: {by_day.max():,.0f} som net (closed on Sundays)",
             fontsize=13, fontweight="bold")
ax.set_ylabel("Net revenue, som")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
fig.tight_layout()
fig.savefig("chart_weekday.png", dpi=120)
plt.close(fig)

# ---------- Task 5: alerts ----------
alerts = []

# Problem 1 (secret problem): returned repairs, and weeks where many screens came back
for _, r in df[df["returned"] == "yes"].iterrows():
    alerts.append(
        f"ALERT: {r['date']:%Y-%m-%d} {r['phone_brand']} {r['problem']} repair returned, "
        f"{r['price_som']} som refunded"
    )

screens = df[df["problem"] == "screen"].copy()
screens["week_start"] = screens["date"] - pd.to_timedelta(screens["date"].dt.day_of_week, unit="D")
weekly = screens.groupby("week_start")["returned"].agg(
    total="size", back=lambda s: (s == "yes").sum()
)
for week_start, w in weekly.iterrows():
    if w["back"] / w["total"] > WEEK_RETURN_LIMIT:
        week_end = week_start + pd.Timedelta(days=6)
        alerts.append(
            f"ALERT: week {week_start:%Y-%m-%d}..{week_end:%Y-%m-%d} - {w['back']} of {w['total']} "
            f"screen repairs returned. Check the screen supplier!"
        )

# Problem 2 (bonus): very slow repairs
for _, r in df[df["hours"] >= SLOW_HOURS].iterrows():
    alerts.append(
        f"SLOW: {r['date']:%Y-%m-%d} {r['phone_brand']} {r['problem']} repair took {r['hours']} hours"
    )

with open("alerts.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(alerts) + "\n")

print(summary_out.to_string(index=False))
print()
print("\n".join(alerts))
print("\nSaved: report.xlsx, chart.png, chart_weekday.png, alerts.txt")
