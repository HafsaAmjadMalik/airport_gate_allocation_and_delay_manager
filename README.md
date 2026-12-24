# Airport Gate Allocation and Delay Manager ✈️

A menu-based Python program that gives each flight a suitable airport gate and shows how delays affect the schedule. It was made as a university project.

![Gate occupancy heat map](heatmap.png)

## What it does

- Reads flight and gate data from CSV files and skips rows with wrong or duplicate data
- Gives each flight a gate that is big enough and free at that time
- Sends a flight to a remote stand if no suitable gate is free
- Marks a flight as cancelled if its delay is more than 180 minutes
- Uses recursion to show how one delay passes to the next flight of the same aircraft
- Lets the user search for a flight, add a new flight and save the results
- Draws a heat map, bar chart, line graph and dashboard

## How to run

1. Install Python 3.
2. Download this project: **Code** → **Download ZIP**, then extract it.
3. Open a terminal in the project folder and install the libraries:

   ```
   pip install numpy matplotlib
   ```

4. Start the program:

   ```
   python main.py
   ```

5. Type a number from the menu and press Enter.

## Files

| File | Purpose |
|---|---|
| `main.py` | Main menu; connects all the parts |
| `file_handler.py` | Reads, checks and saves the CSV files |
| `allocation.py` | Rules for giving gates to flights |
| `delay_recursion.py` | Delay propagation using recursion |
| `gate_matrix.py` | Gate and hour matrix, with statistics |
| `gate_heatmap.py`, `graphs.py` | Heat map, charts and dashboard |
| `models.py` | Flight, Gate and Airport classes |
| `validation.py` | Checks user input |
| `colors.py`, `visuals.py` | Colours, banner and animations |
| `flights.csv`, `gates.csv` | Sample data |

## Built with

Python, NumPy, Matplotlib


