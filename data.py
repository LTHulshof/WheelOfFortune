"""Data classes for the Lucky Wheel application."""
from dataclasses import dataclass
from typing import List, Optional
from PIL import Image


@dataclass
class WheelData:
    """
    Represents a single item on the wheel.
    
    Args:
        text: Wheel item text
        text_color: Color(s) of item text. If single color, solid color is used.
                   If multiple colors, gradient is applied.
        background_color: Color(s) of item background. If single color, solid color is used.
                          If multiple colors, gradient is applied.
        icon: Item icon (PIL Image), optional
        icon_url: Item icon URL, optional (not supported in this version)
    """
    text: str
    text_color: List[tuple]  # List of RGB tuples
    background_color: List[tuple]  # List of RGB tuples
    icon: Optional[Image.Image] = None
    icon_url: Optional[str] = None

