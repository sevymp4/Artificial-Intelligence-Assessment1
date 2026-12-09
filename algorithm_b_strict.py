# Algorithm B: strict rules (anything past its date is thrown away)
# CPU5006 rule-based AI. Written with help from Claude (Anthropic), see the AI declaration in the report.
# Run: python algorithm_b_strict.py restaurant_stock_dataset.csv

import csv
import sys
from datetime import date

TODAY = date(2026, 12, 1)   # fixed so the results are the same every run
USE_TODAY_DAYS = 1
USE_SOON_DAYS = 3

# column names in the csv file
COLUMNS = {"name": "ingredient", "amount": "quantity", "expiry": "expiry_date", "type": "date_type"}


def load_stock(path):
    stock = []
    with open(path, newline="", encoding="utf-8") as f:
        for row_number, row in enumerate(csv.DictReader(f), start=2):
            date_type = row[COLUMNS["type"]].strip().lower().replace("_", " ").replace("-", " ")
            if date_type not in ("use by", "best before"):
                raise ValueError(f"row {row_number}: date type must be use by or best before, got '{date_type}'")
            stock.append({
                "name": row[COLUMNS["name"]].strip(),
                "amount": int(float(row[COLUMNS["amount"]])),
                "expiry": date.fromisoformat(row[COLUMNS["expiry"]]),
                "type": date_type,
            })
    return stock


def days_left(item):
    return (item["expiry"] - TODAY).days


def decide(item):
    left = days_left(item)

    # the first rule that matches decides the action, so the order matters
    if left < 0:
        return "THROW AWAY", "B1: date passed"
    if left <= USE_TODAY_DAYS:
        return "USE TODAY", "B2: 1 day or less left"
    if left <= USE_SOON_DAYS:
        return "USE SOON", "B3: 3 days or less left"
    return "OK", "B4: plenty of time left"


def measure(stock):
    total_units = sum(item["amount"] for item in stock)
    result = {"items": len(stock), "units": total_units, "thrown_items": 0, "thrown_units": 0,
              "unsafe_kept": 0, "alerts": 0, "quality_checks": 0, "check_units": 0}
    for item in stock:
        action, _ = decide(item)
        if action == "THROW AWAY":
            result["thrown_items"] += 1
            result["thrown_units"] += item["amount"]
        if item["type"] == "use by" and days_left(item) < 0 and action != "THROW AWAY":
            result["unsafe_kept"] += 1
        if action in ("USE TODAY", "USE SOON"):
            result["alerts"] += 1
        if action == "CHECK QUALITY":
            result["quality_checks"] += 1
            result["check_units"] += item["amount"]
    result["waste_pct"] = 100 * result["thrown_units"] / total_units
    return result


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "restaurant_stock_dataset.csv"
    stock = load_stock(path)

    print(f"Algorithm B (strict rules), stock check for {TODAY}\n")
    print(f"{'Ingredient':<16}{'Type':<12}{'Units':>6}{'Days left':>11}   {'Action':<15}Rule")
    print("-" * 85)
    for item in sorted(stock, key=days_left):
        action, reason = decide(item)
        print(f"{item['name']:<16}{item['type']:<12}{item['amount']:>6}{days_left(item):>11}   {action:<15}{reason}")

    r = measure(stock)
    print(f"\nBatches: {r['items']}   Units: {r['units']}")
    print(f"Units thrown away:           {r['thrown_units']} ({r['waste_pct']:.1f}%)")
    print(f"Batches thrown away:         {r['thrown_items']}")
    print(f"Unsafe items kept:           {r['unsafe_kept']}")
    print(f"Early alerts:                {r['alerts']}")
    print(f"Batches sent for quality check: {r['quality_checks']} ({r['check_units']} units)")


if __name__ == "__main__":
    main()
