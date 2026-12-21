"""Generates data.csv for FixPoint: one month of phone repairs.

Run once:  python make_data.py
The random seed is fixed, so the file is the same every time.
"""
import csv
import random
from datetime import date, timedelta

random.seed(2026)

START = date(2026, 10, 24)
END = date(2026, 11, 23)
BAD_WEEK_START = date(2026, 11, 9)   # cheap screen supplier
BAD_WEEK_END = date(2026, 11, 15)

BRANDS = ["Samsung", "Xiaomi", "iPhone", "Honor"]
BRAND_WEIGHTS = [35, 30, 20, 15]

PROBLEMS = ["screen", "battery", "charging"]
PROBLEM_WEIGHTS = [45, 30, 25]

# price ranges in som, by problem and brand
PRICES = {
    "screen":   {"iPhone": (7000, 9500), "Samsung": (4500, 7000), "Xiaomi": (3000, 4500), "Honor": (3000, 4000)},
    "battery":  {"iPhone": (2500, 3500), "Samsung": (1800, 2500), "Xiaomi": (1500, 2000), "Honor": (1500, 2000)},
    "charging": {"iPhone": (1200, 1500), "Samsung": (900, 1300), "Xiaomi": (800, 1200), "Honor": (800, 1100)},
}
HOURS = {"screen": (1.0, 3.0), "battery": (0.5, 1.0), "charging": (0.5, 1.5)}


def price_for(problem, brand):
    low, high = PRICES[problem][brand]
    return random.randrange(low, high + 1, 100)


def hours_for(problem):
    low, high = HOURS[problem]
    return round(random.uniform(low, high) * 2) / 2  # step of 0.5 h


rows = []
day = START
while day <= END:
    if day.weekday() != 6:  # closed on Sundays
        # Saturdays are busier (students are free)
        n = random.choice([1, 2, 2, 3]) if day.weekday() == 5 else random.choice([1, 1, 2])
        for _ in range(n):
            brand = random.choices(BRANDS, BRAND_WEIGHTS)[0]
            problem = random.choices(PROBLEMS, PROBLEM_WEIGHTS)[0]
            in_bad_week = BAD_WEEK_START <= day <= BAD_WEEK_END
            if problem == "screen" and in_bad_week:
                returned = "yes" if random.random() < 0.8 else "no"
            else:
                returned = "yes" if random.random() < 0.03 else "no"
            rows.append([day.isoformat(), brand, problem, price_for(problem, brand), hours_for(problem), returned])
    day += timedelta(days=1)

with open("data.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "phone_brand", "problem", "price_som", "hours", "returned"])
    w.writerows(rows)

print(f"data.csv: {len(rows)} rows")
