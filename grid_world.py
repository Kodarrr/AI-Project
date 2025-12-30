"""
Grid World Environment
File: grid_world.py
Author: AI Battle Arena
Description: 2D grid world with obstacles, hazards, health coins, and rendering
"""
import pygame
import math
from constants import *


class GridWorld:
    """
    Enhanced 2D grid world environment with various terrain types.
    
    Grid values:
    - 0: Empty (walkable)
    - 1: Obstacle (impassable)
    - 2: Hazard (walkable but damages player)
    - 3: Dynamic block (placed by players)
    - 4: Health coin (walkable, can be collected)
    
    Attributes:
        rows (int): Number of rows in grid
        cols (int): Number of columns in grid
        grid (list): 2D list representing grid state
        hazards (set): Set of (row, col) hazard positions
        blocks (dict): Maps (row, col) -> owner name for dynamic blocks
        block_animations (dict): Animation state for blocks
        health_coins (set): Set of (row, col) health coin positions
        health_coin_animations (dict): Animation state for health coins
    """
    
    def __init__(self, rows, cols):
        """
        Initialize grid world with given dimensions.
        
        Args:
            rows (int): Number of rows
            cols (int): Number of columns
        """
        self.rows = rows
        self.cols = cols
        self.grid = [[EMPTY for _ in range(cols)] for _ in range(rows)]
        self.hazards = set()
        self.blocks = {}
        self.block_animations = {}
        self.health_coins = set()
        self.health_coin_animations = {}
    
    def create_world(self):
        """
        Create world with obstacles, hazards, and health coins.
        
        This method generates a challenging maze-like environment with:
        - Strategic obstacles forming corridors and choke points
        - Scattered hazards that damage players
        - Health coins for recovery
        """
        # Reset all data structures
        self.grid = [[EMPTY for _ in range(self.cols)] for _ in range(self.rows)]
        self.hazards.clear()
        self.blocks.clear()
        self.block_animations.clear()
        self.health_coins.clear()
        self.health_coin_animations.clear()
        
        # ====================================================================
        # OBSTACLE PLACEMENT - Creates maze-like structure
        # ====================================================================
        obstacles = [
            # Left side fortress
            (2, 2), (3, 2), (4, 2), (5, 2), (6, 2), (7, 2),
            (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3),
            (10, 4), (11, 4), (12, 4), (13, 4),
            (10, 5), (11, 5), (12, 5), (13, 5),
            (15, 2), (16, 2), (17, 2), (18, 2),
            (15, 3), (16, 3), (17, 3), (18, 3),
            
            # Center-left maze walls
            (3, 8), (4, 8), (5, 8), (6, 8), (7, 8),
            (3, 9), (7, 9),
            (5, 10), (6, 10), (7, 10), (8, 10), (9, 10),
            (12, 11), (13, 11), (14, 11), (15, 11),
            (12, 12), (15, 12),
            (12, 13), (13, 13), (14, 13), (15, 13),
            
            # Center obstacles - dense cluster
            (2, 14), (3, 14), (4, 14), (5, 14),
            (2, 15), (3, 15), (4, 15), (5, 15),
            (9, 14), (10, 14), (11, 14),
            (9, 15), (10, 15), (11, 15),
            (9, 16), (10, 16), (11, 16),
            (15, 14), (16, 14), (17, 14), (18, 14),
            (15, 15), (16, 15), (17, 15), (18, 15),
            
            # Right side fortress
            (2, 20), (3, 20), (4, 20), (5, 20),
            (2, 21), (3, 21), (4, 21), (5, 21),
            (7, 22), (8, 22), (9, 22), (10, 22), (11, 22),
            (7, 23), (8, 23), (9, 23), (10, 23), (11, 23),
            (13, 24), (14, 24), (15, 24), (16, 24),
            (13, 25), (14, 25), (15, 25), (16, 25),
            (17, 20), (18, 20), (19, 20),
            (17, 21), (18, 21), (19, 21),
            
            # Top barriers
            (2, 6), (2, 7), (2, 8), (2, 9), (2, 10),
            (3, 25), (3, 26), (3, 27), (3, 28),
            (4, 25), (4, 26), (4, 27), (4, 28),
            
            # Bottom barriers
            (17, 7), (17, 8), (17, 9), (17, 10), (17, 11),
            (18, 7), (18, 8), (18, 9), (18, 10), (18, 11),
            (16, 27), (17, 27), (18, 27), (19, 27),
            (16, 28), (17, 28), (18, 28), (19, 28),
            
            # Additional maze corridors
            (6, 6), (7, 6), (8, 6),
            (6, 18), (7, 18), (8, 18), (9, 18),
            (11, 7), (12, 7), (13, 7),
            (14, 18), (14, 19), (14, 20),
            
            # Strategic choke points
            (8, 13), (9, 13),
            (11, 8), (11, 9),
            (4, 12), (5, 12),
            (15, 11), (16, 11),
            (7, 25), (8, 25),
            (12, 5), (12, 6),
            (16, 22), (17, 22),
            (9, 17), (10, 17),
            (5, 28), (6, 28),
            (13, 3), (14, 3),
        ]
        
        # Add obstacles to grid
        for r, c in obstacles:
            if 0 <= r < self.rows and 0 <= c < self.cols:
                self.grid[r][c] = OBSTACLE
        
        # ====================================================================
        # HAZARD PLACEMENT - Scattered throughout map
        # ====================================================================
        hazard_positions = [
            # Left region hazards
            (2, 5), (4, 7), (6, 4), (8, 6), (3, 11),
            (5, 9), (7, 5), (9, 8), (11, 4), (13, 6),
            (15, 5), (17, 4), (19, 3), (1, 8), (3, 1),
            
            # Center region hazards
            (4, 13), (6, 12), (8, 16), (10, 13), (12, 17),
            (14, 12), (16, 16), (18, 13), (2, 16), (6, 15),
            (8, 14), (12, 14), (16, 13), (19, 15), (1, 14),
            
            # Right region hazards
            (3, 18), (5, 22), (7, 19), (9, 24), (11, 23),
            (13, 20), (15, 25), (17, 23), (19, 24), (2, 19),
            (4, 24), (6, 21), (8, 26), (10, 20), (14, 23),
            
            # Additional scattered hazards
            (1, 12), (3, 7), (5, 17), (7, 11), (9, 6),
            (11, 19), (13, 9), (15, 21), (17, 8), (19, 18),
            (2, 13), (4, 19), (6, 26), (8, 3), (10, 28),
            (12, 2), (14, 27), (16, 6), (18, 22), (19, 11),
            (1, 20), (3, 23), (5, 5), (7, 28), (9, 1),
            (11, 26), (13, 15), (15, 9), (17, 19), (19, 7),
        ]
        
        # Add hazards to grid (only on empty cells)
        for r, c in hazard_positions:
            if 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == EMPTY:
                self.grid[r][c] = HAZARD
                self.hazards.add((r, c))
        
        # ====================================================================
        # HEALTH COIN PLACEMENT - Recovery items
        # ====================================================================
        health_coin_positions = [
            # Left region coins
            (1, 1), (3, 4), (5, 7), (7, 3), (9, 5),
            (11, 2), (13, 4), (15, 6), (17, 5), (19, 1),
            
            # Center region coins
            (2, 12), (4, 16), (6, 14), (8, 17), (10, 12),
            (12, 16), (14, 13), (16, 17), (18, 14), (1, 15),
            
            # Right region coins
            (1, 22), (3, 24), (5, 19), (7, 27), (9, 21),
            (11, 25), (13, 22), (15, 28), (17, 24), (19, 26),
            
            # Additional scattered coins
            (2, 11), (4, 6), (6, 20), (8, 9), (10, 18),
            (12, 4), (14, 26), (16, 8), (18, 19), (19, 12),
        ]
        
        # Add health coins to grid (only on empty cells)
        for r, c in health_coin_positions:
            if 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == EMPTY:
                self.grid[r][c] = HEALTH_COIN
                self.health_coins.add((r, c))
                self.health_coin_animations[(r, c)] = 0
    
    def add_block(self, row, col, owner):
        """
        Add a dynamic block placed by a player.
        
        Players can place blocks on empty cells or hazards to obstruct opponents.
        
        Args:
            row (int): Row position
            col (int): Column position
            owner (str): Name of player who placed the block
            
        Returns:
            bool: True if block was successfully placed, False otherwise
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            if self.grid[row][col] == EMPTY or self.grid[row][col] == HAZARD:
                self.grid[row][col] = BLOCK
                self.blocks[(row, col)] = owner
                self.block_animations[(row, col)] = 0
                return True
        return False
    
    def is_valid(self, row, col):
        """
        Check if position is valid and walkable.
        
        Args:
            row (int): Row position
            col (int): Column position
            
        Returns:
            bool: True if position is within bounds and walkable
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            # Can walk on empty (0), hazards (2), and health coins (4)
            # Cannot walk on obstacles (1) and blocks (3)
            return self.grid[row][col] not in [OBSTACLE, BLOCK]
        return False
    
    def is_hazard(self, row, col):
        """
        Check if position contains a hazard.
        
        Args:
            row (int): Row position
            col (int): Column position
            
        Returns:
            bool: True if position is a hazard
        """
        return (row, col) in self.hazards
    
    def collect_health_coin(self, row, col):
        """
        Collect health coin at position if present.
        
        Args:
            row (int): Row position
            col (int): Column position
            
        Returns:
            bool: True if health coin was collected, False otherwise
        """
        if (row, col) in self.health_coins:
            self.health_coins.remove((row, col))
            if (row, col) in self.health_coin_animations:
                del self.health_coin_animations[(row, col)]
            # Remove from grid
            if self.grid[row][col] == HEALTH_COIN:
                self.grid[row][col] = EMPTY
            return True
        return False
    
    def get_movement_cost(self, row, col):
        """
        Get movement cost for a position.
        
        Hazards have higher cost but are still passable.
        
        Args:
            row (int): Row position
            col (int): Column position
            
        Returns:
            float: Movement cost (1 for normal, 8 for hazard, inf for impassable)
        """
        if not self.is_valid(row, col):
            return float('inf')
        if self.is_hazard(row, col):
            return HAZARD_MOVEMENT_COST
        return NORMAL_MOVEMENT_COST
    
    def get_neighbors(self, pos):
        """
        Get valid neighboring positions (4-directional).
        
        Args:
            pos (tuple): Current position as (row, col)
            
        Returns:
            list: List of valid neighbor positions
        """
        row, col = pos
        neighbors = []
        
        # Check all 4 directions: up, down, left, right
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_row, new_col = row + dr, col + dc
            if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                if self.is_valid(new_row, new_col):
                    neighbors.append((new_row, new_col))
        
        return neighbors
    
    def manhattan_distance(self, pos1, pos2):
        """
        Calculate Manhattan distance between two positions.
        
        Args:
            pos1 (tuple): First position as (row, col)
            pos2 (tuple): Second position as (row, col)
            
        Returns:
            int: Manhattan distance
        """
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def draw(self, screen):
        """
        Draw the grid world with all elements and animations.
        
        Args:
            screen: Pygame surface to draw on
        """
        for row in range(self.rows):
            for col in range(self.cols):
                x = col * CELL_SIZE
                y = row * CELL_SIZE
                
                # Checkerboard background pattern
                if (row + col) % 2 == 0:
                    pygame.draw.rect(screen, (245, 245, 245), (x, y, CELL_SIZE, CELL_SIZE))
                else:
                    pygame.draw.rect(screen, WHITE, (x, y, CELL_SIZE, CELL_SIZE))
                
                # Draw cell content based on grid value
                if self.grid[row][col] == OBSTACLE:
                    self._draw_obstacle(screen, x, y)
                elif self.grid[row][col] == HAZARD:
                    self._draw_hazard(screen, x, y)
                elif self.grid[row][col] == BLOCK:
                    self._draw_block(screen, x, y, row, col)
                elif self.grid[row][col] == HEALTH_COIN:
                    self._draw_health_coin(screen, x, y, row, col)
                
                # Draw grid lines
                pygame.draw.rect(screen, LIGHT_GRAY, (x, y, CELL_SIZE, CELL_SIZE), 1)
    
    def _draw_obstacle(self, screen, x, y):
        """Draw obstacle (wall) with 3D effect."""
        pygame.draw.rect(screen, VERY_DARK_GRAY, (x+2, y+2, CELL_SIZE-4, CELL_SIZE-4), border_radius=3)
        pygame.draw.rect(screen, DARK_GRAY, (x+2, y+2, CELL_SIZE-4, CELL_SIZE-4), 2, border_radius=3)
    
    def _draw_hazard(self, screen, x, y):
        """Draw hazard with warning symbol."""
        pygame.draw.rect(screen, ORANGE, (x+2, y+2, CELL_SIZE-4, CELL_SIZE-4), border_radius=4)
        
        # Warning triangle
        center_x = x + CELL_SIZE//2
        center_y = y + CELL_SIZE//2
        size = CELL_SIZE // 3
        points = [(center_x, center_y - size//2), 
                 (center_x + size//2, center_y + size//2),
                 (center_x - size//2, center_y + size//2)]
        pygame.draw.polygon(screen, HAZARD_RED, points)
        
        # Exclamation mark
        pygame.draw.circle(screen, YELLOW, (center_x, center_y + 3), 2)
        pygame.draw.line(screen, YELLOW, (center_x, center_y - 6), (center_x, center_y - 1), 2)
    
    def _draw_block(self, screen, x, y, row, col):
        """Draw dynamic block with pulsing animation."""
        owner = self.blocks.get((row, col), "Unknown")
        color = BLUE_DARK if "Player1" in owner or "Hamim" in owner else RED_DARK
        light_color = BLUE_LIGHT if "Player1" in owner or "Hamim" in owner else RED_LIGHT
        
        # Animated pulsing effect
        anim_frame = self.block_animations.get((row, col), 0)
        self.block_animations[(row, col)] = (anim_frame + 1) % BLOCK_ANIMATION_CYCLE
        pulse = math.sin(anim_frame / 5) * 1.2
        
        pygame.draw.rect(screen, color, 
                        (x+3-pulse, y+3-pulse, CELL_SIZE-6+pulse*2, CELL_SIZE-6+pulse*2), 
                        border_radius=4)
        pygame.draw.rect(screen, light_color, 
                        (x+3-pulse, y+3-pulse, CELL_SIZE-6+pulse*2, CELL_SIZE-6+pulse*2), 
                        2, border_radius=4)
        
        # X mark
        margin = 10
        pygame.draw.line(screen, WHITE, (x+margin, y+margin), 
                        (x+CELL_SIZE-margin, y+CELL_SIZE-margin), 2)
        pygame.draw.line(screen, WHITE, (x+CELL_SIZE-margin, y+margin), 
                        (x+margin, y+CELL_SIZE-margin), 2)
    
    def _draw_health_coin(self, screen, x, y, row, col):
        """Draw health coin with pulsing animation."""
        anim_frame = self.health_coin_animations.get((row, col), 0)
        self.health_coin_animations[(row, col)] = (anim_frame + 1) % HEALTH_COIN_ANIMATION_CYCLE
        
        # Pulsing effect
        pulse = math.sin(anim_frame / 10) * 2
        center_x = x + CELL_SIZE // 2
        center_y = y + CELL_SIZE // 2
        
        # Outer glow
        pygame.draw.circle(screen, (50, 200, 50), (center_x, center_y), 10 + pulse)
        # Main coin
        pygame.draw.circle(screen, GREEN, (center_x, center_y), 8 + pulse)
        # Inner highlight
        pygame.draw.circle(screen, (150, 255, 150), (center_x - 2, center_y - 2), 3)
        
        # Plus sign
        pygame.draw.line(screen, WHITE, (center_x, center_y - 4), (center_x, center_y + 4), 2)
        pygame.draw.line(screen, WHITE, (center_x - 4, center_y), (center_x + 4, center_y), 2)