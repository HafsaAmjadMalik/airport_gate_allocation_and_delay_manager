import csv
import os
VALID_SIZES = ("S", "M", "L")        

FLIGHT_COLUMNS = ["flight_no", "airline", "aircraft_id", "size",
                  "arrival_hour", "departure_hour", "delay_min"]


def read_flights(filename="flights.csv"):
    """Read flights.csv and return a list of flight dictionaries.
    Bad rows and duplicate flight numbers are skipped, not crashed on."""
    flights = []
    seen_ids = set()                 # R7: set remembers flight numbers already loaded
    line_no = 1                      

    try:
        with open(filename, "r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                line_no += 1

                # R15: empty text check
                if row["flight_no"] is None or row["flight_no"].strip() == "":
                    print(f"  Line {line_no} skipped: flight number is empty")
                    continue

                # R15: letters for numbers -> int() fails -> ValueError
                try:
                    row["arrival_hour"] = int(row["arrival_hour"])
                    row["departure_hour"] = int(row["departure_hour"])
                    row["delay_min"] = int(row["delay_min"])
                except (ValueError, TypeError):
                    print(f"  Line {line_no} skipped: hours/delay must be whole numbers")
                    continue

                # R15: negative or impossible values
                if row["arrival_hour"] < 0 or row["arrival_hour"] > 23:
                    print(f"  Line {line_no} skipped: arrival hour must be 0-23")
                    continue
                if row["departure_hour"] <= row["arrival_hour"] or row["departure_hour"] > 23:
                    print(f"  Line {line_no} skipped: departure must be after arrival (max 23)")
                    continue
                if row["delay_min"] < 0:
                    print(f"  Line {line_no} skipped: delay cannot be negative")
                    continue
                if row["size"] not in VALID_SIZES:          # R3: membership (in)
                    print(f"  Line {line_no} skipped: size must be S, M or L")
                    continue

                # R7: block duplicate flight IDs using the set
                if row["flight_no"] in seen_ids:
                    print(f"  Line {line_no} skipped: {row['flight_no']} is a duplicate")
                    continue
                seen_ids.add(row["flight_no"])

                flights.append(row)
    except FileNotFoundError:
        print("Error:", filename, "not found!")
    except KeyError:
        print("Error:", filename, "incorrect columns!")
    return flights


def read_gates(filename="gates.csv"):
    """Read gates.csv and return a list of gate dictionaries."""
    gates = []
    seen_ids = set()                 # R7: no two gates with the same ID
    try:
        with open(filename, "r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["max_size"] not in VALID_SIZES:
                    print(f"  Gate {row['gate_id']} skipped: size must be S, M or L")
                    continue
                if row["gate_id"] in seen_ids:
                    print(f"  Gate {row['gate_id']} skipped: duplicate ID")
                    continue
                seen_ids.add(row["gate_id"])
                gates.append(row)
    except FileNotFoundError:
        print("Error:", filename, "not found!")
    except KeyError:
        print("Error:", filename, " has incorrect columns!")
    return gates


def save_flights(flight_list, filename="flights.csv"):
    """Write all flights back to the CSV file (used after adding a flight)."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(FLIGHT_COLUMNS)                  # heading row
            for f in flight_list:
                writer.writerow([f["flight_no"], f["airline"], f["aircraft_id"],
                                 f["size"], f["arrival_hour"], f["departure_hour"],
                                 f["delay_min"]])
        print("Flights saved to", filename)
    except PermissionError:
        print("Error: file is open in another program (close Excel and try again).")


def save_allocation(results, filename="allocation.csv"):
    """Save the final result (flight, gate, status) to a CSV file."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["flight_no", "gate", "status"])
            writer.writeheader()                             # heading row
            for r in results:
                writer.writerow(r)
        print("Result saved successfully! :", filename)
    except PermissionError:
        print("Error: file is open in another program (close Excel and try again).")


def delete_file(filename):
    """Delete a file, but only after checking that it exists (R14)."""
    if os.path.exists(filename):
        os.remove(filename)
        print(filename, "deleted.")
        return True
    else:
        print(filename, "does not exist.")
        return False

if __name__ == "__main__":
    flights = read_flights()
    gates = read_gates()
    print("Total flights:", len(flights))
    print("Total gates:", len(gates))
