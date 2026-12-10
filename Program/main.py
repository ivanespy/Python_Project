"""Artificial ecosystem: rabbits, foxes and grass.

Each tick, animals move one cell at random. Rabbits eat grass, which
regrows; a fox eats a neighbouring rabbit instead of moving. Living
costs energy, eating gives it: at 0 an animal dies, with enough it has
a young. A live graph shows both populations (matplotlib).

The seed decides the start and every random choice, so the same seed
always plays the same game, unless animals are added at different ticks.
"""

import tkinter as tk

from simulation_app import SimulationApp

if __name__ == "__main__":
    win = tk.Tk()
    app = SimulationApp(win)
    win.mainloop()
