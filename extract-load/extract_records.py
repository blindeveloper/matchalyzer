import requests
import csv

BASE_URL = "https://europe-west3-recap-dev-347108.cloudfunctions.net/analytics-challenge-api/invoices"
INVOICES_OUTPUT_FILE = "./extract-load/data/invoices.csv"

def fetch_page(page: int):
    url = f"{BASE_URL}?page={page}"
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    return r.json()

def fetch_and_store():
    # Step 1: Fetch metadata from page=0
    meta = fetch_page(0)
    total_pages = meta.get("total_pages", 0)

    print(f"Total pages: {total_pages}")

    all_rows = []

    # Step 2: Fetch real data starting from page 1
    for page in range(1, total_pages + 1):
        print(f"Fetching page {page}/{total_pages}...")
        data = fetch_page(page)
        rows = data.get("data", [])
        all_rows.extend(rows)

    print(f"Fetched {len(all_rows)} invoices total.")

    # Step 3: Save CSV
    if not all_rows:
        print("No invoice data returned.")
        return

    fieldnames = all_rows[0].keys()
    with open(INVOICES_OUTPUT_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Saved invoices to {INVOICES_OUTPUT_FILE}")

def main():
    fetch_and_store()
if __name__ == "__main__":
    main()