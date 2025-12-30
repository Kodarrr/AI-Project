"""
AI Player Implementation
File: ai_player.py
"""
import pygame
import random
import math
from constants import *
from pathfinder import Pathfinder


class AIPlayer:
    """Enhanced AI with improved blocking strategy"""
    
    def __init__(self, name, start_pos, color, goal_pos, world, image_path=None, sounds=None):
        self.name = name
        self.pos = start_pos
        self.color = color
        self.goal = goal_pos
        self.world = world
        self.health = 100
        self.path = []
        self.finished = False
        self.steps = 0
        self.blocks_placed = 0
        self.opponent = None
        self.pathfinder = Pathfinder(world)
        self.block_cooldown = 0
        self.aggression = random.uniform(0.7, 0.9)
        self.blocked_positions = set()
        self.image = None
        self.image_path = image_path
        self.sounds = sounds or {}
        self.running_sound_playing = False
        
        # Load player image if provided
        if image_path:
            try:
                self.image = pygame.image.load(image_path)
                self.image = pygame.transform.scale(self.image, (CELL_SIZE - 6, CELL_SIZE - 6))
            except:
                print(f"Could not load image for {self.name}")
                self.image = None
        
        self.calculate_path()
        print(f"{self.name} initialized at {self.pos}, aggression: {self.aggression:.2f}")
    
    def set_opponent(self, opponent):
        """Set reference to opponent"""
        self.opponent = opponent
    
    def calculate_path(self):
        """Calculate optimal path to goal"""
        if not self.pos or not self.goal:
            print(f"{self.name}: ERROR - Invalid position or goal!")
            self.path = []
            return
            
        self.path = self.pathfinder.find_path(self.pos, self.goal)
        if self.path and len(self.path) > 0:
            hazards_in_path = sum(1 for pos in self.path if self.world.is_hazard(pos[0], pos[1]))
            print(f"{self.name}: Path {len(self.path)} steps, {hazards_in_path} hazards")
        else:
            print(f"{self.name}: WARNING - No path found!")
            self.path = []
    
    def should_block_opponent(self):
        """Decide whether to block opponent this turn"""
        if not self.opponent or not self.opponent.path:
            return False
        
        if self.block_cooldown > 0:
            self.block_cooldown -= 1
            return False
        
        my_distance = len(self.path) if self.path else 999
        opp_distance = len(self.opponent.path) if self.opponent.path else 999
        
        if opp_distance < my_distance - 3:
            return random.random() < self.aggression
        
        if abs(opp_distance - my_distance) <= 5:
            return random.random() < (self.aggression * 0.65)
        
        if my_distance < opp_distance - 2:
            return random.random() < (self.aggression * 0.25)
        
        return False
    
    def get_strategic_block_position(self):
        """Find optimal blocking position"""
        if not self.opponent or not self.opponent.path or len(self.opponent.path) <= 2:
            return None
        
        best_position = None
        best_score = -999999
        
        # opp_path_set = set(self.opponent.path)
        my_path_set = set(self.path) if self.path else set()
        
        search_range = min(11, len(self.opponent.path))
        
        for i in range(3, search_range):
            target_pos = self.opponent.path[i]
            
            if target_pos in self.blocked_positions:
                continue
            
            if (target_pos == self.pos or 
                target_pos == self.goal or 
                target_pos == self.opponent.pos or
                target_pos == self.opponent.goal):
                continue
            
            if not (0 <= target_pos[0] < self.world.rows and 0 <= target_pos[1] < self.world.cols):
                continue
            
            score = 0
            
            # Check if block would completely cut off opponent
            temp_grid_val = self.world.grid[target_pos[0]][target_pos[1]]
            if temp_grid_val in [0, 2]:
                self.world.grid[target_pos[0]][target_pos[1]] = 3
                safety_check_path = self.pathfinder.find_path(self.opponent.pos, self.opponent.goal)
                self.world.grid[target_pos[0]][target_pos[1]] = temp_grid_val
                
                if not safety_check_path or len(safety_check_path) == 0:
                    continue
            
            distance_factor = i
            if 4 <= i <= 7:
                score += 40
            elif i <= 3:
                score += 20
            else:
                score += 10
            
            neighbors = self.world.get_neighbors(target_pos)
            neighbor_count = len(neighbors)
            if neighbor_count <= 2:
                score += 100
            elif neighbor_count == 3:
                score += 50
            
            temp_blocked = self.world.grid[target_pos[0]][target_pos[1]]
            if temp_blocked in [0, 2]:
                self.world.grid[target_pos[0]][target_pos[1]] = 3
                new_opp_path = self.pathfinder.find_path(self.opponent.pos, self.opponent.goal)
                self.world.grid[target_pos[0]][target_pos[1]] = temp_blocked
                
                if new_opp_path and len(new_opp_path) > len(self.opponent.path):
                    score += (len(new_opp_path) - len(self.opponent.path)) * 15
            
            if target_pos in my_path_set:
                score -= 300
            
            if not self.world.is_hazard(target_pos[0], target_pos[1]):
                score += 25
            
            dist_to_opp_goal = abs(target_pos[0] - self.opponent.goal[0]) + abs(target_pos[1] - self.opponent.goal[1])
            score += max(0, 30 - dist_to_opp_goal)
            
            if score > best_score:
                best_score = score
                best_position = target_pos
        
        return best_position
    
    def try_block_opponent(self):
        """Try to place strategic block"""
        target_pos = self.get_strategic_block_position()
        
        if not target_pos:
            return False
        
        temp_grid_value = self.world.grid[target_pos[0]][target_pos[1]]
        self.world.grid[target_pos[0]][target_pos[1]] = 3
        
        test_path = self.pathfinder.find_path(self.opponent.pos, self.opponent.goal)
        
        self.world.grid[target_pos[0]][target_pos[1]] = temp_grid_value
        
        if not test_path or len(test_path) == 0:
            print(f">>> {self.name} CANCELLED block at {target_pos} - would completely block opponent!")
            return False
        
        if self.world.add_block(target_pos[0], target_pos[1], self.name):
            self.blocks_placed += 1
            self.blocked_positions.add(target_pos)
            self.block_cooldown = random.randint(2, 5)
            print(f">>> {self.name} placed BLOCK #{self.blocks_placed} at {target_pos}!")
            return True
        
        return False
    
    def move(self):
        """Execute one turn"""
        if self.finished:
            return
        
        self.calculate_path()
        
        if not self.path or len(self.path) == 0:
            print(f"{self.name} STUCK - No valid path!")
            self.finished = True
            return
        
        if self.should_block_opponent():
            if self.try_block_opponent():
                if self.opponent:
                    self.opponent.calculate_path()
                self.calculate_path()
                
                if not self.path or len(self.path) == 0:
                    print(f"{self.name} STUCK after blocking - No valid path!")
                    self.finished = True
                    return
        
        if len(self.path) > 1:
            next_pos = self.path[1]
        elif len(self.path) == 1:
            next_pos = self.path[0]
        else:
            print(f"{self.name} ERROR - Path became empty during move!")
            self.finished = True
            return
        
        if not (0 <= next_pos[0] < self.world.rows and 0 <= next_pos[1] < self.world.cols):
            print(f"ERROR: {self.name} next position {next_pos} out of bounds!")
            self.finished = True
            return
        
        if self.world.is_valid(next_pos[0], next_pos[1]):
            self.pos = next_pos
            self.steps += 1
            
            if self.world.collect_health_coin(self.pos[0], self.pos[1]):
                self.health = min(100, self.health + 10)
                print(f"💚 {self.name} collected HEALTH COIN! +10 HP (now {self.health})")
            
            if self.world.is_hazard(self.pos[0], self.pos[1]):
                damage = random.randint(15, 30)
                self.health -= damage
                print(f"!!! {self.name} hit HAZARD! -{damage} HP (now {self.health})")
            
            if self.pos == self.goal:
                self.finished = True
                print(f"\n{'='*60}")
                print(f"🏁 {self.name.upper()} REACHED GOAL!")
                print(f"   HP: {self.health} | Steps: {self.steps} | Blocks: {self.blocks_placed}")
                print(f"{'='*60}\n")
            
            if self.health <= 0:
                self.finished = True
                self.health = 0
                print(f"💀 {self.name} eliminated!")
        else:
            print(f"!!! {self.name} path blocked at {next_pos}!")
    
    def draw(self, screen):
        """Draw player"""
        row, col = self.pos
        x = col * CELL_SIZE + CELL_SIZE // 2
        y = row * CELL_SIZE + CELL_SIZE // 2
        
        pulse = math.sin(pygame.time.get_ticks() / 300) * 1.5
        
        # Shadow
        pygame.draw.circle(screen, (50, 50, 50), (x+2, y+2), CELL_SIZE // 3 + 1)
        
        if self.image:
            # Draw circular player image
            image_rect = self.image.get_rect(center=(x, y))
            
            # Create circular mask
            temp_surface = pygame.Surface((CELL_SIZE - 6, CELL_SIZE - 6), pygame.SRCALPHA)
            pygame.draw.circle(temp_surface, (255, 255, 255), 
                             (CELL_SIZE // 2 - 3, CELL_SIZE // 2 - 3), 
                             CELL_SIZE // 3 + pulse)
            
            temp_surface.blit(self.image, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            
            screen.blit(temp_surface, (image_rect.x, image_rect.y))
            pygame.draw.circle(screen, self.color, (x, y), CELL_SIZE // 3 + pulse, 2)
        else:
            # Default circle
            pygame.draw.circle(screen, self.color, (x, y), CELL_SIZE // 3 + pulse)
            pygame.draw.circle(screen, WHITE, (x, y), CELL_SIZE // 3 + pulse, 2)
            
            name_text = pygame.font.SysFont('Segoe UI', 14, bold=True).render(self.name[0], True, WHITE)
            name_rect = name_text.get_rect(center=(x, y))
            screen.blit(name_text, name_rect)
        
        # Health bar
        bar_width = CELL_SIZE - 4
        bar_height = 4
        bar_x = col * CELL_SIZE + 2
        bar_y = row * CELL_SIZE + 2
        
        pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height), border_radius=2)
        
        health_width = int(bar_width * max(0, self.health) / 100)
        color = GREEN if self.health > 60 else (YELLOW if self.health > 30 else RED)
        pygame.draw.rect(screen, color, (bar_x, bar_y, health_width, bar_height), border_radius=2)
    
    def draw_path(self, screen):
        """Draw planned path"""
        if not self.path or len(self.path) <= 1:
            return
        
        points = []
        for pos in self.path:
            row, col = pos
            x = col * CELL_SIZE + CELL_SIZE // 2
            y = row * CELL_SIZE + CELL_SIZE // 2
            points.append((x, y))
        
        if len(points) > 1:
            light_color = tuple(min(255, c + 80) for c in self.color)
            pygame.draw.lines(screen, light_color, False, points, 3)
            pygame.draw.lines(screen, self.color, False, points, 2)
        
        for i, (x, y) in enumerate(points):
            if i > 0:
                pygame.draw.circle(screen, self.color, (x, y), 3)
                pygame.draw.circle(screen, WHITE, (x, y), 3, 1)