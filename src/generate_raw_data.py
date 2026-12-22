import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


# Configuration
random.seed(42)

NUM_FLIGHTS = 100
NUM_BOOKINGS = 10000

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

DATA_DIR.mkdir(parents=True, exist_ok=True)

NOW = datetime.now(timezone.utc).replace(
    tzinfo=None, microsecond=0
)

AIRPORTS = [
    "ATL", "JFK", "LAX", "ORD", "DFW",
    "MIA", "SFO", "DEN", "BOS", "AUS"
]

AIRCRAFT = {
    "Boeing 737-800": 162,
    "Boeing 737 MAX 8": 178,
    "Airbus A320": 150,
    "Airbus A321": 190,
    "Airbus A220-300": 130
}

CABIN_PRICES = {
    "ECONOMY": (100, 500),
    "BUSINESS": (500, 1500),
    "FIRST": (1500, 3000)
}


# Introduce inconsistent source formatting
def dirty_string(value):
    probability = random.random()

    if probability < 0.10:
        return value.lower()

    if probability < 0.20:
        return f" {value} "

    if probability < 0.25:
        return value.title()

    return value


# Standard timestamp format
def format_timestamp(value):
    return value.strftime("%Y-%m-%d %H:%M:%S")


# Generate flight records
def generate_flights():
    flights = []

    for i in range(1, NUM_FLIGHTS + 1):

        # Simulate an Atlanta hub-and-spoke network
        if random.random() < 0.70:
            origin = "ATL"
            destination = random.choice(
                [a for a in AIRPORTS if a != "ATL"]
            )
        else:
            origin = random.choice(
                [a for a in AIRPORTS if a != "ATL"]
            )
            destination = "ATL"

        departure = NOW + timedelta(
            days=random.randint(1, 30),
            hours=random.randint(0, 23),
            minutes=random.choice([0, 15, 30, 45])
        )

        arrival = departure + timedelta(
            minutes=random.randint(90, 330)
        )

        aircraft = random.choice(list(AIRCRAFT))

        status = random.choices(
            ["SCHEDULED", "CANCELLED"],
            weights=[97, 3],
            k=1
        )[0]

        flights.append({
            "FLT_ID": f"FLT{i:05d}",
            "FLT_NUM": f"BD{1000 + i}",
            "ORIGIN": dirty_string(origin),
            "DEST": dirty_string(destination),
            "DEP_TS": format_timestamp(departure),
            "ARR_TS": format_timestamp(arrival),
            "AIRCRAFT": dirty_string(aircraft),
            "SEAT_CAP": str(AIRCRAFT[aircraft]),
            "FLT_STATUS": dirty_string(status),
            "LOADED_AT": format_timestamp(NOW)
        })

    return flights


# Generate passenger booking records
def generate_bookings(flights):
    bookings = []

    # Limit generated bookings to available seat capacity
    available_slots = [
        flight
        for flight in flights
        for _ in range(int(flight["SEAT_CAP"]))
    ]

    selected_flights = random.sample(
        available_slots,
        NUM_BOOKINGS
    )

    for i, flight in enumerate(selected_flights, start=1):

        cabin = random.choices(
            ["ECONOMY", "BUSINESS", "FIRST"],
            weights=[75, 20, 5],
            k=1
        )[0]

        min_price, max_price = CABIN_PRICES[cabin]
        price = round(
            random.uniform(min_price, max_price), 2
        )

        booking_time = NOW - timedelta(
            days=random.randint(0, 90),
            minutes=random.randint(0, 1439)
        )

        if flight["FLT_STATUS"].strip().upper() == "CANCELLED":
            status = "CANCELLED"
        else:
            status = random.choices(
                ["CONFIRMED", "CANCELLED", "PENDING"],
                weights=[85, 10, 5],
                k=1
            )[0]

        channel = random.choices(
            ["WEB", "MOBILE", "TRAVEL_AGENT", "CALL_CENTER"],
            weights=[45, 35, 15, 5],
            k=1
        )[0]

        bookings.append({
            "BKG_ID": f"BKG{i:07d}",
            "FLT_ID": flight["FLT_ID"],
            "PAX_ID": f"PAX{random.randint(1, 8000):06d}",
            "BKG_TS": format_timestamp(booking_time),
            "CABIN": dirty_string(cabin),
            "TKT_PRICE": f"{price:.2f}",
            "BKG_STATUS": dirty_string(status),
            "CHANNEL": dirty_string(channel),
            "LOADED_AT": format_timestamp(NOW)
        })

    return bookings


# Write records to CSV
def write_csv(filename, records):
    output_path = DATA_DIR / filename

    with output_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"Created: {output_path}")
    print(f"Records: {len(records):,}")


def main():
    print("Generating BD Airlines raw datasets...")
    print("-" * 50)

    flights = generate_flights()
    bookings = generate_bookings(flights)

    write_csv("raw_flights.csv", flights)
    write_csv("raw_bookings.csv", bookings)

    print("-" * 50)
    print(f"Total flights: {len(flights):,}")
    print(f"Total bookings: {len(bookings):,}")
    print("Data generation completed successfully.")


if __name__ == "__main__":
    main()