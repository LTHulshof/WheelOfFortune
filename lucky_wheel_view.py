"""Main Lucky Wheel View with arrows and controls."""
import pygame
import math
from typing import List, Optional
from PIL import Image

# Use absolute imports to support both package and script usage
try:
    # Try absolute imports first (when run as script)
    from wheel_view import WheelView
    from data import WheelData
    from constants import (
        ArrowPosition, RotationDirection, RotationSpeed, RotationStatus
    )
    from listeners import RotationCompleteListener, RotationStatusListener
except ImportError:
    # Fall back to relative imports (when used as package)
    from .wheel_view import WheelView
    from .data import WheelData
    from .constants import (
        ArrowPosition, RotationDirection, RotationSpeed, RotationStatus
    )
    from .listeners import RotationCompleteListener, RotationStatusListener


class LuckyWheelView:
    """Main lucky wheel view with arrows and animations."""
    
    def __init__(self, size: int = 500, x: int = 0, y: int = 0):
        """Initialize lucky wheel view.
        
        Args:
            size: Size of the wheel
            x: X position on screen
            y: Y position on screen
        """
        self.size = size
        self.x = x
        self.y = y
        
        self.wheel_view = WheelView(size)
        
        # Arrow settings
        self.arrow_position = ArrowPosition.TOP
        self.arrow_anim_status = True
        self.arrow_swing_distance = 10.0
        self.arrow_swing_duration_ms = 50
        self.arrow_swing_slowdown_multiplier = 0.1
        self.arrow_current_rotation = 0.0
        self.arrow_swing_progress = 0.0
        self.arrow_swinging_right = True
        
        # Arrow visuals (simple triangle for now)
        self.arrow_size = 48
        self.arrow_color = (255, 0, 0)  # Red
        
        # Center text/image
        self.center_text = None
        self.center_text_color = [(0, 0, 0)]
        self.center_text_size = 16
        self.center_image = None
        self.center_image_size = 30
        
        # Listeners
        self.rotation_complete_listener: Optional[RotationCompleteListener] = None
        self.rotation_status_listener: Optional[RotationStatusListener] = None
        
        # Setup wheel view listeners
        self._setup_wheel_listeners()
        
        pygame.font.init()
        self.font = pygame.font.Font(None, self.center_text_size)
    
    def _setup_wheel_listeners(self) -> None:
        """Setup internal wheel view listeners."""
        class WheelListener:
            def __init__(self, parent):
                self.parent = parent
            
            def on_rotation_complete(self, wheel_data: WheelData):
                if self.parent.rotation_complete_listener:
                    # Check if it's a callable function or an object with method
                    if callable(self.parent.rotation_complete_listener):
                        self.parent.rotation_complete_listener(wheel_data)
                    else:
                        self.parent.rotation_complete_listener.on_rotation_complete(wheel_data)
                self.parent._clear_arrow_animation()
            
            def on_rotation_status(self, status: RotationStatus):
                if self.parent.rotation_status_listener:
                    # Check if it's a callable function or an object with method
                    if callable(self.parent.rotation_status_listener):
                        self.parent.rotation_status_listener(status)
                    else:
                        self.parent.rotation_status_listener.on_rotation_status(status)
        
        self.wheel_listener = WheelListener(self)
        self.wheel_view.set_listeners(
            rotation_complete=self.wheel_listener,
            rotation_status=self.wheel_listener
        )
    
    def set_arrow_position(self, position: ArrowPosition) -> None:
        """Set arrow position."""
        self.arrow_position = position
    
    def set_arrow_animation_status(self, enabled: bool) -> None:
        """Enable/disable arrow animation."""
        self.arrow_anim_status = enabled
    
    def set_arrow_swing_distance(self, distance: float) -> None:
        """Set arrow swing distance."""
        self.arrow_swing_distance = distance
    
    def set_arrow_swing_duration(self, duration_ms: int) -> None:
        """Set arrow swing duration."""
        self.arrow_swing_duration_ms = duration_ms
    
    def set_wheel_data(self, wheel_data: List[WheelData]) -> None:
        """Set wheel data."""
        self.wheel_view.set_wheel_data(wheel_data)
    
    def set_rotate_direction(self, direction: RotationDirection) -> None:
        """Set rotation direction."""
        self.wheel_view.set_rotate_direction(direction)
    
    def set_rotate_time(self, time_ms: int) -> None:
        """Set rotation time."""
        self.wheel_view.set_rotate_time(time_ms)
    
    def set_rotate_speed(self, speed: RotationSpeed) -> None:
        """Set rotation speed."""
        self.wheel_view.set_rotate_speed(speed)
    
    def set_rotate_speed_multiplier(self, multiplier: float) -> None:
        """Set rotation speed multiplier."""
        self.wheel_view.set_rotate_speed_multiplier(multiplier)
    
    def stop_center_of_item(self, stop_center: bool) -> None:
        """Set whether to stop at center of item."""
        self.wheel_view.stop_center_of_item(stop_center)
    
    def draw_wheel_stroke(self, draw: bool, color: List[tuple], thickness: float) -> None:
        """Configure wheel stroke."""
        self.wheel_view.draw_wheel_stroke_config(draw, color, thickness)
    
    def draw_item_separator(self, draw: bool, color: List[tuple], thickness: float) -> None:
        """Configure item separator."""
        self.wheel_view.draw_item_separator_config(draw, color, thickness)
    
    def draw_center_point(self, draw: bool, color: tuple, radius: float) -> None:
        """Configure center point."""
        self.wheel_view.draw_center_point_config(draw, color, radius)
    
    def draw_corner_points(
        self, draw: bool, each_slice: int = 1,
        use_random: bool = True, color: List[tuple] = None, radius: float = 4
    ) -> None:
        """Configure corner points."""
        if color is None:
            color = []
        self.wheel_view.draw_corner_points_config(draw, each_slice, use_random, color, radius)
    
    def set_wheel_center_text(self, text: str) -> None:
        """Set center text."""
        self.center_text = text
    
    def set_wheel_center_text_color(self, color: List[tuple]) -> None:
        """Set center text color."""
        self.center_text_color = color
    
    def set_wheel_center_text_size(self, size: int) -> None:
        """Set center text size."""
        self.center_text_size = size
        self.font = pygame.font.Font(None, size)
    
    def set_wheel_center_image(self, image: Image.Image) -> None:
        """Set center image."""
        self.center_image = image
    
    def set_listeners(
        self,
        rotation_complete: Optional[RotationCompleteListener] = None,
        rotation_status: Optional[RotationStatusListener] = None
    ) -> None:
        """Set event listeners."""
        self.rotation_complete_listener = rotation_complete
        self.rotation_status_listener = rotation_status
    
    def rotate_wheel(self) -> None:
        """Rotate the wheel."""
        # Check if already rotating
        if self.wheel_view.is_rotating:
            return
        
        self.wheel_view.reset_wheel()
        
        if self.arrow_anim_status:
            self._start_arrow_animation()
        
        self.wheel_view.rotate_wheel()
    
    def _start_arrow_animation(self) -> None:
        """Start arrow swing animation."""
        self.arrow_swing_progress = 0.0
        self.arrow_swinging_right = True
    
    def _clear_arrow_animation(self) -> None:
        """Clear arrow animation."""
        self.arrow_current_rotation = 0.0
        self.arrow_swing_progress = 0.0
    
    def update(self, delta_time_ms: float) -> None:
        """Update wheel and animations.
        
        Args:
            delta_time_ms: Time since last update in milliseconds
        """
        # Update wheel rotation
        self.wheel_view.update(delta_time_ms)
        
        # Update arrow animation
        if self.arrow_anim_status and self.wheel_view.is_rotating:
            self.arrow_swing_progress += delta_time_ms
            current_duration = self.arrow_swing_duration_ms
            
            # Calculate slowdown
            if self.arrow_swing_progress > current_duration:
                self.arrow_swing_progress = 0.0
                slowdown_duration = current_duration * (1 + self.arrow_swing_slowdown_multiplier)
                self.arrow_swing_duration_ms = int(slowdown_duration)
                
                # Switch direction
                self.arrow_swinging_right = not self.arrow_swinging_right
            
            # Calculate arrow rotation
            progress = min(1.0, self.arrow_swing_progress / current_duration)
            if self.arrow_swinging_right:
                self.arrow_current_rotation = -self.arrow_swing_distance + (
                    2 * self.arrow_swing_distance * progress
                )
            else:
                self.arrow_current_rotation = self.arrow_swing_distance - (
                    2 * self.arrow_swing_distance * progress
                )
        elif not self.wheel_view.is_rotating:
            # Reset arrow when not rotating
            self.arrow_current_rotation = 0.0
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the lucky wheel on surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        # Draw wheel (the wheel_view.draw() handles its own surface with rim padding)
        # Create a surface large enough for wheel, rim, and rotation expansion
        rim_padding = int(self.wheel_view.wheel_stroke_thickness) if self.wheel_view.draw_wheel_stroke else 0
        # Add extra padding for rotation (rotated surfaces are larger)
        rotation_padding = 50  # Extra space for rotation expansion
        total_wheel_size = self.size + (rim_padding * 2) + (rotation_padding * 2)
        wheel_surface = pygame.Surface((total_wheel_size, total_wheel_size), pygame.SRCALPHA)
        self.wheel_view.draw(wheel_surface)
        # Position wheel so rim extends equally on all sides
        # self.x and self.y represent where the wheel (without rim) should be
        # But we want the wheel with rim centered, so position the surface so its center is at wheel center
        # The wheel_view.draw() centers the wheel in its surface, so we need to center the surface
        wheel_center_x = self.x + self.size // 2
        wheel_center_y = self.y + self.size // 2
        offset_x = wheel_center_x - total_wheel_size // 2
        offset_y = wheel_center_y - total_wheel_size // 2
        surface.blit(wheel_surface, (offset_x, offset_y))
        
        # Draw arrow
        if self.arrow_position == ArrowPosition.TOP:
            self._draw_top_arrow(surface)
        else:
            self._draw_center_arrow(surface)
        
        # Draw center text/image
        if self.center_text:
            self._draw_center_text(surface)
        elif self.center_image:
            self._draw_center_image(surface)
    
    def _draw_top_arrow(self, surface: pygame.Surface) -> None:
        """Draw top arrow."""
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        # Arrow at top
        arrow_y = self.y
        arrow_x = center_x
        
        # Create arrow shape (triangle pointing down)
        arrow_points = [
            (arrow_x, arrow_y),
            (arrow_x - self.arrow_size // 2, arrow_y + self.arrow_size),
            (arrow_x + self.arrow_size // 2, arrow_y + self.arrow_size)
        ]
        
        # Rotate arrow
        if self.arrow_current_rotation != 0:
            # Rotate points around center
            rotated_points = []
            for px, py in arrow_points:
                angle = math.radians(self.arrow_current_rotation)
                cx, cy = arrow_x, arrow_y
                rx = cx + (px - cx) * math.cos(angle) - (py - cy) * math.sin(angle)
                ry = cy + (px - cx) * math.sin(angle) + (py - cy) * math.cos(angle)
                rotated_points.append((rx, ry))
            arrow_points = rotated_points
        
        pygame.draw.polygon(surface, self.arrow_color, arrow_points)
    
    def _draw_center_arrow(self, surface: pygame.Surface) -> None:
        """Draw center arrow."""
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        # Create arrow shape (triangle pointing up)
        arrow_size = 30
        arrow_points = [
            (center_x, center_y - arrow_size // 2),
            (center_x - arrow_size // 2, center_y + arrow_size // 2),
            (center_x + arrow_size // 2, center_y + arrow_size // 2)
        ]
        
        # Rotate arrow
        if self.arrow_current_rotation != 0:
            rotated_points = []
            angle = math.radians(self.arrow_current_rotation)
            for px, py in arrow_points:
                rx = center_x + (px - center_x) * math.cos(angle) - (py - center_y) * math.sin(angle)
                ry = center_y + (px - center_x) * math.sin(angle) + (py - center_y) * math.cos(angle)
                rotated_points.append((rx, ry))
            arrow_points = rotated_points
        
        pygame.draw.polygon(surface, self.arrow_color, arrow_points)
    
    def _draw_center_text(self, surface: pygame.Surface) -> None:
        """Draw center text."""
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        color = self.center_text_color[0] if self.center_text_color else (0, 0, 0)
        text_surface = self.font.render(self.center_text, True, color)
        rect = text_surface.get_rect(center=(center_x, center_y))
        surface.blit(text_surface, rect)
    
    def _draw_center_image(self, surface: pygame.Surface) -> None:
        """Draw center image."""
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        # Convert PIL Image to pygame Surface
        icon_pil = self.center_image.resize(
            (self.center_image_size, self.center_image_size),
            Image.Resampling.LANCZOS
        )
        icon_mode = icon_pil.mode
        icon_string = icon_pil.tobytes()
        icon_surface = pygame.image.fromstring(
            icon_string,
            (self.center_image_size, self.center_image_size),
            icon_mode
        )
        
        rect = icon_surface.get_rect(center=(center_x, center_y))
        surface.blit(icon_surface, rect)

