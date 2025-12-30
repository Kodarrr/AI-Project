"""
Position Generator for Fair Game Setup
File: position_generator.py
Author: AI Battle Arena
Description: Generates fair starting positions and goals ensuring equal path lengths
"""
import random
from pathfinder import Pathfinder
from constants import *


class PositionGenerator:
    """
    Generates fair starting positions and goal positions for tournaments.
    
    Ensures that:
    - Both players have equal (or nearly equal) path lengths to goal
    - Positions are valid and reachable
    - Minimum distance requirements are met
    - No starting positions on hazards or obstacles
    
    Attributes:
        world: GridWorld object representing the game environment
        pathfinder: Pathfinder object for path validation
    """
    
    def __init__(self, world):
        """
        Initialize position generator with a world.
        
        Args:
            world: GridWorld object that provides grid information
        """
        self.world = world
        self.pathfinder = Pathfinder(world)
    
    def get_random_valid_position(self, exclude_positions=None):
        """
        Get a random valid position that's walkable and not a hazard.
        
        Tries up to 1000 times to find a valid position. This ensures we
        eventually find a position even in densely populated grids.
        
        Args:
            exclude_positions (set, optional): Positions to avoid. Defaults to None.
            
        Returns:
            tuple: (row, col) position, or None if no valid position found
        """
        if exclude_positions is None:
            exclude_positions = set()
        
        attempts = 0
        max_attempts = 1000
        
        while attempts < max_attempts:
            # Generate random position within grid bounds
            row = random.randint(0, self.world.rows - 1)
            col = random.randint(0, self.world.cols - 1)
            
            # Check if position meets all requirements
            if (row, col) not in exclude_positions:
                # Must be walkable and not a hazard (safe starting position)
                if self.world.is_valid(row, col) and not self.world.is_hazard(row, col):
                    return (row, col)
            
            attempts += 1
        
        # Could not find valid position after max attempts
        return None
    
    def generate_fair_positions(self, min_distance=MIN_DISTANCE_BETWEEN_PLAYERS):
        """
        Generate fair starting positions and goal with guaranteed valid paths.
        
        This method ensures fairness by:
        1. Placing players far apart (min_distance requirement)
        2. Finding a goal equidistant from both players (±5 cells tolerance)
        3. Validating all paths exist and are reachable
        4. Using actual pathfinding distances, not straight-line distance
        
        Algorithm:
        1. Generate two random starting positions
        2. Ensure they're far enough apart
        3. Try multiple goal candidates and find the most fair one
        4. Fair = smallest difference in actual path lengths
        
        Args:
            min_distance (int, optional): Minimum Manhattan distance between players.
                                         Defaults to MIN_DISTANCE_BETWEEN_PLAYERS.
        
        Returns:
            tuple: (pos1, pos2, goal) where each is a (row, col) tuple
                   Returns default positions if generation fails
        """
        max_attempts = MAX_POSITION_ATTEMPTS
        
        for attempt in range(max_attempts):
            # ================================================================
            # STEP 1: Generate two starting positions
            # ================================================================
            pos1 = self.get_random_valid_position()
            if not pos1:
                continue
            
            pos2 = self.get_random_valid_position(exclude_positions={pos1})
            if not pos2:
                continue
            
            # ================================================================
            # STEP 2: Ensure starting positions are far enough apart
            # ================================================================
            if self.world.manhattan_distance(pos1, pos2) < min_distance:
                continue
            
            # ================================================================
            # STEP 3: Find fair goal position
            # ================================================================
            best_goal = None
            best_fairness = float('inf')  # Lower is better
            best_dist1 = 0
            best_dist2 = 0
            
            # Try multiple goal candidates to find the fairest one
            for _ in range(MAX_GOAL_CANDIDATES):
                goal_candidate = self.get_random_valid_position(exclude_positions={pos1, pos2})
                if not goal_candidate:
                    continue
                
                # Calculate actual path distances using pathfinding
                path1 = self.pathfinder.find_path(pos1, goal_candidate)
                path2 = self.pathfinder.find_path(pos2, goal_candidate)
                
                # CRITICAL: Both paths must exist
                if not path1 or not path2:
                    continue
                
                dist1 = len(path1)
                dist2 = len(path2)
                
                # Check minimum distance requirement
                if dist1 < min_distance or dist2 < min_distance:
                    continue
                
                # Calculate fairness (how close the distances are)
                # Perfect fairness = 0 (equal distances)
                fairness = abs(dist1 - dist2)
                
                # ========================================================
                # Perfect or near-perfect fairness found!
                # ========================================================
                if fairness <= 2:
                    self._log_position_generation(attempt + 1, pos1, pos2, goal_candidate, 
                                                 dist1, dist2, fairness)
                    return pos1, pos2, goal_candidate
                
                # Track best option found so far
                if fairness < best_fairness:
                    best_fairness = fairness
                    best_goal = goal_candidate
                    best_dist1 = dist1
                    best_dist2 = dist2
            
            # ================================================================
            # STEP 4: Use best goal if reasonably fair
            # ================================================================
            if best_goal and best_fairness <= 5:
                self._log_position_generation(attempt + 1, pos1, pos2, best_goal, 
                                             best_dist1, best_dist2, best_fairness)
                return pos1, pos2, best_goal
        
        # ====================================================================
        # FALLBACK: Use default positions if generation fails
        # ====================================================================
        print("Warning: Could not generate fair positions, using defaults")
        return (19, 2), (19, 27), (2, 15)
    
    def _log_position_generation(self, attempt, pos1, pos2, goal, dist1, dist2, fairness):
        """
        Log position generation information.
        
        Args:
            attempt (int): Attempt number
            pos1 (tuple): Player 1 starting position
            pos2 (tuple): Player 2 starting position
            goal (tuple): Goal position
            dist1 (int): Path distance for player 1
            dist2 (int): Path distance for player 2
            fairness (int): Fairness score (difference in distances)
        """
        print(f"\n{'='*70}")
        print(f"POSITION GENERATION (Attempt {attempt})")
        print(f"{'='*70}")
        print(f"  Player 1: {pos1} -> Goal: {goal}")
        print(f"    Path distance: {dist1} cells")
        print(f"  Player 2: {pos2} -> Goal: {goal}")
        print(f"    Path distance: {dist2} cells")
        print(f"  Fairness: ±{fairness} cells difference")
        print(f"  Status: PATHS VALIDATED ✓")
        print(f"{'='*70}\n")
    
    def validate_positions(self, pos1, pos2, goal):
        """
        Validate that positions are fair and reachable.
        
        Args:
            pos1 (tuple): Player 1 starting position
            pos2 (tuple): Player 2 starting position
            goal (tuple): Goal position
            
        Returns:
            dict: Validation results with keys:
                  - 'valid' (bool): True if all positions are valid
                  - 'path1_length' (int): Length of path1
                  - 'path2_length' (int): Length of path2
                  - 'fairness' (int): Difference in path lengths
        """
        # Check if all positions are valid
        if not self.world.is_valid(pos1[0], pos1[1]):
            return {'valid': False, 'error': 'Player 1 position invalid'}
        if not self.world.is_valid(pos2[0], pos2[1]):
            return {'valid': False, 'error': 'Player 2 position invalid'}
        if not self.world.is_valid(goal[0], goal[1]):
            return {'valid': False, 'error': 'Goal position invalid'}
        
        # Check if paths exist
        path1 = self.pathfinder.find_path(pos1, goal)
        path2 = self.pathfinder.find_path(pos2, goal)
        
        if not path1:
            return {'valid': False, 'error': 'No path from Player 1 to goal'}
        if not path2:
            return {'valid': False, 'error': 'No path from Player 2 to goal'}
        
        # Calculate fairness
        dist1 = len(path1)
        dist2 = len(path2)
        fairness = abs(dist1 - dist2)
        
        return {
            'valid': True,
            'path1_length': dist1,
            'path2_length': dist2,
            'fairness': fairness
        }
    
    def get_safe_spawn_zones(self):
        """
        Get lists of safe spawn zones (areas without hazards or obstacles).
        
        Returns:
            list: List of (row, col) tuples representing safe positions
        """
        safe_zones = []
        
        for row in range(self.world.rows):
            for col in range(self.world.cols):
                if (self.world.is_valid(row, col) and 
                    not self.world.is_hazard(row, col)):
                    safe_zones.append((row, col))
        
        return safe_zones
    
    def get_position_statistics(self):
        """
        Get statistics about valid positions in the grid.
        
        Returns:
            dict: Statistics including:
                  - total_cells: Total grid cells
                  - walkable_cells: Number of walkable cells
                  - safe_cells: Walkable cells without hazards
                  - hazard_cells: Number of hazards
                  - obstacle_cells: Number of obstacles
        """
        total = self.world.rows * self.world.cols
        walkable = 0
        safe = 0
        hazards = len(self.world.hazards)
        obstacles = 0
        
        for row in range(self.world.rows):
            for col in range(self.world.cols):
                if self.world.is_valid(row, col):
                    walkable += 1
                    if not self.world.is_hazard(row, col):
                        safe += 1
                if self.world.grid[row][col] == OBSTACLE:
                    obstacles += 1
        
        return {
            'total_cells': total,
            'walkable_cells': walkable,
            'safe_cells': safe,
            'hazard_cells': hazards,
            'obstacle_cells': obstacles,
            'walkable_percentage': (walkable / total) * 100,
            'safe_percentage': (safe / total) * 100
        }