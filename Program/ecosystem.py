"""Ecosystem: the world (animals, grass, history) and its rules.

No drawing and no Tkinter here: SimulationApp shows it on screen.
"""

import random

from animal import SPECIES  # every species, as {name: class}
from settings import *  # we don't use all of them, but it's convenient to have them all here


class Ecosystem:
    def __init__(self, width, height, seed):  # Used by: simulation app
        self.width = width
        self.height = height
        # The seed decides the whole game: the same seed always gives the
        # same starting scene and the same story, tick after tick
        self.seed = seed
        # All the other attributes are set in create_start_scene
        self.create_start_scene()

    def create_start_scene(self):  # Used by: Ecosystem.__init__(), SimulationApp.reset() (Reset button), SimulationApp.start_game()
        # Our own random number generator, started from the seed.
        # Every random choice of the game goes through self.rng, so
        # starting it again from the same seed replays the same game.
        # (Python turns a text seed into a number the same way every run.)
        # Inside random.Random(seed): the text becomes bytes, the bytes are
        # mixed with SHA-512 into one huge integer (the real seed), and that
        # integer fills the generator's memory: 624 numbers of 32 bits
        # (the Mersenne Twister). Every call to self.rng below takes the
        # next number of that memory, so the order of the calls matters.
        self.rng = random.Random(self.seed)

        self.tick = 0
        self.rabbits_eaten = 0
        self.starved = 0
        self.births = 0

        # a 2D list of integers, one per cell, counting down the ticks until the grass is back
        self.grass = [[0] * self.width for _ in range(self.height)]
        # Some cells start already eaten, each at a random point of its regrowth
        for y in range(self.height):
            for x in range(self.width):
                
                # START_EATEN_GRASS (0.2) in 20 % of the cells.
                if self.rng.random() < START_EATEN_GRASS:# it gives a random number from 0.0 to 1.0, so 20 % of the time it is less than 0.2
                    # rng.randint(a, b): picks one of the whole numbers a..b,
                    # the same way as rng.choice() (see move_animal_randomly())
                    self.grass[y][x] = self.rng.randint(1, GRASS_REGROW_TIME)

        # Throw away the old animals and build the list again:
        # a random number of each species, each on a random free cell
        self.animals = []
        for species, (minimum, maximum) in START_COUNTS.items():
            # rng.randint(): one whole number from minimum to maximum, each
            # equally likely (same method as rng.choice())  
            count = self.rng.randint(minimum, maximum)
            for _ in range(count):
                self.add_animal_at_random(species)

        # History: one list per quantity, one value per tick.
        # history["rabbit"][i] is the number of rabbits at history["tick"][i]
        self.history = {"tick": [], "rabbit": [], "fox": []}
        self.record_history()

    def record_history(self):  # Used by: create_start_scene(), step(), SimulationApp.add_animal()
        # Write down the current counts for the graph
        history = self.history
        if len(history["tick"]) > 0 and history["tick"][-1] == self.tick:
            # This tick is already recorded (an animal was added with a
            # button):
            # remove the old values so they are replaced, not doubled
            for values in history.values():
                values.pop()
        history["tick"].append(self.tick)
        history["rabbit"].append(self.count_species("rabbit"))
        history["fox"].append(self.count_species("fox"))

    # --- questions about one cell ---

    def is_inside(self, x, y):  # Used by: is_free()
        return 0 <= x < self.width and 0 <= y < self.height

    def get_animal_at(self, x, y):  # Used by: is_free(), get_rabbits_next_to()
        # Returns the animal standing on this cell, or None if it is empty
        for animal in self.animals:
            if animal.x == x and animal.y == y:
                return animal
        return None

    def is_free(self, x, y):  # Used by: get_free_cells_next_to(), move_animal_randomly(), add_animal(), add_animal_at_random()
        # A cell is free if it is inside the field and has no animal
        return self.is_inside(x, y) and self.get_animal_at(x, y) is None

    # --- one tick of the simulation ---

    def step(self):  # Used by: SimulationApp.advance() (Step button, and every tick while playing)
        self.regrow_grass()
        # Go through a copy of the list, because rabbits can be removed
        # from self.animals while the loop is running
        for animal in self.animals.copy():
            if animal not in self.animals:
                continue            # this rabbit was eaten earlier in the tick

            # Rabbit.act or Fox.act, depending on the animal
            animal.act(self)

            # Living costs energy; an animal with none left dies
            animal.energy -= ENERGY_LOSS_PER_TICK
            if animal.energy <= 0:
                self.animals.remove(animal)
                self.starved += 1
            else:
                self.try_to_reproduce(animal)

        self.tick += 1
        self.record_history()

    def try_to_reproduce(self, animal):  # Used by: step()
        # An animal with enough energy has one young on a free
        # neighbouring cell and gives it half of its energy
        if animal.energy < animal.birth_energy:
            return
        cells = self.get_free_cells_next_to(animal.x, animal.y)
        if len(cells) == 0:
            return
        # rng.choice(): one of the (up to 4) free cells, each equally likely
        # (how it works: see move_animal_randomly())
        x, y = self.rng.choice(cells)
        child = animal.make_child(x, y)
        child.energy = animal.energy // 2
        animal.energy -= child.energy
        self.animals.append(child)
        self.births += 1

    def get_rabbits_next_to(self, x, y):  # Used by: Fox.act()
        rabbits = []
        for dx, dy in DIRECTIONS:
            neighbour = self.get_animal_at(x + dx, y + dy) # this gives a type of animal(Fox/rabbit) at one of the 4 neighbouring cells
            if neighbour is not None and neighbour.species == "rabbit": # if there is an animal(not empty cell) and it is a rabbit, add it to the list as a prey for the fox
                rabbits.append(neighbour)
        return rabbits

    def get_free_cells_next_to(self, x, y):  # Used by: try_to_reproduce()
        # Returns the neighbouring cells without an animal, as (x, y) tuples
        cells = []
        for dx, dy in DIRECTIONS:
            if self.is_free(x + dx, y + dy):
                cells.append((x + dx, y + dy))
        return cells

    def move_animal_randomly(self, animal):  # Used by: Animal.act() (so by Rabbit.act() and Fox.act() through super())
        # Try one direction. If the cell is outside the field or already
        # has an animal, the animal stays where it is for this tick.
        # rng.choice(DIRECTIONS), inside: it takes the next 32-bit number
        # from the generator and keeps only its first 3 bits, a number
        # from 0 to 7 (3 bits are enough to count 4 options).
        # 0 to 3 -> that direction of the list; 4 to 7 -> thrown away and
        # a new number is taken. So each direction has exactly 25 %.
        dx, dy = self.rng.choice(DIRECTIONS)
        if self.is_free(animal.x + dx, animal.y + dy):
            animal.move(dx, dy)

    def regrow_grass(self):  # Used by: step()
        # Every eaten cell gets one tick closer to having grass again
        for y in range(self.height):
            for x in range(self.width):
                if self.grass[y][x] > 0:
                    self.grass[y][x] -= 1

    # --- adding animals ---

    def add_animal(self, x, y, species):  # Used by: add_animal_at_random()
        # Nothing is added if the cell already has an animal
        if not self.is_free(x, y):
            return
        # Look the class up by name, e.g. "fox" -> Fox, then create one.
        # An unknown name raises KeyError, so a typo shows up at once.
        animal_class = SPECIES[species]
        self.animals.append(animal_class(x, y))

    def add_animal_at_random(self, species):  # Used by: create_start_scene(), SimulationApp.add_animal() (Add rabbit / Add fox buttons)
        # Make the list of all free cells, then pick one of them.
        # Nothing is added if the field is full.
        free_cells = []
        for y in range(self.height):
            for x in range(self.width):
                if self.is_free(x, y):
                    free_cells.append((x, y))
        if len(free_cells) > 0:
            # rng.choice(): same method as in move_animal_randomly(), with
            # more bits: for up to 400 cells it keeps 9 bits (0 to 511) and
            # takes a new number while the result is past the end of the list
            x, y = self.rng.choice(free_cells)
            self.add_animal(x, y, species)

    # --- grass of one cell ---

    def has_grass(self, x, y):  # Used by: Rabbit.act()
        return self.grass[y][x] == 0

    def remove_grass(self, x, y):  # Used by: Rabbit.act()
        # The cell starts its waiting time; regrow_grass() counts it down
        self.grass[y][x] = GRASS_REGROW_TIME

    # --- counting ---

    def count_grass(self):  # Used by: SimulationApp.show_status()
        count = 0
        for row in self.grass:
            for value in row:
                if value == 0:
                    count += 1
        return count

    def count_species(self, species):  # Used by: record_history(), SimulationApp.show_status()
        count = 0
        for animal in self.animals:
            if animal.species == species:
                count += 1
        return count
