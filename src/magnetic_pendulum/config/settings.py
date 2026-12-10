import os

# Physics parameters
K: float = float(os.environ.get("MPF_K", 0.5))
C: float = float(os.environ.get("MPF_C", 0.1))
H: float = float(os.environ.get("MPF_H", 0.3))

# Integration
DT: float = float(os.environ.get("MPF_DT", 0.05))
MAX_STEPS: int = int(os.environ.get("MPF_MAX_STEPS", 20000))

# Still render
STILL_WIDTH: int = int(os.environ.get("MPF_WIDTH", 800))
STILL_HEIGHT: int = int(os.environ.get("MPF_HEIGHT", 800))
WORLD_EXTENT: float = float(os.environ.get("MPF_EXTENT", 2.0))
