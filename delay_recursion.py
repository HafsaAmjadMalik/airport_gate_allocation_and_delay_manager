
def delay(chain, position, current_delay):
    # base case 1: no flight after this one, so stop
    if len(chain) == position + 1:
        return current_delay
    # spare time = next flight's arrival - this flight's departure 
    spare_time = chain[position + 1]["arrival_hour"] * 60 - chain[position]["departure_hour"] * 60
    # new delay = delay coming in - spare time that absorbs part of it
    new_delay = current_delay - spare_time
    # base case 2: delay is 0 or less, so it is fully absorbed, stop
    if new_delay <= 0:
        return 0
    else:
        print(f"  {chain[position + 1]['flight_no']} is delayed by {new_delay} mins")
        #function is calling itself for the next flight
        return delay(chain, position + 1, new_delay)


def group_by_aircraft(flight_list):
    """Return a dictionary: aircraft_id -> list of its flights sorted by arrival."""
    chains = {}
    for f in flight_list:
        if f["aircraft_id"] not in chains:
            chains[f["aircraft_id"]] = []
        chains[f["aircraft_id"]].append(f)
    for aircraft in chains:
        chains[aircraft].sort(key=lambda f: f["arrival_hour"])
    return chains


def show_delay_propagation(flight_list):
 
    chains = group_by_aircraft(flight_list)
    found = False
    for aircraft in chains:
        chain = chains[aircraft]
        if len(chain) < 2:
            continue                     
        for position in range(len(chain) - 1):
            start_delay = chain[position]["delay_min"]
            if start_delay > 0:
                found = True
                print(f"\nAircraft {aircraft}: {chain[position]['flight_no']} "
                      f"is {start_delay} min late")
                lefted = delay(chain, position, start_delay)
                if lefted == 0:
                    print("  Delay absorbed by turnaround (spare) time.")
                else:
                    print(f"  Delay left at end : {lefted} min")
    if not found:
        print("No delayed flight has a next flight on the same aircraft.")


if __name__ == "__main__":
    from file_handler import read_flights
    show_delay_propagation(read_flights())
