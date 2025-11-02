"""Constants for the Lucky Wheel application."""
from enum import Enum


class RotationDirection(Enum):
    """Rotation direction constants."""
    CLOCKWISE = "clockwise"
    COUNTER_CLOCKWISE = "counter_clockwise"


class RotationSpeed(Enum):
    """Rotation speed constants."""
    FAST = "fast"
    NORMAL = "normal"
    SLOW = "slow"


class RotationStatus(Enum):
    """Rotation status constants."""
    ROTATING = "rotating"
    IDLE = "idle"
    COMPLETED = "completed"
    CANCELED = "canceled"


class TextOrientation(Enum):
    """Text orientation constants."""
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    VERTICAL_TO_CENTER = "vertical_to_center"
    VERTICAL_TO_CORNER = "vertical_to_corner"


class ArrowPosition(Enum):
    """Arrow position constants."""
    TOP = "top"
    CENTER = "center"

