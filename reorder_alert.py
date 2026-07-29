import csv

INPUT_FILE = "stock_data.csv"
OUTPUT_FILE = "restock_report.csv"


def load_stock(filename):
    """Read the CSV file and return a list of dictionaries, one per item."""
    items = []
    with open(filename, newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            items.append(row)
    return items


def check_item(item):
    """Look at one item's dictionary and decide if it needs restocking.
    Returns True/False. Handles missing or bad quantity/threshold values
    instead of crashing the whole script."""
    try:
        qty = int(item["quantity"])
        threshold = int(item["reorder_threshold"])
    except (ValueError, KeyError):
        # missing column, blank value, or non-numeric junk in the row
        print(f"Skipping {item.get('sku', 'unknown item')}: bad or missing quantity/threshold")
        return False

    # store back as real numbers so later code doesn't have to convert again
    item["quantity"] = qty
    item["reorder_threshold"] = threshold

    return qty <= threshold


def find_low_stock(items):
    """Loop through every item and collect the ones that need restocking."""
    low_stock = []
    for item in items:
        if check_item(item):
            low_stock.append(item)

    # most urgent first: lower quantity-to-threshold ratio = closer to running out
    low_stock.sort(key=lambda i: i["quantity"] / i["reorder_threshold"] if i["reorder_threshold"] else 0)
    return low_stock


def print_report(low_stock):
    """Print a plain, readable report a warehouse manager could glance at."""
    print("RESTOCK NEEDED REPORT")
    print("----")

    if not low_stock:
        print("Everything is stocked above threshold. No action needed today.")
        return

    for item in low_stock:
        status = "OUT OF STOCK" if item["quantity"] == 0 else "LOW STOCK"
        print(f"{item['sku']} - {item['name']} | qty: {item['quantity']} "
              f"| threshold: {item['reorder_threshold']} | {status}")


def save_report(low_stock, filename):
    """Write the flagged items out to a CSV so the report can be reused or emailed."""
    if not low_stock:
        return
    fieldnames = ["sku", "name", "quantity", "reorder_threshold", "supplier"]
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for item in low_stock:
            writer.writerow({key: item.get(key, "") for key in fieldnames})


def build_email(low_stock):
    """BONUS: format the report as a simulated email (subject + body) instead
    of just printing it. In a real system this body would get sent through
    smtplib or an email API - here we just print it to show the format."""
    subject = f"Restock Alert: {len(low_stock)} item(s) need attention"

    lines = [f"Hi team,", "", "The following items are at or below their reorder threshold:", ""]
    for item in low_stock:
        status = "OUT OF STOCK" if item["quantity"] == 0 else "low stock"
        lines.append(f"  - {item['name']} ({item['sku']}): {item['quantity']} left, "
                      f"reorder threshold is {item['reorder_threshold']} [{status}]")
    lines.append("")
    lines.append("Please arrange reorders with the relevant suppliers.")
    lines.append("")
    lines.append("- Automated Inventory System")

    body = "\n".join(lines)
    return subject, body


def main():
    items = load_stock(INPUT_FILE)

    if not items:
        print("No stock data found in file. Nothing to check.")
        return

    low_stock = find_low_stock(items)

    print_report(low_stock)
    save_report(low_stock, OUTPUT_FILE)

    if low_stock:
        print(f"\nReport saved to {OUTPUT_FILE}")

        # bonus: show what an automated email alert would look like
        subject, body = build_email(low_stock)
        print("\n--- SIMULATED EMAIL ALERT ---")
        print("Subject:", subject)
        print()
        print(body)


if __name__ == "__main__":
    main()
