from app.strip import Strip
import numpy as np


def rainbow_colors(n: int = 256):
    """Return list of (R,G,B) tuples forming a rainbow gradient."""
    x = np.linspace(0, 1, n)
    r = np.sin(2 * np.pi * x) * 127 + 128
    g = np.sin(2 * np.pi * x + 2 * np.pi / 3) * 127 + 128
    b = np.sin(2 * np.pi * x + 4 * np.pi / 3) * 127 + 128
    colors = np.stack([r, g, b], axis=1).astype(np.uint8)
    return [tuple(c) for c in colors]


if __name__ == "__main__":
    strip = Strip.default()
    try:
        # strip.transition([0], (0, 0, 0))
        colors = np.array(
            [
                (255, 0, 0),  # red
                (255, 127, 0),  # orange
                (255, 255, 0),  # yellow
                (0, 255, 0),  # green
                (0, 0, 255),  # blue
                (75, 0, 130),  # indigo
                (148, 0, 211),  # violet
            ]
        )
        colors = np.array(rainbow_colors())
        breakpoint()
        while True:
            for color in colors:
                strip.bullet(range(150), color, width=5, auto_clear=False)
                strip.swipe(range(len(strip.pixels)), color, 2000)

    finally:
        strip.turn_off()
