import os
os.system('cls')

from file_handler import (read_flights, read_gates, save_flights,
                          save_allocation, delete_file)
from validation import get_int, get_float, get_text, get_choice
from models import Airport
from allocation import allocate_gates, display_status, display_gate
from gate_matrix import create_matrix, fill_matrix, show_matrix_statistics, SIZES
from gate_heatmap import show_heatmap
from graphs import show_bar, show_line, show_dashboard
from delay_recursion import show_delay_propagation
from colors import colored, BOLD, RESET
from visuals import show_banner, takeoff_animation, landing_animation, section_title

FLIGHTS_FILE = "flights.csv"         # global variables so that the program can use them anywhere in the code
GATES_FILE = "gates.csv"


#below are the functions that will be shown in the main menu 
def show_allocation(flight_list):
    """Print which gate each flight got, with the status and color coding ."""
    #iter() and next() 
    flight_iterator = iter(flight_list)
    first = next(flight_iterator)
    print(f"First flight of the day: {first['flight_no']} at {first['arrival_hour']}:00\n")

    print(BOLD + f"{'Flight':<8}{'Size':<6}{'Arr':>4}{'Dep':>5}{'Delay(h)':>10}   "
          f"{'Gate':<6}Status" + RESET)
    print("-" * 55)
    for f in flight_list:
        gate = f["gate"] if f["gate"] is not None else "-"       #ternary if
        status = display_status(f)
        delay_hours = f["delay_min"] / 60                          #float
        print(f"{f['flight_no']:<8}{f['size']:<6}{f['arrival_hour']:>4}"
              f"{f['departure_hour']:>5}{delay_hours:>10.1f}   {gate:<6}"
              + colored(status, status))

    # Colour key, so meaning is never shown by colour alone
    print("\nKey: " + colored("On Time", "On Time") + " | "
          + colored("Delayed", "Delayed") + " | "
          + colored("Remote Stand", "Remote Stand") + " | "
          + colored("Cancelled", "Cancelled"))


def search_flight(flight_list):
    """Find one flight by its number. Uses a for loop with an else clause."""
    wanted = get_text("Enter flight number (e.g. PK201): ").upper()
    for f in flight_list:
        if f["flight_no"] == wanted:
            print(f"\nFlight   : {f['flight_no']} ({f['airline']})")
            print(f"Aircraft : {f['aircraft_id']}, size {f['size']}")
            print(f"Time     : {f['arrival_hour']}:00 to {f['departure_hour']}:00")
            print(f"Delay    : {f['delay_min']} min")
            print(f"Gate     : {display_gate(f)}")
            status = display_status(f)
            print("Status   : " + colored(status, status))
            break
    else:                                       
        print("Record not found:", wanted)


def add_flight(flight_list, gate_list):
    """Ask the user for a new flight, check every input, save it to the file."""
    #in the line written below, there ia set of already loaded flights so that  there are no duplicates in the data.
    existing = set()
    for f in flight_list:
        existing.add(f["flight_no"])

    flight_no = get_text("Flight number: ").upper()
    if flight_no in existing:
        print("This flight number already exists. Not added.")
        return

    airline = get_text("Airline: ")
    aircraft_id = get_text("Aircraft ID (e.g. AP-BHA): ").upper()
    size = get_choice("Aircraft size (S/M/L): ", SIZES)
    arrival = get_int("Arrival hour (0-22): ", 0, 22)
    departure = get_int(f"Departure hour ({arrival + 1}-23): ", arrival + 1, 23)
    delay_hours = get_float("Delay in hours (e.g. 0 or 1.5): ", 0, 24)
    delay_min = int(delay_hours * 60)          

    new_flight = {"flight_no": flight_no, "airline": airline,
                  "aircraft_id": aircraft_id, "size": size,
                  "arrival_hour": arrival, "departure_hour": departure,
                  "delay_min": delay_min}
    flight_list.append(new_flight)
    save_flights(flight_list, FLIGHTS_FILE)     
    allocate_gates(flight_list, gate_list)      
    print(f"{flight_no} added and given: {display_gate(new_flight)}")


