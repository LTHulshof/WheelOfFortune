"""Core wheel view implementation with drawing and rotation logic."""
import math
import random
import pygame
from typing import List, Optional
from PIL import Image

# Use absolute imports to support both package and script usage
try:
    # Try absolute imports first (when run as script)
    from data import WheelData
    from constants import (
        RotationDirection, RotationSpeed, RotationStatus,
        TextOrientation
    )
    from listeners import RotationCompleteListener, RotationStatusListener
    try:
        from settings import USE_GRADIENT_SLICES
    except ImportError:
        USE_GRADIENT_SLICES = False
except ImportError:
    # Fall back to relative imports (when used as package)
    from .data import WheelData
    from .constants import (
        RotationDirection, RotationSpeed, RotationStatus,
        TextOrientation
    )
    from .listeners import RotationCompleteListener, RotationStatusListener
    try:
        from .settings import USE_GRADIENT_SLICES
    except ImportError:
        USE_GRADIENT_SLICES = False


class WheelView:
    """Core wheel view that handles drawing and rotation."""
    
    def __init__(self, size: int = 500):
        """Initialize wheel view.
        
        Args:
            size: Size of the wheel (diameter)
        """
        self.size = size
        self.radius = size // 2
        self.center = size // 2
        
        self.wheel_data: List[WheelData] = []
        self.current_rotation = 0.0
        self.destination_rotation = 0.0
        self.is_rotating = False
        self.rotation_progress = 0.0
        
        # Rotation settings
        self.rotation_direction = RotationDirection.CLOCKWISE
        self.rotation_speed = RotationSpeed.NORMAL
        self.rotation_speed_multiplier = 1.0
        self.rotate_time_ms = 5000
        self.stop_center_of_item = False
        
        # Appearance settings
        self.draw_wheel_stroke = False
        self.wheel_stroke_color = [(0, 0, 0)]
        self.wheel_stroke_thickness = 4
        
        self.draw_item_separator = False
        self.item_separator_color = [(0, 0, 0)]
        self.item_separator_thickness = 2
        
        self.draw_center_point = False
        self.center_point_color = (255, 255, 255)
        self.center_point_radius = 20
        
        self.draw_corner_points = False
        self.corner_points_each_slice = 1
        self.corner_points_radius = 4
        self.use_random_corner_points_color = True
        self.corner_points_color = []
        
        # Text settings
        self.text_orientation = TextOrientation.HORIZONTAL
        self.text_padding = 4
        self.text_size = 16
        self.text_letter_spacing = 0.1
        self.text_position_fraction = 0.7
        
        # Icon settings
        self.icon_size_multiplier = 1.0
        self.icon_position_fraction = 0.5
        
        # Listeners
        self.rotation_complete_listener: Optional[RotationCompleteListener] = None
        self.rotation_status_listener: Optional[RotationStatusListener] = None
        
        # Pygame font
        pygame.font.init()
        self.font = pygame.font.Font(None, self.text_size)
    
    def set_wheel_data(self, wheel_data: List[WheelData]) -> None:
        """Set the wheel data items.
        
        Args:
            wheel_data: List of wheel data items
        """
        self.wheel_data = wheel_data
    
    def set_rotate_direction(self, direction: RotationDirection) -> None:
        """Set rotation direction."""
        self.rotation_direction = direction
    
    def stop_center_of_item(self, stop_center: bool) -> None:
        """Set whether to stop at center of item."""
        self.stop_center_of_item = stop_center
    
    def set_rotate_time(self, time_ms: int) -> None:
        """Set rotation duration in milliseconds."""
        self.rotate_time_ms = time_ms
    
    def set_rotate_speed(self, speed: RotationSpeed) -> None:
        """Set rotation speed."""
        self.rotation_speed = speed
    
    def set_rotate_speed_multiplier(self, multiplier: float) -> None:
        """Set rotation speed multiplier."""
        self.rotation_speed_multiplier = multiplier
    
    def draw_wheel_stroke_config(self, draw: bool, color: List[tuple], thickness: float) -> None:
        """Configure wheel stroke."""
        self.draw_wheel_stroke = draw
        self.wheel_stroke_color = color
        self.wheel_stroke_thickness = thickness
    
    def draw_item_separator_config(self, draw: bool, color: List[tuple], thickness: float) -> None:
        """Configure item separator."""
        self.draw_item_separator = draw
        self.item_separator_color = color
        self.item_separator_thickness = thickness
    
    def draw_center_point_config(self, draw: bool, color: tuple, radius: float) -> None:
        """Configure center point."""
        self.draw_center_point = draw
        self.center_point_color = color
        self.center_point_radius = radius
    
    def draw_corner_points_config(
        self, draw: bool, each_slice: int, use_random: bool,
        color: List[tuple], radius: float
    ) -> None:
        """Configure corner points."""
        self.draw_corner_points = draw
        self.corner_points_each_slice = each_slice
        self.use_random_corner_points_color = use_random
        self.corner_points_color = color
        self.corner_points_radius = radius
    
    def set_text_orientation(self, orientation: TextOrientation) -> None:
        """Set text orientation."""
        self.text_orientation = orientation
    
    def set_text_padding(self, padding: float) -> None:
        """Set text padding."""
        self.text_padding = padding
    
    def set_text_size(self, size: int) -> None:
        """Set text size."""
        self.text_size = size
        self.font = pygame.font.Font(None, size)
    
    def set_icon_size_multiplier(self, multiplier: float) -> None:
        """Set icon size multiplier."""
        self.icon_size_multiplier = multiplier
    
    def set_icon_position_fraction(self, fraction: float) -> None:
        """Set icon position fraction."""
        self.icon_position_fraction = fraction
    
    def set_listeners(
        self,
        rotation_complete: Optional[RotationCompleteListener] = None,
        rotation_status: Optional[RotationStatusListener] = None
    ) -> None:
        """Set event listeners."""
        self.rotation_complete_listener = rotation_complete
        self.rotation_status_listener = rotation_status
    
    def _get_rotation_value_for_index(self, index: int) -> float:
        """Calculate rotation angle for item index."""
        if not self.wheel_data:
            return 0.0
        
        sweep_angle = 360.0 / len(self.wheel_data)
        half_sweep = sweep_angle / 2
        item_angle = sweep_angle * (index + 1)
        
        # Rotation speed multipliers
        speed_mult = {
            RotationSpeed.FAST: 15,
            RotationSpeed.NORMAL: 10,
            RotationSpeed.SLOW: 5
        }[self.rotation_speed] * self.rotation_speed_multiplier
        
        if self.rotation_direction == RotationDirection.CLOCKWISE:
            if self.stop_center_of_item:
                rotation_angle = 270 - item_angle + half_sweep
            else:
                max_range = int(sweep_angle) - 1
                stop_position = random.randint(1, max_range) if max_range > 0 else 1
                rotation_angle = 270 - item_angle + stop_position
            
            return (360 * speed_mult) + rotation_angle
        else:  # COUNTER_CLOCKWISE
            if self.stop_center_of_item:
                rotation_angle = -270 + item_angle - half_sweep
            else:
                max_range = int(sweep_angle) - 1
                stop_position = random.randint(1, max_range) if max_range > 0 else 1
                rotation_angle = -270 + item_angle - stop_position
            
            return -((360 * speed_mult) + rotation_angle)
    
    def _rotate_to_index(self, index: int) -> None:
        """Rotate wheel to specific item index.
        
        Args:
            index: Item index (0-based)
        """
        if index < 0 or index >= len(self.wheel_data):
            raise ValueError(f"Index {index} out of range [0, {len(self.wheel_data) - 1}]")
        
        self.destination_rotation = self._get_rotation_value_for_index(index)
        self.is_rotating = True
        self.rotation_progress = 0.0
        
        if self.rotation_status_listener:
            self.rotation_status_listener.on_rotation_status(RotationStatus.ROTATING)
    
    def rotate_wheel(self) -> None:
        """Rotate the wheel."""
        if not self.wheel_data:
            return
        
        index = random.randint(0, len(self.wheel_data) - 1)
        self._rotate_to_index(index)
    
    def reset_wheel(self) -> None:
        """Reset wheel to initial position."""
        self.current_rotation = 0.0
        self.is_rotating = False
        self.rotation_progress = 0.0
        
        if self.rotation_status_listener:
            self.rotation_status_listener.on_rotation_status(RotationStatus.IDLE)
    
    def update(self, delta_time_ms: float) -> None:
        """Update wheel rotation.
        
        Args:
            delta_time_ms: Time since last update in milliseconds
        """
        if not self.is_rotating:
            return
        
        self.rotation_progress += delta_time_ms
        progress = min(1.0, self.rotation_progress / self.rotate_time_ms)
        
        # Decelerate interpolation
        ease_out = 1 - (1 - progress) ** 3
        
        # Calculate current rotation
        rotation_delta = self.destination_rotation * ease_out
        self.current_rotation = rotation_delta
        
        if progress >= 1.0:
            self.is_rotating = False
            self.current_rotation = self.destination_rotation
            
            # Determine winning item
            if self.wheel_data:
                # Calculate which item the arrow points to (at 270 degrees / top)
                normalized_rotation = self.current_rotation % 360
                if normalized_rotation < 0:
                    normalized_rotation += 360
                
                # Arrow points to 270 degrees (top)
                arrow_angle = 270.0
                wheel_angle = (arrow_angle - normalized_rotation) % 360
                if wheel_angle < 0:
                    wheel_angle += 360
                
                sweep_angle = 360.0 / len(self.wheel_data)
                winning_index = int(wheel_angle / sweep_angle) % len(self.wheel_data)
                
                if self.rotation_complete_listener:
                    self.rotation_complete_listener.on_rotation_complete(
                        self.wheel_data[winning_index]
                    )
                
                if self.rotation_status_listener:
                    self.rotation_status_listener.on_rotation_status(RotationStatus.COMPLETED)
    
    def _interpolate_color(self, colors: List[tuple], t: float) -> tuple:
        """Interpolate between colors for gradient."""
        if len(colors) == 1:
            return colors[0]
        
        if t <= 0:
            return colors[0]
        if t >= 1:
            return colors[-1]
        
        segment = 1.0 / (len(colors) - 1)
        index = int(t / segment)
        index = min(index, len(colors) - 2)
        
        local_t = (t - index * segment) / segment
        c1 = colors[index]
        c2 = colors[index + 1]
        
        return (
            int(c1[0] + (c2[0] - c1[0]) * local_t),
            int(c1[1] + (c2[1] - c1[1]) * local_t),
            int(c1[2] + (c2[2] - c1[2]) * local_t)
        )
    
    def draw(self, surface: pygame.Surface) -> None:
        """Draw the wheel on the surface.
        
        Args:
            surface: Pygame surface to draw on
        """
        if not self.wheel_data:
            return
        
        # Create a temporary surface for the wheel
        # Account for rim extending beyond wheel - add padding for rim
        rim_padding = int(self.wheel_stroke_thickness) if self.draw_wheel_stroke else 0
        total_size = self.size + (rim_padding * 2)
        wheel_surface = pygame.Surface((total_size, total_size), pygame.SRCALPHA)
        
        # Adjust center for the larger surface
        adjusted_center = total_size // 2
        adjusted_radius = self.radius
        
        # Draw wheel background first (fills any gaps) - solid background
        # Draw a filled circle first to ensure no gaps at edges
        if self.wheel_data:
            # Use the first item's background color as base (or black)
            base_color = self.wheel_data[0].background_color[0] if self.wheel_data[0].background_color else (0, 0, 0)
            pygame.draw.circle(
                wheel_surface, base_color,
                (adjusted_center, adjusted_center),
                int(adjusted_radius + 2)  # Extend slightly
            )
        
        # Draw wheel background (rim - drawn as outer circle)
        if self.draw_wheel_stroke:
            color = self._interpolate_color(self.wheel_stroke_color, 0.5)
            # Draw rim: outer edge extends beyond wheel radius
            rim_outer_radius = adjusted_radius + self.wheel_stroke_thickness
            # Draw rim as thick circle outline at the outer edge
            pygame.draw.circle(
                wheel_surface, color,
                (adjusted_center, adjusted_center),
                int(rim_outer_radius),
                int(self.wheel_stroke_thickness)
            )
        
        # Draw wheel items
        sweep_angle = 360.0 / len(self.wheel_data)
        
        for i, item in enumerate(self.wheel_data):
            start_angle = i * sweep_angle
            
            # Draw arc/slice (use adjusted center)
            rect = pygame.Rect(0, 0, adjusted_radius * 2, adjusted_radius * 2)
            rect.center = (adjusted_center, adjusted_center)
            
            # Draw the slice with background color
            # Each slice has one solid color (gradient is created by varying colors across slices)
            bg_colors = item.background_color if item.background_color else [(0, 0, 0)]
            color = bg_colors[0]  # Use first color (each slice is one solid color)
            
            # Draw slice as a filled arc/sector using polygon
            # Calculate points for the slice with slight overlap at edges
            points = []
            num_points = max(int(sweep_angle) * 2 + 1, 10)  # More points for smoother arc
            for j in range(num_points + 1):
                # Calculate angle - cover full slice including boundaries
                if num_points > 0:
                    angle_deg = start_angle + (j * sweep_angle / num_points)
                else:
                    angle_deg = start_angle
                angle = math.radians(angle_deg)
                # Extend slightly beyond radius to ensure full coverage
                radius_extension = adjusted_radius + 2  # Extension to prevent gaps
                x = adjusted_center + radius_extension * math.cos(angle)
                y = adjusted_center + radius_extension * math.sin(angle)
                points.append((int(x), int(y)))
            
            if len(points) >= 2:
                # Create a polygon for the slice - center point + arc points
                slice_points = [(adjusted_center, adjusted_center)] + points
                
                # Draw filled polygon to avoid gaps
                pygame.draw.polygon(wheel_surface, color, slice_points)
            
            # Draw item separator
            if self.draw_item_separator:
                angle_rad = math.radians(start_angle)
                end_x = adjusted_center + adjusted_radius * math.cos(angle_rad)
                end_y = adjusted_center + adjusted_radius * math.sin(angle_rad)
                sep_color = self.item_separator_color[0] if self.item_separator_color else (0, 0, 0)
                pygame.draw.line(
                    wheel_surface, sep_color,
                    (adjusted_center, adjusted_center), (end_x, end_y),
                    int(self.item_separator_thickness)
                )
            
            # Draw text (pass adjusted center)
            self._draw_text(wheel_surface, item, start_angle, sweep_angle, i, adjusted_center, adjusted_radius)
            
            # Draw icon (pass adjusted center)
            if item.icon:
                self._draw_icon(wheel_surface, item, i, start_angle, sweep_angle, adjusted_center, adjusted_radius)
        
        # Draw corner points
        if self.draw_corner_points:
            self._draw_corner_points(wheel_surface, adjusted_center, adjusted_radius)
        
        # Draw center point
        if self.draw_center_point:
            pygame.draw.circle(
                wheel_surface, self.center_point_color,
                (adjusted_center, adjusted_center),
                int(self.center_point_radius)
            )
        
        # Rotate the entire wheel surface
        if self.current_rotation != 0:
            rotated = pygame.transform.rotate(wheel_surface, -self.current_rotation)
            # Rotated surfaces are larger due to rotation
            rotated_size = rotated.get_width()
            # The surface passed in should be at least total_size (size + rim_padding*2)
            # But it might be larger if it needs to accommodate rotation
            surface_width = surface.get_width()
            surface_height = surface.get_height()
            # Center the rotated surface within the available surface
            offset_x = (surface_width - rotated_size) // 2
            offset_y = (surface_height - rotated_size) // 2
            surface.blit(rotated, (offset_x, offset_y))
        else:
            # Blit with offset - center the wheel with rim equally on all sides
            # The surface passed in is total_size, and wheel_surface is also total_size
            # We want to center it, so calculate offset
            surface_width = surface.get_width()
            surface_height = surface.get_height()
            offset_x = (surface_width - total_size) // 2
            offset_y = (surface_height - total_size) // 2
            surface.blit(wheel_surface, (offset_x, offset_y))
    
    def _draw_text(
        self, surface: pygame.Surface, item: WheelData,
        start_angle: float, sweep_angle: float, index: int,
        center: float = None, radius: float = None
    ) -> None:
        """Draw text on wheel slice."""
        if center is None:
            center = self.center
        if radius is None:
            radius = self.radius
            
        middle_angle = start_angle + sweep_angle / 2
        middle_angle_rad = math.radians(middle_angle)
        
        # Calculate text position
        text_radius = radius - self.text_padding - self.text_size
        
        if self.text_orientation == TextOrientation.HORIZONTAL:
            # Draw text along arc
            x = center + text_radius * math.cos(middle_angle_rad)
            y = center + text_radius * math.sin(middle_angle_rad)
            
            # Render text
            text_color = item.text_color[0] if item.text_color else (0, 0, 0)
            text_surface = self.font.render(item.text, True, text_color)
            
            # Rotate text to align with slice
            rotated_text = pygame.transform.rotate(text_surface, -middle_angle - 90)
            rect = rotated_text.get_rect(center=(x, y))
            surface.blit(rotated_text, rect)
        
        elif self.text_orientation == TextOrientation.VERTICAL_TO_CENTER:
            text_radius = radius * self.text_position_fraction
            x = center + text_radius * math.cos(middle_angle_rad)
            y = center + text_radius * math.sin(middle_angle_rad)
            
            text_color = item.text_color[0] if item.text_color else (0, 0, 0)
            text_surface = self.font.render(item.text, True, text_color)
            
            # Rotate to be perpendicular to radius
            rotation_angle = middle_angle + 180
            rotated_text = pygame.transform.rotate(text_surface, -rotation_angle)
            rect = rotated_text.get_rect(center=(x, y))
            surface.blit(rotated_text, rect)
        
        else:  # VERTICAL_TO_CORNER or VERTICAL
            text_radius = radius * self.text_position_fraction
            x = center + text_radius * math.cos(middle_angle_rad)
            y = center + text_radius * math.sin(middle_angle_rad)
            
            text_color = item.text_color[0] if item.text_color else (0, 0, 0)
            text_surface = self.font.render(item.text, True, text_color)
            
            rotated_text = pygame.transform.rotate(text_surface, -middle_angle)
            rect = rotated_text.get_rect(center=(x, y))
            surface.blit(rotated_text, rect)
    
    def _draw_icon(
        self, surface: pygame.Surface, item: WheelData,
        index: int, start_angle: float, sweep_angle: float,
        center: float = None, radius: float = None
    ) -> None:
        """Draw icon on wheel slice."""
        if center is None:
            center = self.center
        if radius is None:
            radius = self.radius
            
        middle_angle = start_angle + sweep_angle / 2
        middle_angle_rad = math.radians(middle_angle)
        
        icon_radius = radius * self.icon_position_fraction
        x = center + icon_radius * math.cos(middle_angle_rad)
        y = center + icon_radius * math.sin(middle_angle_rad)
        
        # Convert PIL Image to pygame Surface
        icon_size = int(36 * self.icon_size_multiplier)
        icon_pil = item.icon.resize((icon_size, icon_size), Image.Resampling.LANCZOS)
        icon_mode = icon_pil.mode
        icon_string = icon_pil.tobytes()
        icon_surface = pygame.image.fromstring(icon_string, (icon_size, icon_size), icon_mode)
        
        # Rotate icon
        rotated_icon = pygame.transform.rotate(icon_surface, -middle_angle - 90)
        rect = rotated_icon.get_rect(center=(x, y))
        surface.blit(rotated_icon, rect)
    
    def _draw_corner_points(self, surface: pygame.Surface, center: float = None, radius: float = None) -> None:
        """Draw corner points around wheel."""
        if not self.wheel_data:
            return
        
        if center is None:
            center = self.center
        if radius is None:
            radius = self.radius
        
        points_on_circle = len(self.wheel_data) * (1 + self.corner_points_each_slice)
        angle_step = 2 * math.pi / points_on_circle
        
        for i in range(points_on_circle):
            angle = i * angle_step
            point_radius = radius - self.corner_points_radius * 2
            x = center + point_radius * math.cos(angle)
            y = center + point_radius * math.sin(angle)
            
            if self.use_random_corner_points_color:
                color = (
                    random.randint(0, 255),
                    random.randint(0, 255),
                    random.randint(0, 255)
                )
            elif self.corner_points_color:
                color = random.choice(self.corner_points_color)
            else:
                color = (255, 255, 255)
            
            pygame.draw.circle(surface, color, (int(x), int(y)), int(self.corner_points_radius))

