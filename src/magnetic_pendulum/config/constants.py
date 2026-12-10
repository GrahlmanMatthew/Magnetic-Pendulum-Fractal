import numpy as np

# Three magnets on the unit circle at 120-degree spacing
MAGNET_POSITIONS: np.ndarray = np.array(
    [
        [np.cos(np.radians(0)), np.sin(np.radians(0))],
        [np.cos(np.radians(120)), np.sin(np.radians(120))],
        [np.cos(np.radians(240)), np.sin(np.radians(240))],
    ],
    dtype=np.float64,
)

SETTLE_RADIUS: float = 0.2
SETTLE_SPEED: float = 0.1

# RBY palette: (R, G, B) uint8
MAGNET_COLORS: np.ndarray = np.array(
    [
        [192, 57, 43],   # deep crimson — magnet 0
        [41, 128, 185],  # royal blue   — magnet 1
        [241, 196, 15],  # amber yellow — magnet 2
    ],
    dtype=np.uint8,
)

# Near-black fallback for pixels that never settle; appears as a dark outline
# rather than a grey patch so it doesn't look like mixed color
UNSETTLED_COLOR: np.ndarray = np.array([10, 10, 10], dtype=np.uint8)
