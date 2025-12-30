"""
Enhanced Main Menu UI with Player Setup
File: menu_ui.py
Author: AI Battle Arena
Description: Beautiful menu interface with background image and sound effects
"""
import pygame
import tkinter as tk
from tkinter import filedialog
from constants import *
import os
import math


class MenuUI:
    """Main menu with enhanced visuals and sound effects"""
    
    def __init__(self, screen):
        self.screen = screen
        self.font_huge = pygame.font.SysFont('Segoe UI', 58, bold=True)
        self.font_large = pygame.font.SysFont('Segoe UI', 38, bold=True)
        self.font_medium = pygame.font.SysFont('Segoe UI', 26)
        self.font_small = pygame.font.SysFont('Segoe UI', 20)
        self.font_tiny = pygame.font.SysFont('Segoe UI', 16)
        
        self.player1_name = ""
        self.player2_name = ""
        self.player1_image = None
        self.player2_image = None
        self.active_input = None
        
        # Animation variables
        self.animation_offset = 0
        self.title_glow = 0
        self.button_hover = None
        
        # Load background image
        self.background = None
        try:
            bg = pygame.image.load('ppt.jpg')
            self.background = pygame.transform.scale(bg, (WIDTH, HEIGHT))
        except:
            print("Warning: Could not load ppt.jpg background")
            self.background = None
        
        # Load sounds
        self.load_sounds()
        
        # Enhanced button rectangles with better positioning
        center_x = WIDTH // 2
        
        # Player 1 section
        self.player1_label_y = 200
        self.player1_name_rect = pygame.Rect(center_x - 280, 240, 400, 60)
        self.player1_image_rect = pygame.Rect(center_x + 140, 240, 140, 60)
        self.player1_preview_pos = (center_x + 320, 270)
        
        # Player 2 section
        self.player2_label_y = 360
        self.player2_name_rect = pygame.Rect(center_x - 280, 400, 400, 60)
        self.player2_image_rect = pygame.Rect(center_x + 140, 400, 140, 60)
        self.player2_preview_pos = (center_x + 320, 430)
        
        # Play button
        self.play_button_rect = pygame.Rect(center_x - 150, 520, 300, 80)
    
    def load_sounds(self):
        """Load all sound effects with increased volume"""
        self.sounds = {}
        sound_files = {
            'menu_click': 'Sounds/menu.mp3',
            'game_start': 'Sounds/sound.mp3',
            'health': 'Sounds/health.wav',
            'health_reduce': 'Sounds/health_reduce.mpeg',
            'running': 'Sounds/running_sound.mpeg'
        }
        
        pygame.mixer.init()
        
        for sound_name, sound_path in sound_files.items():
            try:
                if os.path.exists(sound_path):
                    sound = pygame.mixer.Sound(sound_path)
                    # Increase volume to 80% (0.8)
                    sound.set_volume(0.8)
                    self.sounds[sound_name] = sound
                    print(f"✓ Loaded sound: {sound_name}")
                else:
                    print(f"✗ Sound file not found: {sound_path}")
                    self.sounds[sound_name] = None
            except Exception as e:
                print(f"✗ Error loading {sound_name}: {e}")
                self.sounds[sound_name] = None
    
    def play_sound(self, sound_name):
        """Play a sound effect"""
        if sound_name in self.sounds and self.sounds[sound_name]:
            try:
                self.sounds[sound_name].play()
            except:
                pass
    
    def select_image(self):
        """Open file dialog to select image"""
        self.play_sound('menu_click')
        root = tk.Tk()
        root.withdraw()
        file_path = filedialog.askopenfilename(
            title="Select Player Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        root.destroy()
        return file_path
    
    def draw(self):
        """Draw the enhanced menu"""
        # Update animations
        self.animation_offset = (self.animation_offset + 1) % 360
        self.title_glow = (math.sin(self.animation_offset / 30) + 1) / 2
        
        # Draw background
        if self.background:
            # Draw background with slight transparency overlay
            self.screen.blit(self.background, (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(120)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
        else:
            # Gradient background fallback
            for y in range(HEIGHT):
                color_value = int(20 + (y / HEIGHT) * 30)
                pygame.draw.line(self.screen, (color_value, color_value, color_value + 20), 
                               (0, y), (WIDTH, y))
        
        # Draw animated particles in background
        self.draw_particles()
        
        # Title with glowing effect
        self.draw_title()
        
        # Player 1 section
        self.draw_player_section(
            1, 
            self.player1_label_y,
            self.player1_name_rect,
            self.player1_image_rect,
            self.player1_preview_pos,
            self.player1_name,
            self.player1_image,
            BLUE_LIGHT
        )
        
        # Player 2 section
        self.draw_player_section(
            2,
            self.player2_label_y,
            self.player2_name_rect,
            self.player2_image_rect,
            self.player2_preview_pos,
            self.player2_name,
            self.player2_image,
            RED_LIGHT
        )
        
        # Play button
        self.draw_play_button()
        
        # Instructions
        self.draw_instructions()
        
        # Decorative borders
        self.draw_decorative_borders()
    
    def draw_particles(self):
        """Draw animated particles in background"""
        for i in range(20):
            x = (i * 50 + self.animation_offset * 2) % WIDTH
            y = (i * 40 + self.animation_offset) % HEIGHT
            alpha = int(30 + 20 * math.sin(i + self.animation_offset / 20))
            size = 2 + int(2 * math.sin(i + self.animation_offset / 15))
            
            particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, (*GOLD[:3], alpha), (size, size), size)
            self.screen.blit(particle_surf, (x, y))
    
    def draw_title(self):
        """Draw title with glowing effect"""
        center_x = WIDTH // 2
        
        # Glow layers
        for i in range(5, 0, -1):
            glow_alpha = int(50 * self.title_glow * (i / 5))
            glow_size = i * 3
            
            title_glow = self.font_huge.render("AI BATTLE ARENA", True, GOLD)
            glow_surf = pygame.Surface((title_glow.get_width() + glow_size * 2, 
                                       title_glow.get_height() + glow_size * 2), 
                                      pygame.SRCALPHA)
            glow_surf.set_alpha(glow_alpha)
            
            for dx in range(-glow_size, glow_size + 1, 2):
                for dy in range(-glow_size, glow_size + 1, 2):
                    if dx*dx + dy*dy <= glow_size*glow_size:
                        glow_surf.blit(title_glow, (glow_size + dx, glow_size + dy))
            
            glow_rect = glow_surf.get_rect(center=(center_x, 80))
            self.screen.blit(glow_surf, glow_rect)
        
        # Main title
        title = self.font_huge.render("AI BATTLE ARENA", True, GOLD)
        title_shadow = self.font_huge.render("AI BATTLE ARENA", True, (20, 20, 20))
        
        title_rect = title.get_rect(center=(center_x, 80))
        shadow_rect = title_rect.copy()
        shadow_rect.x += 3
        shadow_rect.y += 3
        
        self.screen.blit(title_shadow, shadow_rect)
        self.screen.blit(title, title_rect)
        
        # Subtitle with animation
        subtitle_offset = math.sin(self.animation_offset / 20) * 2
        subtitle = self.font_medium.render("⚔️ Tournament Mode ⚔️", True, LIGHT_GRAY)
        subtitle_rect = subtitle.get_rect(center=(center_x, 140 + subtitle_offset))
        
        # Subtitle glow
        subtitle_bg = pygame.Surface((subtitle.get_width() + 40, subtitle.get_height() + 20), 
                                     pygame.SRCALPHA)
        pygame.draw.rect(subtitle_bg, (*GOLD[:3], 30), subtitle_bg.get_rect(), border_radius=15)
        bg_rect = subtitle_bg.get_rect(center=(center_x, 140 + subtitle_offset))
        self.screen.blit(subtitle_bg, bg_rect)
        
        self.screen.blit(subtitle, subtitle_rect)
    
    def draw_player_section(self, player_num, label_y, name_rect, image_rect, 
                           preview_pos, player_name, player_image, color):
        """Draw player input section with enhanced styling"""
        # Player label with icon
        icon = "🎮" if player_num == 1 else "🎯"
        label = self.font_large.render(f"{icon} Player {player_num}", True, color)
        label_rect = label.get_rect(x=name_rect.x, centery=label_y)
        
        # Label background
        label_bg = pygame.Surface((label.get_width() + 30, label.get_height() + 15), 
                                 pygame.SRCALPHA)
        pygame.draw.rect(label_bg, (*color[:3], 40), label_bg.get_rect(), border_radius=10)
        bg_rect = label_bg.get_rect(x=name_rect.x - 10, centery=label_y)
        self.screen.blit(label_bg, bg_rect)
        
        self.screen.blit(label, label_rect)
        
        # Name input field with glass morphism effect
        is_active = (self.active_input == f"player{player_num}")
        
        # Glass background
        glass_surf = pygame.Surface((name_rect.width, name_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(glass_surf, (255, 255, 255, 20), glass_surf.get_rect(), 
                        border_radius=15)
        self.screen.blit(glass_surf, name_rect)
        
        # Border with glow
        border_color = color if is_active else (100, 100, 100)
        border_width = 3 if is_active else 2
        
        if is_active:
            # Animated glow for active input
            glow_alpha = int(100 + 50 * math.sin(self.animation_offset / 10))
            glow_surf = pygame.Surface((name_rect.width + 10, name_rect.height + 10), 
                                      pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (*color[:3], glow_alpha), glow_surf.get_rect(), 
                           border_radius=18)
            glow_rect = glow_surf.get_rect(center=name_rect.center)
            self.screen.blit(glow_surf, glow_rect)
        
        pygame.draw.rect(self.screen, border_color, name_rect, border_width, border_radius=15)
        
        # Name text or placeholder
        if player_name:
            name_text = self.font_medium.render(player_name, True, WHITE)
        else:
            placeholder = "✨ Enter name..."
            name_text = self.font_medium.render(placeholder, True, (150, 150, 150))
        
        name_text_rect = name_text.get_rect(midleft=(name_rect.x + 20, name_rect.centery))
        self.screen.blit(name_text, name_text_rect)
        
        # Cursor animation for active input
        if is_active:
            cursor_x = name_text_rect.right + 5
            cursor_alpha = int(255 * (0.5 + 0.5 * math.sin(self.animation_offset / 5)))
            cursor_surf = pygame.Surface((3, 30), pygame.SRCALPHA)
            cursor_surf.fill((*WHITE, cursor_alpha))
            self.screen.blit(cursor_surf, (cursor_x, name_rect.centery - 15))
        
        # Image button with hover effect
        mouse_pos = pygame.mouse.get_pos()
        is_hover = image_rect.collidepoint(mouse_pos)
        
        # Button background
        btn_color = tuple(min(255, c + 30) for c in color[:3]) if is_hover else color
        btn_surf = pygame.Surface((image_rect.width, image_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(btn_surf, (*btn_color[:3], 200), btn_surf.get_rect(), 
                        border_radius=12)
        self.screen.blit(btn_surf, image_rect)
        
        pygame.draw.rect(self.screen, WHITE if is_hover else color, image_rect, 
                        3, border_radius=12)
        
        # Button text with icon
        btn_text = self.font_small.render("📁 Choose Image", True, WHITE)
        btn_rect = btn_text.get_rect(center=image_rect.center)
        self.screen.blit(btn_text, btn_rect)
        
        # Image preview with enhanced styling
        if player_image:
            px, py = preview_pos
            
            # Preview background glow
            glow_radius = 45
            for i in range(3):
                glow_alpha = 30 * (3 - i)
                pygame.draw.circle(self.screen, (*color[:3], glow_alpha), 
                                 (px, py), glow_radius + i * 5)
            
            # Preview border
            pygame.draw.circle(self.screen, color, (px, py), 42, 3)
            pygame.draw.circle(self.screen, WHITE, (px, py), 45, 1)
            
            try:
                img = pygame.image.load(player_image)
                img = pygame.transform.scale(img, (76, 76))
                
                # Circular mask
                mask_surf = pygame.Surface((76, 76), pygame.SRCALPHA)
                pygame.draw.circle(mask_surf, (255, 255, 255), (38, 38), 38)
                
                img_copy = img.copy()
                img_copy.blit(mask_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
                
                img_rect = img_copy.get_rect(center=(px, py))
                self.screen.blit(img_copy, img_rect)
            except:
                # Fallback icon
                icon_text = self.font_large.render("👤", True, WHITE)
                icon_rect = icon_text.get_rect(center=(px, py))
                self.screen.blit(icon_text, icon_rect)
            
            # Checkmark
            check_surf = pygame.Surface((30, 30), pygame.SRCALPHA)
            pygame.draw.circle(check_surf, (*GREEN[:3], 255), (15, 15), 15)
            pygame.draw.circle(check_surf, WHITE, (15, 15), 15, 2)
            check_text = self.font_small.render("✓", True, WHITE)
            check_text_rect = check_text.get_rect(center=(15, 15))
            check_surf.blit(check_text, check_text_rect)
            self.screen.blit(check_surf, (px + 25, py - 25))
    
    def draw_play_button(self):
        """Draw play button with enhanced effects"""
        can_play = bool(self.player1_name and self.player2_name)
        mouse_pos = pygame.mouse.get_pos()
        is_hover = self.play_button_rect.collidepoint(mouse_pos) and can_play
        
        # Button animation
        scale = 1.05 if is_hover else 1.0
        scaled_rect = self.play_button_rect.inflate(
            int((scale - 1) * self.play_button_rect.width),
            int((scale - 1) * self.play_button_rect.height)
        )
        
        if can_play:
            # Animated gradient background
            gradient_surf = pygame.Surface((scaled_rect.width, scaled_rect.height), 
                                          pygame.SRCALPHA)
            
            for i in range(scaled_rect.height):
                ratio = i / scaled_rect.height
                r = int(GREEN[0] * (1 - ratio) + GOLD[0] * ratio)
                g = int(GREEN[1] * (1 - ratio) + GOLD[1] * ratio)
                b = int(GREEN[2] * (1 - ratio) + GOLD[2] * ratio)
                pygame.draw.line(gradient_surf, (r, g, b), (0, i), (scaled_rect.width, i))
            
            self.screen.blit(gradient_surf, scaled_rect)
            
            # Glow effect
            if is_hover:
                glow_surf = pygame.Surface((scaled_rect.width + 20, scaled_rect.height + 20), 
                                          pygame.SRCALPHA)
                pygame.draw.rect(glow_surf, (*GOLD[:3], 100), glow_surf.get_rect(), 
                               border_radius=25)
                glow_rect = glow_surf.get_rect(center=scaled_rect.center)
                self.screen.blit(glow_surf, glow_rect)
            
            # Border
            pygame.draw.rect(self.screen, GOLD if is_hover else WHITE, scaled_rect, 
                           4, border_radius=20)
            
            # Button text with shadow
            text = "▶ START BATTLE ◀"
            text_color = WHITE
        else:
            # Disabled state
            pygame.draw.rect(self.screen, (60, 60, 60), scaled_rect, border_radius=20)
            pygame.draw.rect(self.screen, (100, 100, 100), scaled_rect, 2, border_radius=20)
            text = "🔒 Enter Both Names"
            text_color = (150, 150, 150)
        
        # Text with shadow
        btn_text_shadow = self.font_large.render(text, True, (0, 0, 0))
        btn_text = self.font_large.render(text, True, text_color)
        
        shadow_rect = btn_text_shadow.get_rect(center=(scaled_rect.centerx + 2, 
                                                       scaled_rect.centery + 2))
        text_rect = btn_text.get_rect(center=scaled_rect.center)
        
        self.screen.blit(btn_text_shadow, shadow_rect)
        self.screen.blit(btn_text, text_rect)
        
        # Sparkles animation for enabled button
        if can_play and is_hover:
            for i in range(5):
                angle = (self.animation_offset + i * 72) % 360
                distance = 60 + 10 * math.sin(self.animation_offset / 10)
                sparkle_x = scaled_rect.centerx + distance * math.cos(math.radians(angle))
                sparkle_y = scaled_rect.centery + distance * math.sin(math.radians(angle))
                
                sparkle_size = 3 + 2 * math.sin(self.animation_offset / 5 + i)
                pygame.draw.circle(self.screen, GOLD, 
                                 (int(sparkle_x), int(sparkle_y)), 
                                 int(sparkle_size))
    
    def draw_instructions(self):
        """Draw instructions with enhanced styling"""
        center_x = WIDTH // 2
        y_pos = HEIGHT - 70
        
        # Background panel
        panel_surf = pygame.Surface((WIDTH - 100, 60), pygame.SRCALPHA)
        pygame.draw.rect(panel_surf, (0, 0, 0, 120), panel_surf.get_rect(), border_radius=15)
        panel_rect = panel_surf.get_rect(center=(center_x, y_pos))
        self.screen.blit(panel_surf, panel_rect)
        
        # Instructions text
        instructions = [
            "💡 Click name fields to type",
            "📸 Select images for avatars",
            "🎮 Press ESC to quit"
        ]
        
        total_width = sum(self.font_tiny.size(text)[0] for text in instructions) + 80
        start_x = center_x - total_width // 2
        
        for i, text in enumerate(instructions):
            inst_text = self.font_tiny.render(text, True, LIGHT_GRAY)
            self.screen.blit(inst_text, (start_x, y_pos - 10))
            start_x += self.font_tiny.size(text)[0] + 40
    
    def draw_decorative_borders(self):
        """Draw decorative corner borders"""
        corner_size = 40
        corner_thickness = 4
        corner_color = GOLD
        
        # Top-left
        pygame.draw.line(self.screen, corner_color, (20, 20), (20 + corner_size, 20), 
                        corner_thickness)
        pygame.draw.line(self.screen, corner_color, (20, 20), (20, 20 + corner_size), 
                        corner_thickness)
        
        # Top-right
        pygame.draw.line(self.screen, corner_color, (WIDTH - 20, 20), 
                        (WIDTH - 20 - corner_size, 20), corner_thickness)
        pygame.draw.line(self.screen, corner_color, (WIDTH - 20, 20), 
                        (WIDTH - 20, 20 + corner_size), corner_thickness)
        
        # Bottom-left
        pygame.draw.line(self.screen, corner_color, (20, HEIGHT - 20), 
                        (20 + corner_size, HEIGHT - 20), corner_thickness)
        pygame.draw.line(self.screen, corner_color, (20, HEIGHT - 20), 
                        (20, HEIGHT - 20 - corner_size), corner_thickness)
        
        # Bottom-right
        pygame.draw.line(self.screen, corner_color, (WIDTH - 20, HEIGHT - 20), 
                        (WIDTH - 20 - corner_size, HEIGHT - 20), corner_thickness)
        pygame.draw.line(self.screen, corner_color, (WIDTH - 20, HEIGHT - 20), 
                        (WIDTH - 20, HEIGHT - 20 - corner_size), corner_thickness)
    
    def handle_event(self, event):
        """Handle menu events with sound effects"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            
            # Check name input clicks
            if self.player1_name_rect.collidepoint(mouse_pos):
                self.play_sound('menu_click')
                self.active_input = "player1"
            elif self.player2_name_rect.collidepoint(mouse_pos):
                self.play_sound('menu_click')
                self.active_input = "player2"
            
            # Check image button clicks
            elif self.player1_image_rect.collidepoint(mouse_pos):
                image_path = self.select_image()
                if image_path:
                    self.player1_image = image_path
            
            elif self.player2_image_rect.collidepoint(mouse_pos):
                image_path = self.select_image()
                if image_path:
                    self.player2_image = image_path
            
            # Check play button
            elif self.play_button_rect.collidepoint(mouse_pos):
                if self.player1_name and self.player2_name:
                    self.play_sound('game_start')
                    return "start_game"
                else:
                    self.play_sound('menu_click')
            
            else:
                self.active_input = None
        
        elif event.type == pygame.KEYDOWN:
            if self.active_input:
                if event.key == pygame.K_RETURN:
                    self.play_sound('menu_click')
                    self.active_input = None
                elif event.key == pygame.K_BACKSPACE:
                    if self.active_input == "player1":
                        self.player1_name = self.player1_name[:-1]
                    else:
                        self.player2_name = self.player2_name[:-1]
                elif event.key == pygame.K_ESCAPE:
                    self.active_input = None
                else:
                    # Add character
                    if len(event.unicode) == 1 and event.unicode.isprintable():
                        if self.active_input == "player1" and len(self.player1_name) < 15:
                            self.player1_name += event.unicode
                        elif self.active_input == "player2" and len(self.player2_name) < 15:
                            self.player2_name += event.unicode
        
        return None
    
    def get_player_data(self):
        """Get the entered player data"""
        return {
            'player1_name': self.player1_name or "Player 1",
            'player2_name': self.player2_name or "Player 2",
            'player1_image': self.player1_image,
            'player2_image': self.player2_image
        }
    
    def get_sounds(self):
        """Get loaded sounds dictionary for use in game"""
        return self.sounds
    
    def get_background(self):
        """Get the loaded background image"""
        return self.background