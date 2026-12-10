"""Artificial ecosystem: rabbits, foxes and grass.

A field with grass, a few rabbits and a few foxes.
Every tick, each animal tries to move one cell in a random direction.
A rabbit eats the grass of its cell; the grass regrows after a few ticks.
A fox with a rabbit in a neighbouring cell eats it instead of moving
randomly, and takes its place.
Every animal loses energy each tick and gains energy by eating.
With no energy left it dies; with enough energy it has a young.
The numbers of rabbits and foxes are recorded every tick and shown
in a graph on the right (needs the matplotlib library).

Play/Pause runs the simulation automatically, Step advances one tick,
Reset rebuilds the starting scene. "Add rabbit" and "Add fox" put one
animal on a random free cell.

Every game comes from a seed, like the worlds of Minecraft: the seed
decides the starting scene (how many animals, where they are, which
grass is eaten) and every random choice after it, so the same seed
always plays the same game. Type a seed and press "Use seed", or press
"New seed" for a random one. Adding animals with the buttons changes
the game, so it is only the same if you add them at the same ticks.
"""

import tkinter as tk

from simulation_app import SimulationApp

if __name__ == "__main__":
    win = tk.Tk()
    app = SimulationApp(win)
    win.mainloop()
