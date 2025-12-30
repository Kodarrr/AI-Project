"""
Game Constants and Configuration
File: constants.py
Author: AI Battle Arena
Description: Central configuration file for all game constants, colors, and settings
"""

# ============================================================================
# GRID SETTINGS
# ============================================================================
GRID_ROWS = 20          # Number of rows in the game grid
GRID_COLS = 30          # Number of columns in the game grid
CELL_SIZE = 35          # Size of each cell in pixels

# ============================================================================
# DISPLAY SETTINGS
# ============================================================================
WIDTH = GRID_COLS * CELL_SIZE                    # Total screen width
HEIGHT = GRID_ROWS * CELL_SIZE + 180             # Total screen height (grid + info panel)

# ============================================================================
# GAME SETTINGS
# ============================================================================
FPS = 2                 # Frames per second (game speed)

# ============================================================================
# COLOR PALETTE
# ============================================================================

# Base Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (100, 100, 100)
LIGHT_GRAY = (220, 220, 220)
DARK_GRAY = (45, 45, 45)
VERY_DARK_GRAY = (30, 30, 30)

# Player 1 Colors (Blue)
BLUE = (65, 105, 225)
BLUE_LIGHT = (100, 150, 255)
BLUE_DARK = (30, 60, 180)

# Player 2 Colors (Red)
RED = (220, 53, 69)
RED_LIGHT = (255, 100, 120)
RED_DARK = (180, 30, 50)

# UI Colors
GREEN = (40, 167, 69)
YELLOW = (255, 193, 7)
ORANGE = (253, 126, 20)
PURPLE = (156, 89, 209)
GOLD = (255, 215, 0)
HAZARD_RED = (178, 34, 34)

# ============================================================================
# GAME MECHANICS CONSTANTS
# ============================================================================

# Health System
INITIAL_HEALTH = 100
MAX_HEALTH = 100
HEALTH_COIN_RESTORE = 10
HAZARD_MIN_DAMAGE = 15
HAZARD_MAX_DAMAGE = 30

# Pathfinding
HAZARD_MOVEMENT_COST = 8
NORMAL_MOVEMENT_COST = 1

# AI Behavior
MIN_AGGRESSION = 0.7
MAX_AGGRESSION = 0.9
BLOCK_COOLDOWN_MIN = 2
BLOCK_COOLDOWN_MAX = 5

# Position Generation
MIN_DISTANCE_BETWEEN_PLAYERS = 20
MAX_POSITION_ATTEMPTS = 200
MAX_GOAL_CANDIDATES = 80

# Tournament
DEFAULT_TOTAL_ROUNDS = 3

# ============================================================================
# GRID ELEMENT VALUES
# ============================================================================
EMPTY = 0
OBSTACLE = 1
HAZARD = 2
BLOCK = 3
HEALTH_COIN = 4

# ============================================================================
# ANIMATION CONSTANTS
# ============================================================================
BLOCK_ANIMATION_CYCLE = 30
HEALTH_COIN_ANIMATION_CYCLE = 60
PLAYER_PULSE_SPEED = 300
GOAL_PULSE_SPEED = 500

# ============================================================================
# UI CONSTANTS
# ============================================================================
INFO_PANEL_HEIGHT = 180
LEGEND_ICON_SIZE = 16

# ============================================================================
# FUZZY LOGIC CONSTANTS
# ============================================================================
MAX_REASONABLE_BLOCKS = 15
FUZZY_CONFIDENCE_THRESHOLD = 0.3