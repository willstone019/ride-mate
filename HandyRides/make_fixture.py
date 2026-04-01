import csv
import json
import random
from datetime import time

INPUT_CSV = "results2019.csv"
OUTPUT_JSON = "new_riders.json"   # put this into rides/fixtures/ if you want loaddata to find it

# Boston Marathon 2019 race day was 2019-04-15, so "arrive the night before" => 2019-04-14
ARRIVAL_DATE = "2019-04-14"

DEST_CITY = "Boston"
DEST_STATE = "MA"

# Reproducible randomness (change seed if you want different random times/seats)
random.seed(401)

def parse_first_name(row):
    """
    Your CSV shows first_name is NULL, so we parse from 'name' or 'display_name'.
    Common formats:
      - "Fauble, Scott" -> "Scott"
      - "Payne, Ben" -> "Ben"
      - "Mesfun Teklebrhan, Daniel" -> "Daniel"
      - "Overall, Scott" -> "Scott"
    """
    name = (row.get("name") or row.get("display_name") or "").strip()
    if not name:
        return "Unknown"

    if "," in name:
        # "Last, First ..."
        parts = name.split(",", 1)
        first_part = parts[1].strip() if len(parts) > 1 else ""
        # first name = first token after comma
        return first_part.split()[0] if first_part else "Unknown"

    # fallback: first token of the string
    return name.split()[0]

def clean_city(row):
    city = (row.get("city") or "").strip()
    return city if city else "Unknown"

def clean_state(row):
    # State might have extra spaces in your file (e.g. "AZ ")
    return (row.get("state") or "").strip()

def random_arrival_time_str():
    """
    Night before arrival time: random between 16:00 and 23:30.
    Returns "HH:MM".
    """
    hour = random.randint(16, 23)
    minute = random.choice([0, 10, 15, 20, 30, 40, 45, 50])
    # avoid weird 23:50 if you want; but it's fine. We'll keep it.
    return f"{hour:02d}:{minute:02d}"

def random_taking_passengers_and_seats():
    """
    Most people might be willing to take passengers.
    - 70% taking_passengers=True
    - seats_available: if taking, 1-4 (weighted toward 1-2)
      else 0
    """
    taking = (random.random() < 0.70)
    if not taking:
        return False, 0

    # weighted seats: more 1-2 than 3-4
    seats = random.choices([1, 2, 3, 4], weights=[45, 35, 15, 5], k=1)[0]
    return True, seats

def is_us_resident(row):
    """
    Your CSV uses 'United' for US in country_residence.
    We’ll treat any value starting with 'United' as US (handles stray spaces).
    """
    cr = (row.get("country_residence") or "").strip()
    return cr.lower().startswith("united")

def main():
    fixtures = []
    pk = 1

    with open(INPUT_CSV, "r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=",")  # change delimiter if your CSV is tab-separated
        # If your file is actually tab-separated, use: csv.DictReader(f, delimiter="\t")

        for row in reader:
            if not is_us_resident(row):
                continue

            # cut down to top 500 (first 500 US-resident rows encountered)
            if pk > 500:
                break

            first_name = parse_first_name(row)
            orig_city = clean_city(row)

            taking_passengers, seats_available = random_taking_passengers_and_seats()

            fixtures.append({
                "model": "rides.person",
                "pk": pk,
                "fields": {
                    "first_name": first_name,
                    "origination": orig_city,
                    "destination_city": DEST_CITY,
                    "destination_state": DEST_STATE,
                    "date": ARRIVAL_DATE,
                    "time": random_arrival_time_str(),
                    "taking_passengers": taking_passengers,
                    "seats_available": seats_available
                }
            })
            pk += 1

    # Write JSON fixture
    with open(OUTPUT_JSON, "w", encoding="utf-8") as out:
        json.dump(fixtures, out, indent=2)

    print(f"Wrote {len(fixtures)} records to {OUTPUT_JSON}")

if __name__ == "__main__":
    main()
