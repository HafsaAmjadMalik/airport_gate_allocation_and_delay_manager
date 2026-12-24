

class Flight:
    """One flight, made from one row (dictionary) of flights.csv."""

    def __init__(self, record):
        """Copy the values from the dictionary into the object (self)."""
        self.flight_no = record["flight_no"]
        self.airline = record["airline"]
        self.size = record["size"]
        self.arrival_hour = record["arrival_hour"]
        self.departure_hour = record["departure_hour"]
        self.delay_min = record["delay_min"]
        self.gate = record.get("gate")           # None if no gate

    def __str__(self):
        """What print(flight) shows."""
        gate = self.gate if self.gate is not None else "-"     # ternary if
        return (f"Flight {self.flight_no} ({self.airline}) | size {self.size} | "
                f"{self.arrival_hour}:00 - {self.departure_hour}:00 | gate {gate}")

    def delay_hours(self):
        """Return the delay in hours as a float (90 min -> 1.5)."""
        return self.delay_min / 60

    def is_cancelled(self):
        """Return True or False (a bool): is the delay above 180 minutes?"""
        return self.delay_min > 180


class Gate:
    """One gate, made from one row of gates.csv."""

    def __init__(self, record):
        """Copy gate values into the object."""
        self.gate_id = record["gate_id"]
        self.max_size = record["max_size"]
        self.terminal = record["terminal"]

    def __str__(self):
        """What print(gate) shows."""
        return f"Gate {self.gate_id} | max size {self.max_size} | terminal {self.terminal}"


class Airport:
    """The airport holds a list of Flight objects and a list of Gate objects."""

    def __init__(self, name, flight_records, gate_records):
        """Create objects from the records (dictionaries)."""
        self.name = name
        self.flights = []
        for record in flight_records:
            self.flights.append(Flight(record))
        self.gates = []
        for record in gate_records:
            self.gates.append(Gate(record))
    def __str__(self):
        """What print(airport) shows."""
        return f"{self.name}: {len(self.flights)} flights, {len(self.gates)} gates"

    def cancelled_flights(self):
        """Return a list of flight numbers that are cancelled."""
        result = []
        for f in self.flights:
            if f.is_cancelled():
                result.append(f.flight_no)
        return result

    def total_delay_hours(self):
        """Return the total delay of all flights in hours (a float)."""
        total = 0.0
        for f in self.flights:
            total += f.delay_hours()
        return total
