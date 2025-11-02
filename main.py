"""Example application demonstrating the Lucky Wheel."""
import pygame
import random
import sys
import os
from typing import List
from PIL import Image, ImageDraw

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lucky_wheel_view import LuckyWheelView
from data import WheelData
from constants import RotationStatus
from settings import (
    REMOVE_WINNERS_FROM_WHEEL, SHOW_WINNERS_LIST, USE_GRADIENT_SLICES,
    REMOVE_WINNER_DELAY_MS, REMOVE_WINNER_ON_NEXT_SPIN
)


def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def create_simple_icon(color: tuple = (255, 0, 0)) -> Image.Image:
    """Create a simple icon image."""
    img = Image.new('RGBA', (24, 24), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    # Draw a simple star
    points = []
    for i in range(5):
        angle = 2 * 3.14159 * i / 5 - 3.14159 / 2
        x = 12 + 10 * (0.5 if i % 2 == 0 else 1.0) * 0.6 * (1 if i % 2 == 0 else 0.5)
        y = 12 + 10 * (0.5 if i % 2 == 0 else 1.0) * 0.6 * (1 if i % 2 == 0 else 0.5)
        points.append((12 + 8 * 0.6, 12))
        # Simplified star
    draw.ellipse([6, 6, 18, 18], fill=color)
    return img


def main():
    """Main application."""
    pygame.init()
    
    # Get display info to maximize window
    display_info = pygame.display.Info()
    screen_width = display_info.current_w
    screen_height = display_info.current_h
    
    # Create window at screen size (maximized)
    screen = pygame.display.set_mode((screen_width, screen_height), pygame.RESIZABLE)
    pygame.display.set_caption("Wheel of Fortune")
    
    clock = pygame.time.Clock()
    
    # Use black background
    background_color_screen = (0, 0, 0)  # Black
    
    # Colors - different slice colors with white text
    text_color = hex_to_rgb("#FFFFFF")  # White text
    
    # Different slice colors that work well with white text (darker/contrasting colors)
    slice_colors = [
        hex_to_rgb("#1E88E5"),  # Blue
        hex_to_rgb("#43A047"),  # Green
        hex_to_rgb("#E53935"),  # Red
        hex_to_rgb("#7B1FA2"),  # Purple
        hex_to_rgb("#F57C00"),  # Orange
        hex_to_rgb("#00897B"),  # Teal
        hex_to_rgb("#5E35B1"),  # Deep Purple
        hex_to_rgb("#D32F2F"),  # Dark Red
    ]
    
    # Read wheel items from candidates/items.txt file
    items_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "candidates", "items.txt")
    wheel_items = []
    
    try:
        if os.path.exists(items_file):
            with open(items_file, 'r', encoding='utf-8') as f:
                wheel_items = [line.strip() for line in f if line.strip()]  # Read non-empty lines
            print(f"Loaded {len(wheel_items)} items from {items_file}")
        else:
            # Default items if file doesn't exist
            print(f"Items file not found at {items_file}, using default items")
            wheel_items = [f"Item #{i + 1}" for i in range(8)]
    except Exception as e:
        print(f"Error reading items file: {e}, using default items")
        wheel_items = [f"Item #{i + 1}" for i in range(8)]
    
    if not wheel_items:
        # Fallback if file is empty
        print("No items found, using default items")
        wheel_items = [f"Item #{i + 1}" for i in range(8)]
    
    num_items = len(wheel_items)
    print(f"Wheel will have {num_items} items")
    
    # Function to generate a color that's part of a circular gradient around the wheel
    # Creates a continuous gradient where each slice is one step in the gradient
    def generate_gradient_color_for_slice(index: int, num_slices: int) -> tuple:
        """Generate a color for a slice that's part of a continuous circular gradient.
        
        The gradient cycles through colors: Red -> Purple -> Blue -> Green -> Teal -> Orange -> Red
        Each slice gets one solid color that's a step in this gradient.
        """
        # Define key colors for the gradient cycle (dark/medium colors for white text visibility)
        gradient_stops = [
            (229, 57, 53),    # Red
            (156, 39, 176),   # Pink/Purple transition
            (123, 31, 162),   # Purple
            (94, 53, 177),    # Purple/Blue transition
            (30, 136, 229),   # Blue
            (0, 137, 123),    # Blue/Teal transition
            (0, 137, 123),    # Teal
            (67, 160, 71),    # Teal/Green transition
            (67, 160, 71),    # Green
            (255, 152, 0),    # Green/Orange transition
            (245, 124, 0),    # Orange
            (229, 57, 53),    # Orange/Red transition (back to red)
        ]
        
        # Calculate position in the gradient (0.0 to 1.0)
        # Each slice is one step, and we cycle through all colors
        position = (index / num_slices) % 1.0
        
        # Interpolate between gradient stops
        num_stops = len(gradient_stops)
        segment = 1.0 / num_stops
        stop_index = int(position / segment)
        stop_index = min(stop_index, num_stops - 1)
        
        # Get the two colors to interpolate between
        color1 = gradient_stops[stop_index]
        color2 = gradient_stops[(stop_index + 1) % num_stops]
        
        # Calculate interpolation factor within this segment
        local_t = (position - stop_index * segment) / segment
        
        # Interpolate between the two colors
        r = int(color1[0] + (color2[0] - color1[0]) * local_t)
        g = int(color1[1] + (color2[1] - color1[1]) * local_t)
        b = int(color1[2] + (color2[2] - color1[2]) * local_t)
        
        return (r, g, b)
    
    # Create wheel data - with gradient colors or solid colors based on setting
    wheel_data = []
    for i, item_text in enumerate(wheel_items):
        if USE_GRADIENT_SLICES:
            # Use gradient color - each slice is one step in a continuous circular gradient
            gradient_color = generate_gradient_color_for_slice(i, num_items)
            bg_color = [gradient_color]  # Single color per slice
        else:
            # Use solid color (cycling through palette)
            bg_color = [slice_colors[i % len(slice_colors)]]
        
        item = WheelData(
            text=item_text,
            text_color=[text_color],
            background_color=bg_color,
            icon=None  # No icons
        )
        wheel_data.append(item)
    
    wheel_data_list = wheel_data  # Mutable list for removing winners
    
    # Configure wheel - white outer rim, different colored slices
    white_color = hex_to_rgb("#FFFFFF")
    rim_thickness = 15  # Smaller rim
    
    # Create lucky wheel view - scale wheel size based on screen size
    # Account for rim extending beyond wheel surface
    # Also account for rotation padding and UI elements
    padding = 50  # Padding to ensure rim isn't cut off during rotation
    button_space = 150  # Space for button and status text
    
    available_height = screen_height - padding - button_space
    available_width = screen_width - padding
    
    # Calculate max wheel size accounting for rim extending beyond
    # Rim extends by thickness beyond the wheel radius (so 2*thickness total diameter increase)
    # Also account for rotation expansion (rotated surfaces are larger)
    rotation_padding = 50  # Extra space for rotation expansion
    max_wheel_size = min(available_height, available_width) - (rim_thickness * 2) - (rotation_padding * 2)
    wheel_size = min(int(max_wheel_size * 0.95), 700)  # 95% to be safe, max 700px
    
    # Center the wheel accounting for rim and rotation padding
    # wheel_x and wheel_y represent the top-left of the wheel (without rim)
    # The rim extends beyond this, so we position the wheel accounting for rim
    total_wheel_display_size = wheel_size + (rim_thickness * 2) + (rotation_padding * 2)
    wheel_x = (screen_width - wheel_size) // 2
    wheel_y = (screen_height - wheel_size) // 2 - 50  # Offset for button
    
    lucky_wheel = LuckyWheelView(size=wheel_size, x=wheel_x, y=wheel_y)
    
    # Set text size - adapts to number of slices and wheel size
    # More slices = smaller text, fewer slices = larger text
    # Base calculation: scale with wheel size and adjust for number of slices
    base_text_size = int(wheel_size / 12)
    # Adjust for number of slices: more slices need smaller text
    # Formula: smaller adjustment factor for more slices
    slices_factor = 8.0 / num_items  # Normalize to 8 items as base
    adjusted_text_size = int(base_text_size * slices_factor)
    # Ensure minimum readable size and maximum based on wheel size
    min_text_size = max(24, int(wheel_size / 20))  # Minimum readable
    max_text_size = int(wheel_size / 8)  # Maximum for large wheels
    text_size = max(min_text_size, min(adjusted_text_size, max_text_size))
    lucky_wheel.wheel_view.set_text_size(text_size)
    
    # Set wheel data and configure
    lucky_wheel.set_wheel_data(wheel_data)
    # Enable white outer rim (stroke)
    lucky_wheel.draw_wheel_stroke(True, [white_color], rim_thickness)  # White rim
    # Disable other decorative effects
    lucky_wheel.draw_item_separator(False, [text_color], 2)
    lucky_wheel.draw_corner_points(False)
    lucky_wheel.draw_center_point(False, text_color, 0)
    
    # Create button - position below wheel
    button_font = pygame.font.Font(None, 36)
    # Account for rim and rotation padding
    button_y = wheel_y + wheel_size + (rim_thickness * 2) + 30
    button_rect = pygame.Rect(screen_width // 2 - 100, button_y, 200, 50)
    button_color = (50, 50, 50)  # Dark gray button
    button_hover_color = (70, 70, 70)  # Lighter gray on hover
    button_text = button_font.render("Spin Wheel", True, (255, 255, 255))
    button_text_rect = button_text.get_rect(center=button_rect.center)
    
    # Winners list tracking
    winners_list = []
    winners_font = pygame.font.Font(None, 24)
    winners_header_font = pygame.font.Font(None, 28)
    
    # Status text
    status_font = pygame.font.Font(None, 24)
    status_text = ""
    
    # Winner removal tracking (for delayed removal)
    pending_winner_removal = None  # Winner name to remove
    winner_removal_timer = 0  # Timer in milliseconds
    
    # Rotation complete listener
    def on_rotation_complete(wheel_data: WheelData):
        nonlocal status_text, winners_list, wheel_data_list, pending_winner_removal, winner_removal_timer
        status_text = f"Winner: {wheel_data.text}"
        print(f"Winner: {wheel_data.text}")
        
        # Add winner to list
        winners_list.append(wheel_data.text)
        
        # Handle winner removal based on settings
        if REMOVE_WINNERS_FROM_WHEEL:
            winning_text = wheel_data.text
            
            if REMOVE_WINNER_ON_NEXT_SPIN:
                # Mark winner for removal on next spin
                pending_winner_removal = winning_text
                print(f"Winner '{winning_text}' will be removed on next spin")
            elif REMOVE_WINNER_DELAY_MS > 0:
                # Mark winner for removal after delay
                pending_winner_removal = winning_text
                winner_removal_timer = REMOVE_WINNER_DELAY_MS
                print(f"Winner '{winning_text}' will be removed after {REMOVE_WINNER_DELAY_MS}ms")
            else:
                # Remove immediately (original behavior)
                wheel_data_list = [item for item in wheel_data_list if item.text != winning_text]
                lucky_wheel.set_wheel_data(wheel_data_list)
                print(f"Removed '{winning_text}' from wheel. Remaining items: {len(wheel_data_list)}")
                
                # If no items left, can't spin anymore
                if not wheel_data_list:
                    status_text = "All items won! No more spins available."
                    print("All items have been won!")
                    return
    
    # Rotation status listener
    def on_rotation_status(status: RotationStatus):
        nonlocal status_text
        if status == RotationStatus.IDLE:
            status_text = "Click to spin!"
        elif status == RotationStatus.ROTATING:
            status_text = "Spinning..."
        elif status == RotationStatus.COMPLETED:
            pass  # Winner text will be set by rotation complete
    
    lucky_wheel.set_listeners(
        rotation_complete=on_rotation_complete,
        rotation_status=on_rotation_status
    )
    
    # Main loop
    running = True
    button_hover = False
    
    while running:
        delta_time = clock.tick(60)  # 60 FPS
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(mouse_pos):
                    if not lucky_wheel.wheel_view.is_rotating:
                        # Remove pending winner if setting is to remove on next spin
                        if REMOVE_WINNERS_FROM_WHEEL and REMOVE_WINNER_ON_NEXT_SPIN and pending_winner_removal:
                            wheel_data_list = [item for item in wheel_data_list if item.text != pending_winner_removal]
                            lucky_wheel.set_wheel_data(wheel_data_list)
                            print(f"Removed '{pending_winner_removal}' from wheel on spin. Remaining items: {len(wheel_data_list)}")
                            
                            # If no items left, can't spin anymore
                            if not wheel_data_list:
                                status_text = "All items won! No more spins available."
                                print("All items have been won!")
                                return
                            
                            pending_winner_removal = None
                        
                        lucky_wheel.rotate_wheel()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:  # C key to clear winners list
                    winners_list.clear()
        
        # Check button hover
        button_hover = button_rect.collidepoint(mouse_pos)
        
        # Handle delayed winner removal (timer-based)
        if REMOVE_WINNERS_FROM_WHEEL and pending_winner_removal and REMOVE_WINNER_DELAY_MS > 0 and not REMOVE_WINNER_ON_NEXT_SPIN:
            winner_removal_timer -= delta_time
            if winner_removal_timer <= 0:
                # Timer expired, remove winner
                wheel_data_list = [item for item in wheel_data_list if item.text != pending_winner_removal]
                lucky_wheel.set_wheel_data(wheel_data_list)
                print(f"Removed '{pending_winner_removal}' from wheel after delay. Remaining items: {len(wheel_data_list)}")
                
                # If no items left, can't spin anymore
                if not wheel_data_list:
                    status_text = "All items won! No more spins available."
                    print("All items have been won!")
                
                pending_winner_removal = None
                winner_removal_timer = 0
        
        # Update wheel
        lucky_wheel.update(delta_time)
        
        # Draw - black background
        screen.fill(background_color_screen)
        
        # Draw wheel
        lucky_wheel.draw(screen)
        
        # Draw button
        button_current_color = button_hover_color if button_hover else button_color
        pygame.draw.rect(screen, button_current_color, button_rect)
        pygame.draw.rect(screen, (0, 0, 0), button_rect, 2)
        screen.blit(button_text, button_text_rect)
        
        # Draw status - position below button
        if status_text:
            status_surface = status_font.render(status_text, True, (255, 255, 255))
            status_y = button_y + 60
            status_rect = status_surface.get_rect(center=(screen_width // 2, status_y))
            screen.blit(status_surface, status_rect)
        
        # Draw winners list on the right side (if enabled)
        if SHOW_WINNERS_LIST:
            winners_panel_x = screen_width - 250  # Right side, 250px wide
            winners_panel_y = 50  # Start from top with some padding
            winners_panel_width = 200
            
            # Draw "Winners:" header
            winners_header = winners_header_font.render("Winners:", True, (255, 255, 255))
            screen.blit(winners_header, (winners_panel_x, winners_panel_y))
            
            # Draw horizontal white line
            line_y = winners_panel_y + 35
            pygame.draw.line(screen, (255, 255, 255), 
                            (winners_panel_x, line_y), 
                            (winners_panel_x + winners_panel_width, line_y), 2)
            
            # Draw winners list
            winners_start_y = line_y + 15
            for i, winner in enumerate(winners_list):
                winner_text = winners_font.render(winner, True, (255, 255, 255))
                winner_y = winners_start_y + (i * 28)  # 28px spacing between items
                # Scroll if list gets too long
                if winner_y + 28 > screen_height - 50:  # Stop before bottom
                    break
                screen.blit(winner_text, (winners_panel_x, winner_y))
        
        pygame.display.flip()
    
    pygame.quit()


if __name__ == "__main__":
    main()

