"""
Main Game Controller
File: main.py

Run this file to start the game!
"""
import pygame
import math
from constants import *
from grid_world import GridWorld
from ai_player import AIPlayer
from position_generator import PositionGenerator
from fuzzy_logic import FuzzyLogicRater
from pathfinder import Pathfinder
from menu_ui import MenuUI
import os

pygame.init()

# Initialize display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Battle Arena - Tournament Mode")
clock = pygame.time.Clock()

# Fonts
font_small = pygame.font.SysFont('Segoe UI', 12)
font_medium = pygame.font.SysFont('Segoe UI', 14, bold=True)
font_large = pygame.font.SysFont('Segoe UI', 28, bold=True)
font_title = pygame.font.SysFont('Segoe UI', 18, bold=True)
font_huge = pygame.font.SysFont('Segoe UI', 42, bold=True)


class Game:
    """Main game controller with tournament mode"""
    
    def __init__(self, player1_name, player2_name, player1_image=None, player2_image=None, sounds=None, background=None):
        self.world = GridWorld(GRID_ROWS, GRID_COLS)
        self.world.create_world()
        
        self.player1_name = player1_name
        self.player2_name = player2_name
        self.player1_image = player1_image
        self.player2_image = player2_image
        self.sounds = sounds or {}
        self.background = background
        
        # Start background music in loop
        self.start_background_music()
        
        self.tournament_mode = True
        self.total_rounds = 3
        self.current_round = 0
        self.player1_wins = 0
        self.player2_wins = 0
        self.draws = 0
        self.tournament_complete = False
        
        self.round_stats = []
        self.fuzzy_rater = FuzzyLogicRater()
        self.position_generator = PositionGenerator(self.world)
        
        self.optimal_path_player1 = 0
        self.optimal_path_player2 = 0
        
        self.setup_new_round()
        
        self.running = True
        self.paused = False
        self.game_over = False
        self.turn = 0
        
        print("\n" + "="*60)
        print("AI BATTLE ARENA - TOURNAMENT MODE")
        print("="*60)
        print(f"Grid: {GRID_ROWS}x{GRID_COLS}")
        print(f"Players: {player1_name} vs {player2_name}")
        print(f"Playing {self.total_rounds} rounds!")
        print("="*60 + "\n")
    
    def start_background_music(self):
        """Start the background music in a loop"""
        try:
            music_path = 'Sounds/sound.mp3'
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(0.6)  # Set volume to 60%
                pygame.mixer.music.play(-1)  # -1 means loop indefinitely
                print("✓ Background music started in loop")
            else:
                print("✗ Background music file not found")
        except Exception as e:
            print(f"✗ Error starting background music: {e}")
    
    def stop_background_music(self):
        """Stop the background music"""
        try:
            pygame.mixer.music.stop()
        except:
            pass
    
    def setup_new_round(self):
        """Setup a new round"""
        self.current_round += 1
        print(f"\n{'='*60}")
        print(f"ROUND {self.current_round} of {self.total_rounds}")
        print(f"{'='*60}")
        
        self.world.create_world()
        
        start_p1, start_p2, goal_pos = self.position_generator.generate_fair_positions(min_distance=20)
        
        self.start_player1 = start_p1
        self.start_player2 = start_p2
        self.goal_pos = goal_pos
        
        pathfinder = Pathfinder(self.world)
        optimal_p1_path = pathfinder.find_path(start_p1, goal_pos)
        optimal_p2_path = pathfinder.find_path(start_p2, goal_pos)
        
        self.optimal_path_player1 = len(optimal_p1_path) if optimal_p1_path else 999
        self.optimal_path_player2 = len(optimal_p2_path) if optimal_p2_path else 999
        
        print(f"Optimal paths - {self.player1_name}: {self.optimal_path_player1}, {self.player2_name}: {self.optimal_path_player2}")
        
        self.player1 = AIPlayer(self.player1_name, self.start_player1, BLUE, self.goal_pos, self.world, self.player1_image, self.sounds)
        self.player2 = AIPlayer(self.player2_name, self.start_player2, RED, self.goal_pos, self.world, self.player2_image, self.sounds)
        
        self.player1.set_opponent(self.player2)
        self.player2.set_opponent(self.player1)
        
        self.winner = None
        self.game_over = False
        self.turn = 0
    
    def reset(self):
        """Reset entire tournament"""
        self.current_round = 0
        self.player1_wins = 0
        self.player2_wins = 0
        self.draws = 0
        self.tournament_complete = False
        self.round_stats = []
        self.setup_new_round()
        self.paused = False
        print("\n" + "="*60)
        print("TOURNAMENT RESET")
        print("="*60 + "\n")
    
    def update(self):
        """Update game state"""
        if self.tournament_complete or self.paused:
            return
        
        if self.game_over:
            return
        
        self.turn += 1
        print(f"\n--- ROUND {self.current_round} - TURN {self.turn} ---")
        
        if not self.player1.finished:
            self.player1.move()
        
        if not self.player2.finished:
            self.player2.move()
        
        # Check winners
        p1_just_finished = self.player1.finished and self.player1.pos == self.player1.goal and self.player1.health > 0
        p2_just_finished = self.player2.finished and self.player2.pos == self.player2.goal and self.player2.health > 0
        
        if p1_just_finished and p2_just_finished and not self.winner:
            self.winner = "Draw"
            self.draws += 1
            self.game_over = True
        elif p1_just_finished and not self.winner:
            self.winner = self.player1_name
            self.player1_wins += 1
            self.game_over = True
        elif p2_just_finished and not self.winner:
            self.winner = self.player2_name
            self.player2_wins += 1
            self.game_over = True
        
        # Check elimination
        if self.player1.finished and self.player2.finished and not self.winner:
            if self.player1.health <= 0 and self.player2.health <= 0:
                p1_dist = abs(self.player1.pos[0] - self.player1.goal[0]) + abs(self.player1.pos[1] - self.player1.goal[1])
                p2_dist = abs(self.player2.pos[0] - self.player2.goal[0]) + abs(self.player2.pos[1] - self.player2.goal[1])
                
                if p1_dist < p2_dist:
                    self.winner = self.player1_name
                    self.player1_wins += 1
                elif p2_dist < p1_dist:
                    self.winner = self.player2_name
                    self.player2_wins += 1
                else:
                    self.winner = "Draw"
                    self.draws += 1
            elif self.player1.health > 0 and self.player2.health <= 0:
                self.winner = self.player1_name
                self.player1_wins += 1
            elif self.player2.health > 0 and self.player1.health <= 0:
                self.winner = self.player2_name
                self.player2_wins += 1
            elif self.player1.health > self.player2.health:
                self.winner = self.player1_name
                self.player1_wins += 1
            elif self.player2.health > self.player1.health:
                self.winner = self.player2_name
                self.player2_wins += 1
            else:
                if self.player1.steps < self.player2.steps:
                    self.winner = self.player1_name
                    self.player1_wins += 1
                elif self.player2.steps < self.player1.steps:
                    self.winner = self.player2_name
                    self.player2_wins += 1
                else:
                    self.winner = "Draw"
                    self.draws += 1
            self.game_over = True
        
        # Tournament completion check
        if self.game_over:
            p1_reached = self.player1.pos == self.player1.goal and self.player1.health > 0
            p2_reached = self.player2.pos == self.player2.goal and self.player2.health > 0
            
            p1_rating = self.fuzzy_rater.rate_performance(
                cells_traversed=self.player1.steps,
                optimal_path_length=self.optimal_path_player1,
                blocks_received=self.player2.blocks_placed,
                final_health=self.player1.health,
                reached_goal=p1_reached
            )
            
            p2_rating = self.fuzzy_rater.rate_performance(
                cells_traversed=self.player2.steps,
                optimal_path_length=self.optimal_path_player2,
                blocks_received=self.player1.blocks_placed,
                final_health=self.player2.health,
                reached_goal=p2_reached
            )
            
            round_data = {
                'round_number': self.current_round,
                'winner': self.winner,
                'player1_cells': self.player1.steps,
                'player2_cells': self.player2.steps,
                'player1_optimal': self.optimal_path_player1,
                'player2_optimal': self.optimal_path_player2,
                'player1_health': self.player1.health,
                'player2_health': self.player2.health,
                'player1_blocks': self.player1.blocks_placed,
                'player2_blocks': self.player2.blocks_placed,
                'player1_reached': p1_reached,
                'player2_reached': p2_reached,
                'player1_rating': p1_rating['rating'],
                'player2_rating': p2_rating['rating'],
                'player1_rating_confidence': p1_rating['confidence'],
                'player2_rating_confidence': p2_rating['confidence'],
                'player1_efficiency': p1_rating['efficiency'],
                'player2_efficiency': p2_rating['efficiency'],
            }
            self.round_stats.append(round_data)
            
            print(f"\n{'='*60}")
            print(f"ROUND {self.current_round} COMPLETE!")
            print(f"Winner: {self.winner}")
            print(f"{self.player1_name}: {self.player1.steps} cells, {self.player1.health} HP")
            print(f"  Performance: {round_data['player1_rating']} ({round_data['player1_efficiency']:.1f}% efficient)")
            print(f"{self.player2_name}: {self.player2.steps} cells, {self.player2.health} HP")
            print(f"  Performance: {round_data['player2_rating']} ({round_data['player2_efficiency']:.1f}% efficient)")
            print(f"Score: {self.player1_name} {self.player1_wins} - {self.player2_wins} {self.player2_name} (Draws: {self.draws})")
            print(f"{'='*60}\n")
            
            if self.current_round >= self.total_rounds:
                self.tournament_complete = True
                
                if self.player1_wins > self.player2_wins:
                    overall_winner = self.player1_name.upper()
                elif self.player2_wins > self.player1_wins:
                    overall_winner = self.player2_name.upper()
                else:
                    overall_winner = "TIE"
                
                print(f"\n{'='*60}")
                print(f"🏆 TOURNAMENT COMPLETE! 🏆")
                print(f"Champion: {overall_winner}")
                print(f"Final Score: {self.player1_name} {self.player1_wins} - {self.player2_wins} {self.player2_name}")
                print(f"{'='*60}\n")
    
    def draw(self, screen):
        """Draw everything"""
        screen.fill(WHITE)
        
        if not self.tournament_complete:
            self.world.draw(screen)
            
            # Draw goal
            goal_row, goal_col = self.goal_pos
            goal_x = goal_col * CELL_SIZE
            goal_y = goal_row * CELL_SIZE
            pulse = math.sin(pygame.time.get_ticks() / 500) * 2
            
            pygame.draw.rect(screen, GOLD, (goal_x+3-pulse, goal_y+3-pulse, CELL_SIZE-6+pulse*2, CELL_SIZE-6+pulse*2), border_radius=6)
            pygame.draw.rect(screen, YELLOW, (goal_x+3-pulse, goal_y+3-pulse, CELL_SIZE-6+pulse*2, CELL_SIZE-6+pulse*2), 2, border_radius=6)
            
            star_center = (goal_x + CELL_SIZE//2, goal_y + CELL_SIZE//2)
            pygame.draw.circle(screen, WHITE, star_center, 6)
            goal_text = font_small.render("★", True, GOLD)
            goal_rect = goal_text.get_rect(center=star_center)
            screen.blit(goal_text, goal_rect)
            
            self.player1.draw_path(screen)
            self.player2.draw_path(screen)
            self.player1.draw(screen)
            self.player2.draw(screen)
            
            self.draw_info_panel(screen)
        else:
            self.draw_tournament_summary(screen)
    
    def draw_tournament_summary(self, screen):
        """Draw tournament summary with detailed fuzzy logic analysis"""
        # Draw background image if available
        if self.background:
            screen.blit(self.background, (0, 0))
            # Add darker overlay for better text visibility
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(230)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))
        else:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(250)
            overlay.fill(VERY_DARK_GRAY)
            screen.blit(overlay, (0, 0))
        
        if self.player1_wins > self.player2_wins:
            champion = self.player1_name.upper()
            champion_color = BLUE_LIGHT
        elif self.player2_wins > self.player1_wins:
            champion = self.player2_name.upper()
            champion_color = RED_LIGHT
        else:
            champion = "TIE"
            champion_color = GOLD
        
        y_pos = 30
        title = font_huge.render("🏆 TOURNAMENT COMPLETE 🏆", True, GOLD)
        title_rect = title.get_rect(center=(WIDTH // 2, y_pos))
        screen.blit(title, title_rect)
        
        y_pos += 60
        if champion != "TIE":
            champion_text = font_large.render(f"{champion} WINS!", True, champion_color)
        else:
            champion_text = font_large.render("IT'S A TIE!", True, champion_color)
        champion_rect = champion_text.get_rect(center=(WIDTH // 2, y_pos))
        
        glow_rect = champion_rect.inflate(40, 20)
        pygame.draw.rect(screen, (champion_color[0]//3, champion_color[1]//3, champion_color[2]//3), glow_rect, border_radius=10)
        pygame.draw.rect(screen, champion_color, glow_rect, 3, border_radius=10)
        screen.blit(champion_text, champion_rect)
        
        y_pos += 50
        final_score = font_medium.render(f"Final Score: {self.player1_wins} - {self.player2_wins} (Draws: {self.draws})", True, WHITE)
        final_rect = final_score.get_rect(center=(WIDTH // 2, y_pos))
        screen.blit(final_score, final_rect)
        
        # ===== FUZZY LOGIC DETAILED BREAKDOWN =====
        y_pos += 40
        fuzzy_title = font_title.render("━━━ FUZZY LOGIC PERFORMANCE ANALYSIS ━━━", True, PURPLE)
        fuzzy_rect = fuzzy_title.get_rect(center=(WIDTH // 2, y_pos))
        screen.blit(fuzzy_title, fuzzy_rect)
        
        y_pos += 35
        
        # Draw detailed round analysis
        for round_data in self.round_stats:
            y_pos = self.draw_round_fuzzy_detail(screen, round_data, y_pos)
        
        # Overall Tournament Performance Summary
        y_pos += 15
        self.draw_overall_fuzzy_summary(screen, y_pos)
        
        # Footer
        y_pos = HEIGHT - 35
        footer_text = "Press R to play again  •  Press Q to quit"
        footer = font_small.render(footer_text, True, LIGHT_GRAY)
        footer_rect = footer.get_rect(center=(WIDTH // 2, y_pos))
        screen.blit(footer, footer_rect)
    
    def draw_round_fuzzy_detail(self, screen, round_data, y_start):
        """Draw detailed fuzzy logic analysis for a single round"""
        round_num = round_data['round_number']
        winner = round_data['winner']
        
        # Round header with winner icon
        if winner == self.player1_name:
            winner_icon = "🔵"
            winner_color = BLUE_LIGHT
        elif winner == self.player2_name:
            winner_icon = "🔴"
            winner_color = RED_LIGHT
        else:
            winner_icon = "⚖️"
            winner_color = YELLOW
        
        # Round panel background
        panel_width = WIDTH - 100
        panel_height = 100
        panel_x = 50
        panel_y = y_start
        
        panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (40, 40, 60, 200), panel_surf.get_rect(), border_radius=12)
        pygame.draw.rect(panel_surf, winner_color, panel_surf.get_rect(), 2, border_radius=12)
        screen.blit(panel_surf, (panel_x, panel_y))
        
        # Round title
        round_title = font_medium.render(f"Round {round_num}: {winner_icon} {winner} Wins", True, winner_color)
        screen.blit(round_title, (panel_x + 15, panel_y + 10))
        
        # Player 1 Performance
        y_offset = panel_y + 35
        self.draw_player_fuzzy_stats(screen, panel_x + 15, y_offset, 
                                     self.player1_name, round_data, 'player1', BLUE_LIGHT)
        
        # Player 2 Performance  
        y_offset = panel_y + 60
        self.draw_player_fuzzy_stats(screen, panel_x + 15, y_offset,
                                     self.player2_name, round_data, 'player2', RED_LIGHT)
        
        return panel_y + panel_height + 12
    
    def draw_player_fuzzy_stats(self, screen, x, y, player_name, round_data, player_key, color):
        """Draw individual player fuzzy logic statistics"""
        # Player name
        name_text = font_small.render(f"{player_name}:", True, color)
        screen.blit(name_text, (x, y))
        
        x_offset = x + 120
        
        # Efficiency
        efficiency = round_data[f'{player_key}_efficiency']
        eff_color = GREEN if efficiency > 70 else (YELLOW if efficiency > 50 else RED)
        eff_text = font_small.render(f"Efficiency: {efficiency:.1f}%", True, eff_color)
        screen.blit(eff_text, (x_offset, y))
        
        x_offset += 160
        
        # Performance Rating
        rating = round_data[f'{player_key}_rating']
        confidence = round_data[f'{player_key}_rating_confidence']
        
        if rating == "LEGENDARY":
            rating_icon = "⭐"
            rating_color = GOLD
            rating_display = "LEGENDARY"
        elif rating == "ONE_SIDED":
            rating_icon = "✗"
            rating_color = RED
            rating_display = "ONE-SIDED"
        else:
            rating_icon = "◆"
            rating_color = BLUE_LIGHT
            rating_display = "NORMAL"
        
        rating_text = font_small.render(f"{rating_icon} {rating_display} ({confidence:.2f})", True, rating_color)
        screen.blit(rating_text, (x_offset, y))
        
        x_offset += 220
        
        # Stats summary
        cells = round_data[f'{player_key}_cells']
        health = round_data[f'{player_key}_health']
        blocks = round_data[f'{player_key}_blocks']
        
        stats_text = font_small.render(f"Steps: {cells} | HP: {health} | Blocks: {blocks}", True, LIGHT_GRAY)
        screen.blit(stats_text, (x_offset, y))
    
    def draw_overall_fuzzy_summary(self, screen, y_start):
        """Draw overall tournament fuzzy logic summary with visualization"""
        y_pos = y_start
        
        # Calculate overall statistics
        p1_total_eff = sum(r['player1_efficiency'] for r in self.round_stats) / len(self.round_stats)
        p2_total_eff = sum(r['player2_efficiency'] for r in self.round_stats) / len(self.round_stats)
        
        p1_legendary = sum(1 for r in self.round_stats if r['player1_rating'] == 'LEGENDARY')
        p2_legendary = sum(1 for r in self.round_stats if r['player2_rating'] == 'LEGENDARY')
        
        p1_avg_health = sum(r['player1_health'] for r in self.round_stats) / len(self.round_stats)
        p2_avg_health = sum(r['player2_health'] for r in self.round_stats) / len(self.round_stats)
        
        # Summary panel
        panel_width = WIDTH - 100
        panel_height = 120
        panel_x = 50
        
        panel_surf = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (60, 30, 80, 200), panel_surf.get_rect(), border_radius=12)
        pygame.draw.rect(panel_surf, PURPLE, panel_surf.get_rect(), 3, border_radius=12)
        screen.blit(panel_surf, (panel_x, y_pos))
        
        # Title
        summary_title = font_medium.render("📊 OVERALL TOURNAMENT PERFORMANCE", True, PURPLE)
        screen.blit(summary_title, (panel_x + 15, y_pos + 10))
        
        # Player 1 overall
        y_offset = y_pos + 40
        p1_summary = font_small.render(
            f"{self.player1_name}: Avg Efficiency {p1_total_eff:.1f}% | {p1_legendary} Legendary | Avg HP {p1_avg_health:.0f}",
            True, BLUE_LIGHT
        )
        screen.blit(p1_summary, (panel_x + 15, y_offset))
        
        # Player 1 performance bar
        y_offset += 18
        self.draw_performance_bar(screen, panel_x + 15, y_offset, p1_total_eff, BLUE_LIGHT)
        
        # Player 2 overall
        y_offset += 25
        p2_summary = font_small.render(
            f"{self.player2_name}: Avg Efficiency {p2_total_eff:.1f}% | {p2_legendary} Legendary | Avg HP {p2_avg_health:.0f}",
            True, RED_LIGHT
        )
        screen.blit(p2_summary, (panel_x + 15, y_offset))
        
        # Player 2 performance bar
        y_offset += 18
        self.draw_performance_bar(screen, panel_x + 15, y_offset, p2_total_eff, RED_LIGHT)
    
    def draw_performance_bar(self, screen, x, y, efficiency, color):
        """Draw a visual performance bar based on efficiency"""
        bar_width = 400
        bar_height = 12
        
        # Background
        pygame.draw.rect(screen, (50, 50, 50), (x, y, bar_width, bar_height), border_radius=6)
        
        # Filled portion
        fill_width = int(bar_width * (efficiency / 100))
        
        # Color based on efficiency
        if efficiency > 80:
            fill_color = GREEN
        elif efficiency > 60:
            fill_color = YELLOW
        else:
            fill_color = RED
        
        pygame.draw.rect(screen, fill_color, (x, y, fill_width, bar_height), border_radius=6)
        pygame.draw.rect(screen, color, (x, y, bar_width, bar_height), 2, border_radius=6)
        
        # Percentage text
        perc_text = font_small.render(f"{efficiency:.1f}%", True, WHITE)
        screen.blit(perc_text, (x + bar_width + 10, y - 3))
    
    def draw_info_panel(self, screen):
        """Draw info panel"""
        panel_y = GRID_ROWS * CELL_SIZE
        
        pygame.draw.rect(screen, VERY_DARK_GRAY, (0, panel_y, WIDTH, 180))
        pygame.draw.line(screen, GOLD, (0, panel_y), (WIDTH, panel_y), 3)
        
        y_offset = panel_y + 15
        
        if not self.tournament_complete:
            title_text = font_title.render(f"TOURNAMENT - ROUND {self.current_round}/{self.total_rounds}", True, GOLD)
        else:
            title_text = font_title.render("TOURNAMENT COMPLETE!", True, GOLD)
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, y_offset))
        
        score_text = font_medium.render(f"Score: {self.player1_name} {self.player1_wins} - {self.player2_wins} {self.player2_name}  |  Draws: {self.draws}", True, WHITE)
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, y_offset + 25))
        
        y_offset += 55
        
        if not self.tournament_complete:
            p1_text = f"{self.player1_name}  HP: {self.player1.health}  Steps: {self.player1.steps}  Blocks: {self.player1.blocks_placed}"
            if self.player1.finished and self.player1.health > 0:
                p1_text += "  ✓"
            text_surface = font_medium.render(p1_text, True, BLUE_LIGHT)
            screen.blit(text_surface, (15, y_offset))
            
            p2_text = f"{self.player2_name}  HP: {self.player2.health}  Steps: {self.player2.steps}  Blocks: {self.player2.blocks_placed}"
            if self.player2.finished and self.player2.health > 0:
                p2_text += "  ✓"
            text_surface = font_medium.render(p2_text, True, RED_LIGHT)
            screen.blit(text_surface, (15, y_offset + 30))
            
            turn_text = font_medium.render(f"Turn: {self.turn}", True, WHITE)
            screen.blit(turn_text, (15, y_offset + 65))
        
        legend_y = panel_y + 140
        legend_items = [(ORANGE, "Hazard"), (PURPLE, "Block"), (DARK_GRAY, "Wall"), (GREEN, "Health+"), (GOLD, "Goal")]
        
        x_pos = 15
        for color, label in legend_items:
            pygame.draw.rect(screen, color, (x_pos, legend_y, 16, 16), border_radius=2)
            text = font_small.render(label, True, LIGHT_GRAY)
            screen.blit(text, (x_pos + 22, legend_y + 2))
            x_pos += 95
        
        controls_text = "SPACE: Pause  |  R: Restart  |  Q: Quit"
        text_surface = font_small.render(controls_text, True, LIGHT_GRAY)
        screen.blit(text_surface, (WIDTH - text_surface.get_width() - 15, legend_y + 2))
        
        if self.winner and not self.tournament_complete:
            winner_color = BLUE_LIGHT if self.winner == self.player1_name else (RED_LIGHT if self.winner == self.player2_name else GOLD)
            winner_text = f"🏁 {self.winner.upper()} WINS ROUND {self.current_round}! 🏁" if self.winner != "Draw" else "⚔️ DRAW ⚔️"
            text_surface = font_large.render(winner_text, True, winner_color)
            text_rect = text_surface.get_rect(center=(WIDTH // 2, panel_y // 2))
            
            bg_rect = text_rect.inflate(50, 25)
            pygame.draw.rect(screen, VERY_DARK_GRAY, bg_rect, border_radius=8)
            pygame.draw.rect(screen, winner_color, bg_rect, 3, border_radius=8)
            screen.blit(text_surface, text_rect)
        
        if self.paused:
            pause_text = "⏸ PAUSED"
            text_surface = font_large.render(pause_text, True, YELLOW)
            text_rect = text_surface.get_rect(center=(WIDTH // 2, panel_y // 2))
            bg_rect = text_rect.inflate(40, 20)
            pygame.draw.rect(screen, VERY_DARK_GRAY, bg_rect, border_radius=8)
            pygame.draw.rect(screen, YELLOW, bg_rect, 3, border_radius=8)
            screen.blit(text_surface, text_rect)
    
    def handle_events(self):
        """Handle input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    self.running = False
                
                if event.key == pygame.K_r:
                    self.reset()
                
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
    
    def run(self):
        """Main game loop"""
        frame_counter = 0
        
        while self.running:
            self.handle_events()
            
            if self.game_over and not self.tournament_complete and not self.paused:
                frame_counter += 1
                if frame_counter >= 10:
                    frame_counter = 0
                    if self.current_round < self.total_rounds:
                        self.setup_new_round()
            
            self.update()
            self.draw(screen)
            
            pygame.display.flip()
            clock.tick(FPS)
        
        # Stop music when game ends
        self.stop_background_music()
        pygame.quit()


def main():
    """Main entry point"""
    # Show menu
    menu = MenuUI(screen)
    menu_active = True
    
    while menu_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    pygame.quit()
                    return
            
            result = menu.handle_event(event)
            if result == "start_game":
                menu_active = False
        
        menu.draw()
        pygame.display.flip()
        clock.tick(30)
    
    # Get player data and start game
    player_data = menu.get_player_data()
    sounds = menu.get_sounds()
    background = menu.get_background()
    
    game = Game(
        player_data['player1_name'],
        player_data['player2_name'],
        player_data['player1_image'],
        player_data['player2_image'],
        sounds,
        background
    )
    game.run()


if __name__ == "__main__":
    main()