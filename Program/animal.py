"""Animal and its two species, Rabbit and Fox.

No drawing here: an animal only knows its position, its energy and
what it does in one tick. It asks the ecosystem about the world.
"""

# Every constant of settings.py (it holds only constants, nothing else)
from settings import *


class Animal:
    # Parent class: everything rabbits and foxes have in common
    def __init__(self, x, y, species, energy, birth_energy):  # Used by: Rabbit.__init__() and Fox.__init__() through super().__init__()
        self.x = x                  # column in the grid
        self.y = y                  # row in the grid
        self.species = species      # "rabbit" or "fox"
        self.energy = energy        # the animal dies when this reaches 0
        self.birth_energy = birth_energy    # energy needed to have a young

    def move(self, dx, dy):  # Used by: Ecosystem.move_animal_randomly(), Fox.act() (to step onto the eaten rabbit)
        self.x += dx
        self.y += dy

    def act(self, ecosystem):  # Used by: Rabbit.act() and Fox.act() through super().act()
        # What the animal does in one tick. Rabbit and Fox extend this.
        ecosystem.move_animal_randomly(self)


class Rabbit(Animal):
    def __init__(self, x, y):  # Used by: Ecosystem.add_animal() through SPECIES["rabbit"](x, y), Rabbit.make_child()
        super().__init__(x, y, "rabbit", RABBIT_START_ENERGY,RABBIT_BIRTH_ENERGY)

    def act(self, ecosystem):  # Used by: Ecosystem.step() as animal.act(self), once per tick
        # Move like any animal, then eat the grass of the new cell
        super().act(ecosystem)
        if ecosystem.has_grass(self.x, self.y):
            ecosystem.remove_grass(self.x, self.y)
            self.energy += GRASS_ENERGY

    def make_child(self, x, y):  # Used by: Ecosystem.try_to_reproduce()
        return Rabbit(x, y)


class Fox(Animal):
    def __init__(self, x, y):  # Used by: Ecosystem.add_animal() through SPECIES["fox"](x, y), Fox.make_child()
        super().__init__(x, y, "fox", FOX_START_ENERGY, FOX_BIRTH_ENERGY)

    def act(self, ecosystem):  # Used by: Ecosystem.step() as animal.act(self), once per tick
        # Eat a rabbit from a neighbouring cell and take its place.
        # If there is none, move like any animal.
        rabbits = ecosystem.get_rabbits_next_to(self.x, self.y)
        if len(rabbits) == 0:
            super().act(ecosystem)#if there is no rabbit just move randomly
        else:
            # Pick one of the neighbouring rabbits at random, with the
            # generator of the seed. rng.choice() takes the next 32-bit
            # number, keeps just enough bits to count the rabbits (up to 4)
            # and draws again if the result is past the end of the list,
            # so each rabbit is equally likely (see
            # Ecosystem.move_animal_randomly())
            rabbit = ecosystem.rng.choice(rabbits)
            ecosystem.animals.remove(rabbit)
            ecosystem.rabbits_eaten += 1
            self.move(rabbit.x - self.x, rabbit.y - self.y) # move to the cell of the eaten rabbit moving the difference of position
            self.energy += RABBIT_MEAL_ENERGY

    def make_child(self, x, y):  # Used by: Ecosystem.try_to_reproduce()
        return Fox(x, y)


# Registry of every species: name -> class.
# Ecosystem creates animals only through this dictionary, so a new species
# only needs its class above and one line here (plus its drawing in
# simulation_app.py and its constants in settings.py).
# Used by: Ecosystem.add_animal()
SPECIES = {
    "rabbit": Rabbit,
    "fox": Fox,
}
