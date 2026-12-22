import csv
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

EXPECTED_FLIGHTS = 100
EXPECTED_BOOKINGS = 10000


def read_csv(filename):
    with (DATA_DIR / filename).open(
        encoding="utf-8", newline=""
    ) as file:
        return list(csv.DictReader(file))


def normalize(value):
    return value.strip().upper()


def parse_timestamp(value):
    return datetime.strptime(value, TIMESTAMP_FORMAT)


def count_duplicates(records, column):
    counts = Counter(row[column] for row in records)
    return sum(count - 1 for count in counts.values())


def count_missing_values(records):
    return sum(
        1
        for row in records
        for value in row.values()
        if value is None or not value.strip()
    )


def print_distribution(title, counts):
    print(f"\n{title}")
    print("-" * 50)

    total = sum(counts.values())

    for name, count in counts.most_common():
        percentage = count / total * 100
        print(f"{name:<30} {count:>6,} ({percentage:>6.2f}%)")


def main():
    flights = read_csv("raw_flights.csv")
    bookings = read_csv("raw_bookings.csv")

    flight_lookup = {
        row["FLT_ID"]: row for row in flights
    }

    bookings_per_flight = Counter(
        row["FLT_ID"] for row in bookings
    )

    confirmed_bookings = [
        row for row in bookings
        if normalize(row["BKG_STATUS"]) == "CONFIRMED"
    ]

    # Record counts
    flight_count = len(flights)
    booking_count = len(bookings)

    # Uniqueness
    duplicate_flights = count_duplicates(
        flights, "FLT_ID"
    )

    duplicate_bookings = count_duplicates(
        bookings, "BKG_ID"
    )

    # Referential integrity
    orphan_bookings = sum(
        row["FLT_ID"] not in flight_lookup
        for row in bookings
    )

    # Capacity validation
    overbooked_flights = sum(
        bookings_per_flight[row["FLT_ID"]]
        > int(row["SEAT_CAP"])
        for row in flights
    )

    # Temporal integrity
    invalid_arrivals = sum(
        parse_timestamp(row["ARR_TS"])
        <= parse_timestamp(row["DEP_TS"])
        for row in flights
    )

    late_bookings = sum(
        parse_timestamp(row["BKG_TS"])
        > parse_timestamp(
            flight_lookup[row["FLT_ID"]]["DEP_TS"]
        )
        for row in bookings
        if row["FLT_ID"] in flight_lookup
    )

    # Completeness
    missing_values = (
        count_missing_values(flights)
        + count_missing_values(bookings)
    )

    # Ticket price validation
    invalid_prices = sum(
        Decimal(row["TKT_PRICE"]) <= 0
        for row in bookings
    )

    # Route validation
    invalid_routes = sum(
        normalize(row["ORIGIN"]) == normalize(row["DEST"])
        for row in flights
    )

    # Cancelled flight validation
    invalid_cancelled_bookings = sum(
        normalize(
            flight_lookup[row["FLT_ID"]]["FLT_STATUS"]
        ) == "CANCELLED"
        and normalize(row["BKG_STATUS"]) != "CANCELLED"
        for row in bookings
        if row["FLT_ID"] in flight_lookup
    )

    # Freshness validation
    latest_loaded_at = max(
        parse_timestamp(row["LOADED_AT"])
        for row in bookings
    )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    freshness_hours = (
        now - latest_loaded_at
    ).total_seconds() / 3600

    # Validation results
    checks = [
        ("Flight record count", flight_count, EXPECTED_FLIGHTS),
        ("Booking record count", booking_count, EXPECTED_BOOKINGS),
        ("Duplicate flight IDs", duplicate_flights, 0),
        ("Duplicate booking IDs", duplicate_bookings, 0),
        ("Orphan bookings", orphan_bookings, 0),
        ("Overbooked flights", overbooked_flights, 0),
        ("Invalid arrival timestamps", invalid_arrivals, 0),
        ("Bookings after departure", late_bookings, 0),
        ("Missing values", missing_values, 0),
        ("Invalid ticket prices", invalid_prices, 0),
        ("Invalid routes", invalid_routes, 0),
        (
            "Invalid cancelled flight bookings",
            invalid_cancelled_bookings,
            0
        )
    ]

    passed = 0

    print("=" * 75)
    print("BD AIRLINES - RAW DATA VALIDATION")
    print("=" * 75)

    for name, actual, expected in checks:
        success = actual == expected
        status = "PASS" if success else "FAIL"

        passed += int(success)

        print(
            f"{name:<36} "
            f"Actual: {actual:>6,} "
            f"Expected: {expected:>6,} "
            f"[{status}]"
        )

    freshness_passed = 0 <= freshness_hours < 24
    passed += int(freshness_passed)

    freshness_status = (
        "PASS" if freshness_passed else "FAIL"
    )

    print(
        f"{'Booking data freshness':<36} "
        f"{freshness_hours:.2f} hours "
        f"[{freshness_status}]"
    )

    total_checks = len(checks) + 1

    print("-" * 75)
    print(f"Validation checks passed: {passed}/{total_checks}")

    # Descriptive statistics
    print_distribution(
        "Flights by aircraft",
        Counter(
            normalize(row["AIRCRAFT"])
            for row in flights
        )
    )

    print_distribution(
        "Flights by route",
        Counter(
            f"{normalize(row['ORIGIN'])} - "
            f"{normalize(row['DEST'])}"
            for row in flights
        )
    )

    print_distribution(
        "Flights by status",
        Counter(
            normalize(row["FLT_STATUS"])
            for row in flights
        )
    )

    print_distribution(
        "Bookings by cabin",
        Counter(
            normalize(row["CABIN"])
            for row in bookings
        )
    )

    print_distribution(
        "Bookings by status",
        Counter(
            normalize(row["BKG_STATUS"])
            for row in bookings
        )
    )

    print_distribution(
        "Bookings by sales channel",
        Counter(
            normalize(row["CHANNEL"])
            for row in bookings
        )
    )

    # Capacity statistics
    total_capacity = sum(
        int(row["SEAT_CAP"]) for row in flights
    )

    scheduled_capacity = sum(
        int(row["SEAT_CAP"])
        for row in flights
        if normalize(row["FLT_STATUS"]) == "SCHEDULED"
    )

    occupancy = (
        len(confirmed_bookings) / scheduled_capacity * 100
        if scheduled_capacity else 0
    )

    print("\nCapacity statistics")
    print("-" * 50)
    print(f"Total aircraft capacity: {total_capacity:,}")
    print(f"Scheduled seat capacity: {scheduled_capacity:,}")
    print(f"Confirmed bookings: {len(confirmed_bookings):,}")
    print(f"Confirmed booking occupancy: {occupancy:.2f}%")

    # Confirmed ticket value
    print("\nConfirmed ticket value by cabin")
    print("-" * 50)

    total_ticket_value = Decimal("0")

    for cabin in ["ECONOMY", "BUSINESS", "FIRST"]:
        cabin_value = sum(
            (
                Decimal(row["TKT_PRICE"])
                for row in confirmed_bookings
                if normalize(row["CABIN"]) == cabin
            ),
            Decimal("0")
        )

        total_ticket_value += cabin_value

        print(f"{cabin:<20} ${cabin_value:>15,.2f}")

    print(f"{'TOTAL':<20} ${total_ticket_value:>15,.2f}")

    # Formatting inconsistencies
    flight_columns = [
        "ORIGIN", "DEST", "AIRCRAFT", "FLT_STATUS"
    ]

    booking_columns = [
        "CABIN", "BKG_STATUS", "CHANNEL"
    ]

    print("\nString formatting inconsistencies")
    print("-" * 50)

    for column in flight_columns:
        count = sum(
            row[column] != normalize(row[column])
            for row in flights
        )
        print(f"{column:<25} {count:>6,}")

    for column in booking_columns:
        count = sum(
            row[column] != normalize(row[column])
            for row in bookings
        )
        print(f"{column:<25} {count:>6,}")

    print("\n" + "=" * 75)

    if passed == total_checks:
        print("ALL VALIDATION CHECKS PASSED")
        return 0

    print("ONE OR MORE VALIDATION CHECKS FAILED")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())