# target total rarity score for a house (used by the fitness function)
TARGET_RARITY = 10000

# --- GA configuration ---
POPULATION_SIZE = 10
NUM_GENERATIONS = 50
ELITE_PERCENT = 0.10
MUTATION_RATE = 0.05
TARGET_RARITY = 10000

# adjust these weights to steer the direction of evolution
FITNESS_WEIGHTS = {
    'space_volume': 1.0,    # favors spatial efficiency
    'shape_bonus': 0.5,     # reward L-shaped foundations
    'roof_bonus': 1,      # reward gabled roofs
    'material_rarity': 0.2, # slightly encourage rarer materials
}


PADDING = 1

# ======================================================================
# Core block ID constants (kept for compatibility with older code)
# ======================================================================

AIR = 0
STONE = 1
COBBLESTONE = 4
PLANKS = 5
BEDROCK = 7
LOG = 17
GLASS = 20
SANDSTONE = 24
WHITE_WOOL = 35
BRICK_BLOCK = 45
DOOR_WOOD = 64
STONE_BRICKS = 98
WHITE_STAINED_GLASS = 95
NETHER_BRICK = 112
QUARTZ_BLOCK = 155

# --- Stair IDs ---
STAIRS_WOOD = 53
STAIRS_COBBLESTONE = 67
STAIRS_BRICK = 108
STAIRS_STONE_BRICK = 109
STAIRS_NETHER_BRICK = 114
STAIRS_QUARTZ = 156


MAX_WIDTH = 30
MAX_DEPTH = 30


# ======================================================================
# Material library used by the GA; categorized by role.
# Each entry: {'name': ..., 'cname': <optional Chinese name>, 'id': blockID, 'rarity': int}
# ======================================================================

# --- foundation materials (typically sturdy) ---
FOUNDATION_MATERIALS = [
    {'name': 'cobblestone', 'cname': '圆石', 'id': COBBLESTONE, 'rarity': 1},
    {'name': 'stone_bricks', 'cname': '石砖', 'id': STONE_BRICKS, 'rarity': 3},
    {'name': 'stone', 'cname': '石头', 'id': STONE, 'rarity': 2},
]

# --- pillar materials (wood or stone) ---
PILLAR_MATERIALS = [
    {'name': 'oak_log', 'cname': '橡木原木', 'id': LOG, 'rarity': 2},
    {'name': 'stone_bricks', 'cname': '石砖', 'id': STONE_BRICKS, 'rarity': 3},
    {'name': 'quartz_block', 'cname': '石英块', 'id': QUARTZ_BLOCK, 'rarity': 4},
]

# --- wall materials ---
WALL_MATERIALS = [
    {'name': 'oak_planks', 'cname': '橡木木板', 'id': PLANKS, 'rarity': 1},
    {'name': 'white_wool', 'cname': '白色羊毛', 'id': WHITE_WOOL, 'rarity': 1},
    {'name': 'brick_block', 'cname': '砖块', 'id': BRICK_BLOCK, 'rarity': 3},
    {'name': 'sandstone', 'cname': '砂岩', 'id': SANDSTONE, 'rarity': 3},
]

# --- main roof materials ---
ROOF_MATERIALS = [
    {'name': 'cobblestone', 'cname': '圆石', 'id': COBBLESTONE, 'rarity': 1},
    {'name': 'stone_bricks', 'cname': '石砖', 'id': STONE_BRICKS, 'rarity': 3},
    {'name': 'oak_planks', 'cname': '橡木木板', 'id': PLANKS, 'rarity': 1},
    {'name': 'brick_block', 'cname': '砖块', 'id': BRICK_BLOCK, 'rarity': 3},
    {'name': 'nether_brick', 'cname': '地狱砖块', 'id': NETHER_BRICK, 'rarity': 3},
]

# --- roof edge materials (various stairs) ---
ROOF_EDGE_MATERIALS = [
    {'name': 'oak_stairs', 'cname': '橡木楼梯', 'id': STAIRS_WOOD, 'rarity': 1},
    {'name': 'cobblestone_stairs', 'cname': '圆石楼梯', 'id': STAIRS_COBBLESTONE, 'rarity': 1},
    {'name': 'brick_stairs', 'cname': '砖块楼梯', 'id': STAIRS_BRICK, 'rarity': 3},
    {'name': 'stone_brick_stairs', 'cname': '石砖楼梯', 'id': STAIRS_STONE_BRICK, 'rarity': 3},
    {'name': 'nether_brick_stairs', 'cname': '地狱砖楼梯', 'id': STAIRS_NETHER_BRICK, 'rarity': 3},
    {'name': 'quartz_stairs', 'cname': '石英楼梯', 'id': STAIRS_QUARTZ, 'rarity': 3},
]

# --- glass/window materials ---
GLASS_MATERIALS = [
    {'name': 'glass_block', 'cname': '玻璃块', 'id': GLASS, 'rarity': 1},
    {'name': 'white_stained_glass', 'cname': '白色染色玻璃', 'id': WHITE_STAINED_GLASS, 'rarity': 2},
]

# --- door placeholders (used as markers during generation) ---
DOOR_PLACEHOLDERS = [
    # the builder marks door locations with a specific ID, later replaced by mc_builder
    {'name': 'door_placeholder', 'cname': '木门占位符', 'id': DOOR_WOOD, 'rarity': 0}, 
]

# ======================================================================
# Fitness function configuration
# ======================================================================