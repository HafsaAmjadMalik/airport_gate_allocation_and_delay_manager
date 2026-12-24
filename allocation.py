from gate_matrix import create_matrix, stay_hours
#Made this dictionary for aircraft's size so that we can compare them easily in further functions
SIZE_MAP = {'S': 1, 'M': 2, 'L': 3}
# CONDITION 1: Flight Status Check (On Time / Delayed / Cancelled)
def check_flight_status(flight):
    """Set and return the flight status from its delay."""
    # If delay exceeds 180 minutes (3 hours), the flight is cancelled
    if flight["delay_min"] > 180:
        flight["status"] = "Cancelled"
        return "Cancelled"
    # If delay is between 1 and 180 minutes, mark as delayed
    elif flight["delay_min"] > 0:
        flight["status"] = "Delayed"
        return "Delayed"
    # Otherwise, the flight is on time
    else:
        flight["status"] = "On Time"
        return "On Time"
# CONDITION 2: Gate Size Check 
def check_gate_size(gate, flight):
    """True if the gate can hold this aircraft size."""
    # Check if the gate's maximum capacity is greater than or equal to the aircraft size
    if SIZE_MAP[gate["max_size"]] >= SIZE_MAP[flight["size"]]:
        return True   # Fits: Gate can accommodate this aircraft
    else:
        return False  # Too Small: Gate cannot handle this aircraft

# CONDITION 3: Gate Availability Check (Free vs Clash)

def check_gate_availability(gate_index, start_hour, end_hour, occupancy_matrix):
    """True if the gate is free for every hour of the stay."""
    # Loop through all hours the flight will stay at the airport
    for hour in range(start_hour, end_hour):
        # 1 indicates the gate is already occupied during this hour
        if occupancy_matrix[gate_index][hour] == 1:
            return False  # Clash detected
    return True           # Free for the entire duration

# CONDITION 4: Main Decision Logic & Remote Stand Fallback
def assign_gate_with_conditions(flight, gates, occupancy_matrix):
    """Give one flight a gate that fits and is free, else the remote stand."""
    # Step 1: Evaluate flight status first
    status = check_flight_status(flight)
    if status == "Cancelled":
        flight["gate"] = None                       # None (Cancelled)
        return

    # Hours the flight stays (same rule as the matrix uses)
    start_hour, end_hour = stay_hours(flight["arrival_hour"],
                                      flight["departure_hour"],
                                      flight["delay_min"])

    # Step 2 & 3: Check every gate for size compatibility and time availability
    for g_index, gate in enumerate(gates):
        is_size_ok = check_gate_size(gate, flight)
        is_free = check_gate_availability(g_index, start_hour, end_hour, occupancy_matrix)

        # Allocate the gate only if BOTH conditions are satisfied
        if is_size_ok and is_free:
            for hour in range(start_hour, end_hour):
                occupancy_matrix[g_index][hour] = 1
            flight["gate"] = gate["gate_id"]
            return

    # Step 4: Fallback condition if no suitable or free gate is found
    flight["gate"] = None                           # Remote Stand


# NEW: run the decision logic for ALL flights
def allocate_gates(flight_list, gate_list):
    """Run assign_gate_with_conditions() for every flight.
    Gates are checked smallest first, so a small plane does not take a
    large gate that a large plane may need later."""
    sorted_gates = sorted(gate_list, key=lambda g: SIZE_MAP[g["max_size"]])
    occupancy_matrix = create_matrix(len(sorted_gates))     # 0 = free, 1 = busy
    for flight in flight_list:
        assign_gate_with_conditions(flight, sorted_gates, occupancy_matrix)
    return flight_list


def display_status(flight):
    """Status word for tables and graphs: On Time / Delayed / Remote Stand / Cancelled."""
    if flight["status"] != "Cancelled" and flight["gate"] is None:
        return "Remote Stand"
    return flight["status"]


def display_gate(flight):
    """Gate text for tables and files."""
    if flight["status"] == "Cancelled":
        return "None (Cancelled)"
    if flight["gate"] is None:
        return "Remote Stand"
    return flight["gate"]