def show_flight_cards(flight_list, gate_list):
    """R12: create objects from the records and print them with __str__."""
    airport = Airport("Group 30 International Airport", flight_list, gate_list)
    print(airport)                              # uses Airport.__str__
    print()
    for flight in airport.flights:
        print("  ", flight)                     # uses Flight.__str__
    print()
    for gate in airport.gates:
        print("  ", gate)                       # uses Gate.__str__
    print(f"\nCancelled flights : {airport.cancelled_flights()}")
    print(f"Total delay       : {airport.total_delay_hours():.1f} hours")
    del airport                                 # R12: delete an object with del
    print("(Airport object deleted with del - memory freed)")


def delete_a_file():
    """R14: delete a file the user names, after checking it exists."""
    filename = get_text("File name to delete (e.g. allocation.csv): ")
    if filename == FLIGHTS_FILE or filename == GATES_FILE:
        print("Warning: this is a data file. The program needs it next time!")
    answer = get_choice("Are you sure? (Y/N): ", ("Y", "N"))
    if answer == "Y":
        delete_file(filename)
    else:
        print("Nothing deleted.")


def show_menu():
    """Print the main menu in colour."""
    print(colored("\n" + "=" * 46, "title"))
    print(colored(BOLD + "   __|__     AIRPORT GATE MANAGER", "title"))
    print(colored("--o-(_)-o--  Main Menu", "title"))
    print(colored("=" * 46, "title"))
    print("  1. Show gate allocation")
    print("  2. Search a flight")
    print("  3. Add a new flight")
    print("  4. Delay propagation (recursion)")
    print("  5. Occupancy matrix statistics")
    print("  6. Heat map (gate occupancy)")
    print("  7. Bar chart (utilisation per gate)")
    print("  8. Line graph (flights on ground per hour)")
    print("  9. Dashboard (all graphs together)")
    print(" 10. Flight cards (classes and objects)")
    print(" 11. Save allocation to file")
    print(" 12. Delete a file")
    print("  0. Exit")


# ---------------- Main program ----------------
def main():
    """Start the program: load files, give gates, then show the menu."""
    show_banner()
    takeoff_animation()

    # 1. File handling
    print("Loading data files...")
    flights = read_flights(FLIGHTS_FILE)
    gates = read_gates(GATES_FILE)
    if len(flights) == 0 or len(gates) == 0:
        print("Data files missing or empty - program stopped.")
        return
    print(f"Loaded {len(flights)} flights and {len(gates)} gates.")

    # 2. Decision rules + allocation
    allocate_gates(flights, gates)

    running = True                              
    while running:                              
        show_menu()
        choice = input("Enter choice: ").strip()

        if choice == "1":
            section_title("Gate Allocation")
            show_allocation(flights)
        elif choice == "2":
            section_title("Search a Flight")
            search_flight(flights)
        elif choice == "3":
            section_title("Add a New Flight")
            add_flight(flights, gates)
        elif choice == "4":
            section_title("Delay Propagation")
            show_delay_propagation(flights)
        elif choice == "5":
            section_title("Matrix Statistics")
            show_matrix_statistics(flights, gates)
        elif choice == "6":
            matrix = create_matrix(len(gates))
            fill_matrix(matrix, flights, gates)
            show_heatmap(matrix, gates, flights, save_name="heatmap.png")
        elif choice == "7":
            show_bar(flights, gates, save_name="bar_chart.png")
        elif choice == "8":
            show_line(flights, save_name="line_graph.png")
        elif choice == "9":
            show_dashboard(flights, gates, save_name="dashboard.png")
        elif choice == "10":
            section_title("Flight Cards")
            show_flight_cards(flights, gates)
        elif choice == "11":
            results = []
            for f in flights:
                results.append({"flight_no": f["flight_no"],
                                "gate": display_gate(f),
                                "status": display_status(f)})
            save_allocation(results, "allocation.csv")
        elif choice == "12":
            section_title("Delete a File")
            delete_a_file()
        elif choice == "0":
            running = False
        else:
            print(colored("Wrong choice, please type a number from the menu.",
                          "Remote Stand"))

    landing_animation()
    print("Goodbye!")


if __name__ == "__main__":
    main()
