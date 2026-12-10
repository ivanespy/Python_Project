"""SimulationApp: the window, its controls, the drawings and the graph.

It owns one Ecosystem, shows it, and turns clicks into calls on it.
"""

import random
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# matplotlib draws the population graph inside the Tkinter window
from matplotlib.figure import Figure

from ecosystem import Ecosystem
from settings import *  # every constant of settings.py


class SimulationApp:
    def __init__(self, win):  # Used by: main.py, as SimulationApp(win)
        self.win = win
        self.win.title("Artificial Ecosystem")
        self.win.resizable(False, False)

        # The first game starts from a new random seed, like a new world
        self.ecosystem = Ecosystem(GRID_WIDTH, GRID_HEIGHT, self.make_random_seed())
        self.running = False     # True while the simulation plays by itself
        self.after_id = None     # ID of the tick waiting to happen, if any

        # The field
        self.canvas = tk.Canvas(win,
                                width=GRID_WIDTH * CELL_SIZE,
                                height=GRID_HEIGHT * CELL_SIZE,
                                highlightthickness=0)
        self.canvas.grid(column=0, row=0, padx=10, pady=10)

        # Side panel: a frame holding all the controls
        panel = ttk.Frame(win)
        panel.grid(column=1, row=0, padx=10, pady=10, sticky=tk.N)

        # The legend (a second, small canvas)
        self.legend = tk.Canvas(panel, width=120, height=5 * (CELL_SIZE + 10),
                                highlightthickness=0)
        self.legend.grid(column=0, row=0, columnspan=3, sticky=tk.W)

        # Play/Pause, Step and Reset buttons
        self.play_button = ttk.Button(panel, text="Play", width=7, command=self.play_pause)
        self.play_button.grid(column=0, row=1, pady=10)
        self.step_button = ttk.Button(panel, text="Step", width=7, command=self.advance)
        self.step_button.grid(column=1, row=1, pady=10)
        reset_button = ttk.Button(panel, text="Reset", width=7, command=self.reset)
        reset_button.grid(column=2, row=1, pady=10)

        # Speed slider
        speed_label = ttk.Label(panel, text="Speed (ticks per second):")
        speed_label.grid(column=0, row=2, columnspan=3, sticky=tk.W)
        self.speed = tk.IntVar()
        self.speed.set(4)
        speed_scale = tk.Scale(panel, from_=1, to=10, orient=tk.HORIZONTAL, variable=self.speed)
        speed_scale.grid(column=0, row=3, columnspan=3, sticky=tk.EW)

        # Buttons that add one animal on a random free cell
        add_rabbit_button = ttk.Button(panel, text="Add rabbit", command=self.add_rabbit)
        add_rabbit_button.grid(column=0, row=4, columnspan=3, sticky=tk.EW, pady=(15, 5))
        add_fox_button = ttk.Button(panel, text="Add fox",
                                    command=self.add_fox)
        add_fox_button.grid(column=0, row=5, columnspan=3, sticky=tk.EW)

        # Seed: the same seed always gives the same game.
        # Type one (a number or any text) and press "Use seed" or Enter,
        # or press "New seed" for a random one.
        seed_label = ttk.Label(panel, text="Seed:")
        seed_label.grid(column=0, row=6, columnspan=3, sticky=tk.W, pady=(15, 0))
        self.seed_text = tk.StringVar()
        self.seed_text.set(self.ecosystem.seed)
        seed_entry = ttk.Entry(panel, textvariable=self.seed_text)
        seed_entry.grid(column=0, row=7, columnspan=3, sticky=tk.EW)
        seed_entry.bind("<Return>", lambda event: self.use_seed())
        use_seed_button = ttk.Button(panel, text="Use seed", command=self.use_seed)
        use_seed_button.grid(column=0, row=8, columnspan=2, sticky=tk.EW, pady=5)
        new_seed_button = ttk.Button(panel, text="New seed", command=self.new_seed)
        new_seed_button.grid(column=2, row=8, sticky=tk.EW, pady=5)

        # Population graph: a matplotlib figure with one plot,
        # shown in the window through FigureCanvasTkAgg
        self.figure = Figure(figsize=(6, 6), dpi=100)
        self.animal_plot = self.figure.add_subplot(1, 1, 1)
        # Margins around the plot, as fractions of the figure size
        self.figure.subplots_adjust(left=0.10, right=0.97, top=0.98,
                                    bottom=0.08)
        self.graph_canvas = FigureCanvasTkAgg(self.figure, master=win)
        graph_widget = self.graph_canvas.get_tk_widget()
        # A square as big as the field, so the graph fills the whole
        # height of the window (matplotlib resizes the figure to it)
        graph_widget.configure(width=GRID_WIDTH * CELL_SIZE,
                               height=GRID_HEIGHT * CELL_SIZE)
        graph_widget.grid(column=2, row=0, padx=10, pady=10, sticky=tk.NS)

        # Status label: running or paused, tick number and counts
        self.status_label = ttk.Label(win, text="")
        self.status_label.grid(column=0, row=1, columnspan=3, padx=10, pady=5, sticky=tk.W)

        # Run self.close when the user closes the window
        self.win.protocol("WM_DELETE_WINDOW", self.close)

        self.draw_legend()
        self.refresh()

    # --- playback: Play/Pause, Step, Reset ---

    def play_pause(self): # Toggle between running and paused. Used by: the Play/Pause button
        if self.running:
            self.pause()
        else:
            self.play()

    def play(self): # Start the simulation running automatically. Used by: play_pause()
        self.running = True
        self.play_button.configure(text="Pause")
        self.step_button.configure(state="disabled")
        self.schedule_next_tick()
        self.show_status()

    def pause(self): # Pause the simulation. Used by: play_pause(), reset(), close()
        self.running = False
        if self.after_id is not None:
            self.win.after_cancel(self.after_id)    # forget the waiting tick
            self.after_id = None
        self.play_button.configure(text="Play")
        self.step_button.configure(state="normal")
        self.show_status()

    def schedule_next_tick(self):  # Used by: play(), tick()
        # Ask Tkinter to call self.tick once, after 'delay' milliseconds
        delay = 1000 // self.speed.get()
        self.after_id = self.win.after(delay, self.tick)

    def tick(self):  # Used by: the Tkinter timer booked in schedule_next_tick() with win.after()
        # Called by Tkinter while the simulation is playing
        self.after_id = None        # the waiting tick is happening now
        # Book the next tick first, so the time spent drawing below
        # does not slow the simulation down
        if self.running:
            self.schedule_next_tick()
        self.advance()

    def advance(self):  # Used by: the Step button, tick() (every tick while playing)
        # One tick of the simulation, then show the result.
        # Also used by the Step button (disabled while playing).
        self.ecosystem.step()
        self.refresh()

    def reset(self):  # Used by: the Reset button
        # Same seed, so the same game starts again from the beginning
        self.pause()
        self.ecosystem.create_start_scene()
        self.refresh()

    # --- seed ---

    def make_random_seed(self):  # Used by: __init__(), new_seed(), use_seed()
        # A random number as text, e.g. "482913075". It comes from
        # Python's own random module, not from the game's generator.
        return str(random.randint(0, 999999999))

    def start_game(self, seed):  # Used by: use_seed(), new_seed()
        # Throw away the current game and start the one of this seed
        self.pause()
        self.seed_text.set(seed)
        self.ecosystem.seed = seed
        self.ecosystem.create_start_scene()
        self.refresh()

    def use_seed(self):  # Used by: the Use seed button, Enter in the seed field
        seed = self.seed_text.get().strip()
        if seed == "":
            seed = self.make_random_seed()   # empty field: a new world
        self.start_game(seed)

    def new_seed(self):  # Used by: the New seed button
        self.start_game(self.make_random_seed())

    def close(self):  # Used by: closing the window (win.protocol("WM_DELETE_WINDOW", ...) in __init__)
        self.pause()                # cancel the waiting tick first
        self.win.destroy()

    # --- adding animals ---

    def add_rabbit(self):  # Used by: the Add rabbit button
        self.add_animal("rabbit")

    def add_fox(self):  # Used by: the Add fox button
        self.add_animal("fox")

    def add_animal(self, species):  # Used by: add_rabbit(), add_fox()
        # Nothing happens if the field has no free cell left
        self.ecosystem.add_animal_at_random(species)
        self.ecosystem.record_history()     # the counts may have changed
        self.refresh()

    # --- labels ---

    def show_status(self):  # Used by: refresh(), play(), pause()
        if self.running:
            state = "RUNNING"
        else:
            state = "PAUSED"
        rabbits = self.ecosystem.count_species("rabbit")
        foxes = self.ecosystem.count_species("fox")
        grass = self.ecosystem.count_grass()
        births = self.ecosystem.births
        eaten = self.ecosystem.rabbits_eaten
        starved = self.ecosystem.starved
        self.status_label.configure(
            text=f"{state}. Seed {self.ecosystem.seed}. "
                 f"Tick {self.ecosystem.tick}. {rabbits} rabbits, "
                 f"{foxes} foxes, {grass} cells with grass. "
                 f"Born: {births}. Eaten: {eaten}. Starved: {starved}.")

    def refresh(self):  # Used by: __init__(), advance(), reset(), add_animal()
        # Show the current state of the ecosystem
        self.draw_ecosystem()
        self.draw_graph()
        self.show_status()

    # --- drawing the population graph ---

    def draw_graph(self):  # Used by: refresh()
        # Keep only the latest GRAPH_TICKS values of each list
        history = self.ecosystem.history
        ticks = history["tick"][-GRAPH_TICKS:]
        rabbits = history["rabbit"][-GRAPH_TICKS:]
        foxes = history["fox"][-GRAPH_TICKS:]

        # Erase the plot and draw it again
        self.animal_plot.clear()
        self.animal_plot.plot(ticks, rabbits, color="gray", label="Rabbits")
        self.animal_plot.plot(ticks, foxes, color="darkorange", label="Foxes")
        self.animal_plot.set_xlabel("Tick")
        self.animal_plot.set_ylabel("Animals")
        self.animal_plot.legend(loc="upper left")

        self.graph_canvas.draw()        # show the new picture in the window

    # --- drawing the whole scene ---

    def draw_ecosystem(self):  # Used by: refresh()
        self.canvas.delete("all")       # erase everything on the canvas
        self.draw_ground()
        for animal in self.ecosystem.animals:
            # grid coordinates -> pixel coordinates (top-left corner of cell)
            px = animal.x * CELL_SIZE
            py = animal.y * CELL_SIZE
            if animal.species == "rabbit":
                self.draw_rabbit(self.canvas, px, py)
            elif animal.species == "fox":
                self.draw_fox(self.canvas, px, py)

    def draw_ground(self):  # Used by: draw_ecosystem()
        width = self.ecosystem.width * CELL_SIZE
        height = self.ecosystem.height * CELL_SIZE
        for y in range(self.ecosystem.height):
            for x in range(self.ecosystem.width):
                px = x * CELL_SIZE
                py = y * CELL_SIZE
                ticks_left = self.ecosystem.grass[y][x]
                if ticks_left == 0:
                    # A number from 0 to 3 that depends on the position,
                    # so neighbouring cells do not all look the same
                    variant = (x * 7 + y * 3) % 4
                    self.draw_grass(self.canvas, px, py, variant)
                else:
                    self.draw_soil(self.canvas, px, py, ticks_left)
        # thin lines between the cells
        for column in range(self.ecosystem.width + 1):
            x = column * CELL_SIZE
            self.canvas.create_line(x, 0, x, height, fill=LINE_COLOR)
        for row in range(self.ecosystem.height + 1):
            y = row * CELL_SIZE
            self.canvas.create_line(0, y, width, y, fill=LINE_COLOR)

    def draw_legend(self):  # Used by: __init__() (drawn once at startup)
        entries = ("Grass", "No grass", "Regrowing", "Rabbit", "Fox")
        for i, entry in enumerate(entries):
            px = 5
            py = 5 + i * (CELL_SIZE + 10)
            if entry == "No grass":
                self.draw_soil(self.legend, px, py, GRASS_REGROW_TIME)
            elif entry == "Regrowing":
                self.draw_soil(self.legend, px, py, 1)
            else:
                self.draw_grass(self.legend, px, py, 0)
            if entry == "Rabbit":
                self.draw_rabbit(self.legend, px, py)
            elif entry == "Fox":
                self.draw_fox(self.legend, px, py)
            self.legend.create_text(px + CELL_SIZE + 10, py + CELL_SIZE / 2,
                                    text=entry, anchor=tk.W)

    # --- drawing one cell or one animal ---
    # px, py = top-left corner of the cell in pixels.
    # Every position below is a fraction of the cell size c, so the
    # pictures follow CELL_SIZE. These four methods are the only place
    # that knows what things look like, so they can be replaced by
    # sprite images later.

    def draw_grass(self, canvas, px, py, variant):  # Used by: draw_ground(), draw_legend()
        c = CELL_SIZE
        # two slightly different greens, in a pattern
        if variant % 2 == 0:
            color = GRASS_COLOR
        else:
            color = GRASS_COLOR_2
        canvas.create_rectangle(px, py, px + c, py + c, fill=color, outline="")
        # a tuft of three blades; its place depends on the variant
        tx = px + (0.25 + 0.15 * variant) * c
        ty = py + (0.85 - 0.15 * variant) * c
        canvas.create_line(tx, ty, tx - 0.10 * c, ty - 0.22 * c, fill=BLADE_COLOR)
        canvas.create_line(tx, ty, tx, ty - 0.30 * c, fill=BLADE_COLOR)
        canvas.create_line(tx, ty, tx + 0.10 * c, ty - 0.22 * c, fill=BLADE_COLOR)

    def draw_soil(self, canvas, px, py, ticks_left):  # Used by: draw_ground(), draw_legend()
        c = CELL_SIZE
        canvas.create_rectangle(px, py, px + c, py + c,
                                fill=SOIL_COLOR, outline="")
        # two small stones
        canvas.create_oval(px + 0.20 * c, py + 0.60 * c, px + 0.32 * c, py + 0.70 * c, fill=STONE_COLOR, outline="")
        canvas.create_oval(px + 0.62 * c, py + 0.25 * c, px + 0.72 * c, py + 0.33 * c, fill=STONE_COLOR, outline="")

        # in the second half of the waiting time, young grass shows
        if ticks_left <= GRASS_REGROW_TIME // 2:
            for fx in (0.30, 0.52, 0.76):
                sx = px + fx * c
                sy = py + 0.88 * c
                canvas.create_line(sx, sy, sx - 0.06 * c, sy - 0.24 * c, fill=SPROUT_COLOR, width=2)
                canvas.create_line(sx, sy, sx + 0.06 * c, sy - 0.20 * c, fill=SPROUT_COLOR, width=2)

    def draw_rabbit(self, canvas, px, py):  # Used by: draw_ecosystem(), draw_legend()
        c = CELL_SIZE
        # body
        canvas.create_oval(px + 0.24 * c, py + 0.52 * c, px + 0.76 * c, py + 0.97 * c, fill=RABBIT_COLOR, outline=RABBIT_OUTLINE)
        # two ears, each with a pink inside
        canvas.create_oval(px + 0.27 * c, py + 0.02 * c, px + 0.45 * c, py + 0.50 * c, fill=RABBIT_COLOR, outline=RABBIT_OUTLINE)
        canvas.create_oval(px + 0.55 * c, py + 0.02 * c, px + 0.73 * c, py + 0.50 * c, fill=RABBIT_COLOR, outline=RABBIT_OUTLINE)

        canvas.create_oval(px + 0.32 * c, py + 0.10 * c, px + 0.40 * c, py + 0.40 * c, fill=PINK_COLOR, outline="")
        canvas.create_oval(px + 0.60 * c, py + 0.10 * c, px + 0.68 * c, py + 0.40 * c, fill=PINK_COLOR, outline="")
        # head
        canvas.create_oval(px + 0.22 * c, py + 0.30 * c, px + 0.78 * c, py + 0.74 * c, fill=RABBIT_COLOR, outline=RABBIT_OUTLINE)
        # eyes and nose
        canvas.create_oval(px + 0.34 * c, py + 0.44 * c, px + 0.43 * c, py + 0.55 * c, fill="black", outline="")
        canvas.create_oval(px + 0.57 * c, py + 0.44 * c, px + 0.66 * c, py + 0.55 * c, fill="black", outline="")
        canvas.create_oval(px + 0.45 * c, py + 0.58 * c, px + 0.55 * c, py + 0.66 * c, fill=PINK_COLOR, outline="")

    def draw_fox(self, canvas, px, py):  # Used by: draw_ecosystem(), draw_legend()
        c = CELL_SIZE
        # two pointed ears with dark tips
        canvas.create_polygon(px + 0.08 * c, py + 0.46 * c, px + 0.16 * c, py + 0.03 * c, px + 0.46 * c, py + 0.32 * c, fill=FOX_COLOR, outline=FOX_OUTLINE)
        canvas.create_polygon(px + 0.92 * c, py + 0.46 * c,
                              px + 0.84 * c, py + 0.03 * c,
                              px + 0.54 * c, py + 0.32 * c,
                              fill=FOX_COLOR, outline=FOX_OUTLINE)
        canvas.create_polygon(px + 0.13 * c, py + 0.20 * c,
                              px + 0.16 * c, py + 0.03 * c,
                              px + 0.28 * c, py + 0.15 * c,
                              fill=FOX_OUTLINE, outline="")
        canvas.create_polygon(px + 0.87 * c, py + 0.20 * c,
                              px + 0.84 * c, py + 0.03 * c,
                              px + 0.72 * c, py + 0.15 * c,
                              fill=FOX_OUTLINE, outline="")
        # head: wide at the top, pointed at the muzzle
        canvas.create_polygon(px + 0.06 * c, py + 0.46 * c,
                              px + 0.30 * c, py + 0.26 * c,
                              px + 0.70 * c, py + 0.26 * c,
                              px + 0.94 * c, py + 0.46 * c,
                              px + 0.50 * c, py + 0.97 * c,
                              fill=FOX_COLOR, outline=FOX_OUTLINE)
        # white cheeks
        canvas.create_polygon(px + 0.10 * c, py + 0.50 * c,
                              px + 0.38 * c, py + 0.62 * c,
                              px + 0.47 * c, py + 0.88 * c,
                              fill="white", outline="")
        canvas.create_polygon(px + 0.90 * c, py + 0.50 * c,
                              px + 0.62 * c, py + 0.62 * c,
                              px + 0.53 * c, py + 0.88 * c,
                              fill="white", outline="")
        # eyes and nose
        canvas.create_oval(px + 0.31 * c, py + 0.40 * c,
                           px + 0.40 * c, py + 0.51 * c,
                           fill="black", outline="")
        canvas.create_oval(px + 0.60 * c, py + 0.40 * c,
                           px + 0.69 * c, py + 0.51 * c,
                           fill="black", outline="")
        canvas.create_oval(px + 0.43 * c, py + 0.83 * c,
                           px + 0.57 * c, py + 0.96 * c,
                           fill="black", outline="")
