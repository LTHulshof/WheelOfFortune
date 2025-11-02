"""Settings for the Lucky Wheel application."""
from constants import (
    RotationDirection,
    RotationSpeed,
    RotationStatus,
    TextOrientation,
    ArrowPosition
)

# Game Settings
REMOVE_WINNERS_FROM_WHEEL = True  # If True, winners are removed from the wheel after winning
SHOW_WINNERS_LIST = True  # If True, display winners list on the right side of the window
USE_GRADIENT_SLICES = True  # If True, slices use gradients instead of solid colors (prevents color repetition)

# Winner Removal Settings (only used if REMOVE_WINNERS_FROM_WHEEL = True)
REMOVE_WINNER_DELAY_MS = 0  # Delay in milliseconds before removing winner (0 = remove immediately)
REMOVE_WINNER_ON_NEXT_SPIN = False  # If True, remove winner only when wheel is spun again (overrides delay)

# Rotation Settings
ROTATION_DIRECTION = RotationDirection.CLOCKWISE  # CLOCKWISE or COUNTER_CLOCKWISE
ROTATION_SPEED = RotationSpeed.NORMAL  # FAST, NORMAL, or SLOW
ROTATION_TIME_MS = 5000  # Rotation duration in milliseconds

# Text Settings
TEXT_ORIENTATION = TextOrientation.HORIZONTAL  # HORIZONTAL, VERTICAL, VERTICAL_TO_CENTER, or VERTICAL_TO_CORNER

# Arrow Settings
ARROW_POSITION = ArrowPosition.TOP  # TOP or CENTER

