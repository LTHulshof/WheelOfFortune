"""Listener interfaces for wheel events."""
from typing import Protocol

# Use absolute imports to support both package and script usage
try:
    # Try absolute imports first (when run as script)
    from data import WheelData
    from constants import RotationStatus
except ImportError:
    # Fall back to relative imports (when used as package)
    from .data import WheelData
    from .constants import RotationStatus


class RotationCompleteListener(Protocol):
    """Listener for when rotation completes."""
    
    def on_rotation_complete(self, wheel_data: WheelData) -> None:
        """Called when wheel rotation completes.
        
        Args:
            wheel_data: The winning wheel data item
        """
        ...


class RotationStatusListener(Protocol):
    """Listener for rotation status changes."""
    
    def on_rotation_status(self, status: RotationStatus) -> None:
        """Called when rotation status changes.
        
        Args:
            status: The new rotation status
        """
        ...

