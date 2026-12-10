"""Settings: every constant of the program, in one place.

Change a number here and the whole program follows: the other files
import what they need with "from settings import ...".
"""

GRID_WIDTH = 20      # number of cells, left to right
GRID_HEIGHT = 20     # number of cells, top to bottom
CELL_SIZE = 30       # size of one cell in pixels
GRASS_REGROW_TIME = 10   # ticks before eaten grass is back
GRAPH_TICKS = 300        # the graph shows this many of the latest ticks

# Energy rules
ENERGY_LOSS_PER_TICK = 1     # every animal loses this each tick
RABBIT_START_ENERGY = 10
GRASS_ENERGY = 3             # a rabbit gains this by eating grass
RABBIT_BIRTH_ENERGY = 16     # a rabbit with this much energy has a young
FOX_START_ENERGY = 40
RABBIT_MEAL_ENERGY = 10      # a fox gains this by eating a rabbit
FOX_BIRTH_ENERGY = 50        # a fox with this much energy has a young

# Colours, written as "#RRGGBB" (red, green, blue in hexadecimal)
GRASS_COLOR = "#5fae4b"
GRASS_COLOR_2 = "#69b855"    # second green, for a patchwork look
BLADE_COLOR = "#3f8a35"      # blades of grass
SOIL_COLOR = "#b98d62"
STONE_COLOR = "#99714a"
SPROUT_COLOR = "#8fd16a"     # young grass growing back
LINE_COLOR = "#4f9a40"       # thin lines between the cells
RABBIT_COLOR = "#fbf7ef"
RABBIT_OUTLINE = "#7d766b"
PINK_COLOR = "#f2a3b3"       # inside of the ears, nose
FOX_COLOR = "#e8792b"
FOX_OUTLINE = "#5b2c0e"

# Starting scene, built from the seed (see Ecosystem.create_start_scene).
# How many animals of each species at the start, as (minimum, maximum)
START_COUNTS = {
    "rabbit": (4, 8),
    "fox": (2, 4),
}
START_EATEN_GRASS = 0.2   # fraction of cells (0 to 1) that start without grass

# Possible moves as (dx, dy): down, up, left, right
DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]
