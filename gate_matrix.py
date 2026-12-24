

import math                              # R11: import math (used for ceil)
import numpy as np                       # R8: NumPy
from file_handler import read_flights, read_gates

SIZES = ("S", "M", "L")                  # R6: tuple of fixed data
NUM_HOURS = 24                           # R9: global variable (used inside functions)
CANCEL_LIMIT = 180                       # minutes; delay above this = cancelled


# FUNCTIONS (R9: all have docstrings) 
def create_matrix(num_gates, num_hours=NUM_HOURS):
    """Return an empty gate x hour matrix of zeros (0 = free).
    num_hours has a default value (R9: default argument)."""
    matrix = np.zeros((num_gates, num_hours), dtype=int)   # R8: 2-D array
    return matrix


def flight_label(flight_list, cell_value):
    """Turn a number stored in the matrix back into the flight number text."""
    return flight_list[cell_value - 1]["flight_no"]


def find_gate_row(gate_list, gate_id):
    """Return the row number of a gate ID, or -1 if not found."""
    for row in range(len(gate_list)):
        if gate_list[row]["gate_id"] == gate_id:
            return row
    else:                                # R5: loop with else clause
        return -1


def stay_hours(arrival, departure, delay):
    """Return (first hour, last hour + 1) of a stay. A delay pushes the
    departure later by whole hours (90 min -> 2 hours)."""
    # math.ceil rounds UP: 90 / 60 = 1.5 -> 2 hours
    end = departure + math.ceil(delay / 60)                 # R3: arithmetic
    if end > NUM_HOURS:                  # R9: global NUM_HOURS read here
        end = NUM_HOURS
    return arrival, end


def fill_matrix(matrix, flight_list, gate_list):
    """Write every flight into its gate row for each hour it stays.
    Returns three lists: clashes, cancelled flights, remote-stand flights."""
    clashes = []
    cancelled = []
    remote = []

    for index in range(len(flight_list)):                   # R5: for loop
        flight = flight_list[index]
        if flight["delay_min"] > CANCEL_LIMIT:              # R4: decision rule
            cancelled.append(flight["flight_no"])
            continue                                        # R5: continue
        if flight.get("gate") is None:                      # R3: identity (is None)
            remote.append(flight["flight_no"])
            continue

        row = find_gate_row(gate_list, flight["gate"])
        start, end = stay_hours(flight["arrival_hour"], flight["departure_hour"],
                                flight["delay_min"])
        for hour in range(start, end):                      # R5: nested loop
            if matrix[row, hour] != 0:                      # slot already taken
                clashes.append((flight["flight_no"],
                                flight_label(flight_list, matrix[row, hour]),
                                gate_list[row]["gate_id"], hour))
            else:
                matrix[row, hour] = index + 1               # position + 1
    return clashes, cancelled, remote


def to_binary(matrix):
    """Return the 0/1 version: 1 wherever a flight is present."""
    return (matrix != 0).astype(int)


def gate_utilisation(binary):
    """Row sums: hours each gate is occupied (one number per gate)."""
    return binary.sum(axis=1)                               # R8: sum


def hourly_load(binary):
    """Column sums: number of gates occupied in each hour."""
    return binary.sum(axis=0)                               # R8: sum


def busiest_hour(binary):
    """Return (hour, gates_in_use) for the busiest hour of the day."""
    load = hourly_load(binary)
    hour = 0
    for h in range(len(load)):
        if load[h] > load[hour]:
            hour = h
    return hour, int(load[hour])


def total_hours(binary, *gate_rows):
    """Total occupied hours of the chosen gates (R9: *args).
    With no gates given, it adds up every gate."""
    util = gate_utilisation(binary)
    total = 0
    if len(gate_rows) == 0:
        return int(util.sum())
    for row in gate_rows:
        total += int(util[row])                             # R3: +=
    return total


def even_hour_load(binary):
    """Gates in use during even hours only. Uses bitwise AND to test even/odd."""
    load = hourly_load(binary)
    total = 0
    for hour in range(len(load)):
        if hour & 1 == 0:                # R3: bitwise & (even-hour check)
            total += int(load[hour])
    return total


def show_matrix_statistics(flight_list, gate_list):
    """Menu option entry point: build the matrix and print all statistics."""
    matrix = create_matrix(len(gate_list))
    clashes, cancelled, remote = fill_matrix(matrix, flight_list, gate_list)
    binary = to_binary(matrix)
    util = gate_utilisation(binary)
    load = hourly_load(binary)

    print("Shape of matrix:", matrix.shape)
    print("\nFlight codes used in the matrix:")
    for i in range(len(flight_list)):
        print(f"  {i + 1} = {flight_list[i]['flight_no']}")
    print("\nOccupancy matrix (flight codes, 0 = free):")
    print(matrix)
    print("\nBinary matrix (1 = occupied):")
    print(binary)

    print("\nGate utilisation (row sums):")
    for row in range(len(gate_list)):
        print(f"  {gate_list[row]['gate_id']:<4}: {util[row]:>2} hours occupied")

    print("\nGates in use per hour (column sums):")
    print(load)

    hour, count = busiest_hour(binary)
    print(f"\nBusiest hour: {hour:02d}:00 ({count} gates in use)")

    # R8: mean, max, min, sum and a slice on NumPy arrays
    print(f"Average gate utilisation : {util.mean():.2f} hours")
    print(f"Highest / lowest         : {util.max()} / {util.min()} hours")
    print(f"Total occupied hours     : {util.sum()}")
    afternoon = binary[:, 12:18]                            # R8: slice (12pm-6pm, all gates)
    print(f"Afternoon (12-18) occupied slots: {afternoon.sum()}")

    busiest_row = max(range(len(util)), key=lambda r: util[r])   # R11: lambda
    print(f"Busiest gate             : {gate_list[busiest_row]['gate_id']}")

    # R9: *args - add up any gates we choose (here the first two rows)
    print(f"Hours used by {gate_list[0]['gate_id']} + {gate_list[1]['gate_id']}  : "
          f"{total_hours(binary, 0, 1)}")
    # R3: bitwise & is used inside even_hour_load()
    print(f"Gate-hours in even hours : {even_hour_load(binary)}")

    # R8: a numeric CSV field (delay_min) turned into a NumPy array
    delay_list = []
    for f in flight_list:
        delay_list.append(f["delay_min"])
    delays = np.array(delay_list)
    print("\nDelays as a NumPy array :", delays)
    print(f"Average delay            : {delays.mean():.1f} min")
    print(f"Longest / shortest delay : {delays.max()} / {delays.min()} min")
    print(f"Total delay              : {delays.sum()} min")
    print("First 3 delays (slice)   :", delays[:3])

    # R7: a set keeps only unique values
    airlines = set()
    for f in flight_list:
        airlines.add(f["airline"])
    print("Airlines today (unique)  :", airlines)

    print("\nCancelled flights   :", cancelled)
    print("Sent to remote stand:", remote)
    print("Clashes found       :", clashes if clashes else "none")
    return matrix


if __name__ == "__main__":
    # Run alone: read the CSV files, allocate gates, then show statistics
    from allocation import allocate_gates
    flights = read_flights()
    gates = read_gates()
    allocate_gates(flights, gates)
    show_matrix_statistics(flights, gates)
