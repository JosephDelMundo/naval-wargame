"""
Game constants and configuration values for Naval Wargame Simulator.
"""

# Weapon hit probability by type
WEAPON_HIT_CHANCE = {
    'aircraft': 0.7,
    'sam': 0.6,
    'cruise': 0.75,
    'ashm': 0.65,
    'torpedo': 0.8,
    'hypersonic': 0.85,
    'ballistic': 0.7
}

# Weapon kill model - hits required to destroy each unit type
WEAPON_KILL_MODEL = {
    'carrier': {
        'aircraft': 8,
        'cruise': 6,
        'ashm': 5,
        'hypersonic': 3,
        'ballistic': 3,
        'torpedo': 4,
        'interceptChance': 0.4
    },
    'destroyer': {
        'aircraft': 4,
        'cruise': 3,
        'ashm': 3,
        'hypersonic': 2,
        'ballistic': 2,
        'torpedo': 2,
        'interceptChance': 0.5
    },
    'submarine': {
        'aircraft': 2,
        'cruise': 2,
        'ashm': 2,
        'hypersonic': 1,
        'ballistic': 1,
        'torpedo': 1,
        'interceptChance': 0.1
    },
    'land': {
        'aircraft': 3,
        'cruise': 2,
        'ashm': 2,
        'hypersonic': 1,
        'ballistic': 1,
        'torpedo': 999,
        'interceptChance': 0.2
    }
}

# Map settings
BASE_WIDTH = 1200
BASE_HEIGHT = 800
KM_PER_PIXEL = 2  # Map now represents 2400 km x 1600 km (more realistic for naval scenarios)

# UI settings
INITIAL_WINDOW_SIZE = "800x600"
GAME_WINDOW_SIZE = "1520x820"
MIN_WINDOW_WIDTH = 800
MIN_WINDOW_HEIGHT = 600

# Simulation settings
DEFAULT_SIM_SPEED = 1
MIN_SIM_SPEED = 1
MAX_SIM_SPEED = 5
FRAME_RATE = 60  # FPS
FRAME_DELAY = 16  # milliseconds (~60 FPS)

# Visual settings
GRID_SPACING = 100  # Grid spacing in game coordinates
CLICK_RADIUS = 15  # Base click radius in game coordinates

# Colors
COLOR_BG = '#0d1f2d'
COLOR_GRID = '#1a3a4a'
COLOR_LANDMASS = '#2d4a2d'
COLOR_LANDMASS_OUTLINE = '#3a5a3a'
COLOR_LANDMASS_LABEL = '#8fbc8f'
COLOR_US_MISSILE = '#00aaff'
COLOR_CN_MISSILE = '#ff4444'
