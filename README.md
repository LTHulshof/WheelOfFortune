# Lucky Wheel Python

A Python implementation of the Lucky Wheel library, originally written for Android. This version uses Pygame for rendering and animations.

## Features

- Customizable wheel with multiple items
- Smooth rotation animations with configurable speed
- Support for text and icons on wheel slices
- Gradient colors for backgrounds and text
- Arrow animations
- Event listeners for rotation completion
- Customizable appearance (strokes, separators, corner points, etc.)

## Installation

First, create a virtual environment (recommended):

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Or install directly (not recommended on system-managed Python):

```bash
pip install -r requirements.txt
```

## Quick Start

```python
import pygame
from lucky_wheel_view import LuckyWheelView
from data import WheelData

# Initialize pygame
pygame.init()
screen = pygame.display.set_mode((800, 600))

# Create wheel data
wheel_data = [
    WheelData(
        text="Item 1",
        text_color=[(255, 255, 255)],
        background_color=[(255, 0, 0)]
    ),
    WheelData(
        text="Item 2",
        text_color=[(0, 0, 0)],
        background_color=[(0, 255, 0)]
    ),
    # ... more items
]

# Create lucky wheel
lucky_wheel = LuckyWheelView(size=500, x=150, y=50)
lucky_wheel.set_wheel_data(wheel_data)

# Set listeners
def on_rotation_complete(wheel_data):
    print(f"Winner: {wheel_data.text}")

lucky_wheel.set_listeners(rotation_complete=on_rotation_complete)

# Main loop
running = True
clock = pygame.time.Clock()
while running:
    delta_time = clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            lucky_wheel.rotate_wheel()
    
    lucky_wheel.update(delta_time)
    screen.fill((240, 240, 240))
    lucky_wheel.draw(screen)
    pygame.display.flip()

pygame.quit()
```

## Run Example

With virtual environment:

```bash
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```

Or use the provided script:

```bash
./run_example.sh
```

## API Reference

### LuckyWheelView

Main widget for the lucky wheel with arrows and controls.

#### Methods

- `set_wheel_data(wheel_data: List[WheelData])` - Set wheel items
- `rotate_wheel()` - Start wheel rotation
- `set_listeners(rotation_complete, rotation_status)` - Set event listeners
- `draw_wheel_stroke(draw, color, thickness)` - Configure stroke
- `draw_item_separator(draw, color, thickness)` - Configure separators
- `draw_corner_points(draw, each_slice, use_random, color, radius)` - Configure corner points

### WheelData

Represents a single wheel item.

```python
WheelData(
    text: str,
    text_color: List[tuple],  # List of RGB tuples
    background_color: List[tuple],  # List of RGB tuples
    icon: Optional[Image.Image] = None
)
```

## License

Same as the original Android project (Apache 2.0).

