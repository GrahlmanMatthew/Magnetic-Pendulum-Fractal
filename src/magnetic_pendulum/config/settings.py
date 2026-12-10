import os

# Physics parameters
K: float = float(os.environ.get("MPF_K", 0.5))
C: float = float(os.environ.get("MPF_C", 0.02))
H: float = float(os.environ.get("MPF_H", 0.3))

# Integration
DT: float = float(os.environ.get("MPF_DT", 0.05))
MAX_STEPS: int = int(os.environ.get("MPF_MAX_STEPS", 20000))

# Still render
STILL_WIDTH: int = int(os.environ.get("MPF_WIDTH", 800))
STILL_HEIGHT: int = int(os.environ.get("MPF_HEIGHT", 800))
WORLD_EXTENT: float = float(os.environ.get("MPF_EXTENT", 2.0))

# Animation
ANIM_WIDTH: int = int(os.environ.get("MPF_ANIM_WIDTH", 400))
ANIM_HEIGHT: int = int(os.environ.get("MPF_ANIM_HEIGHT", 400))
ANIM_FRAMES: int = int(os.environ.get("MPF_FRAMES", 80))
ANIM_FPS: int = int(os.environ.get("MPF_FPS", 12))
ANIM_ZOOM_FACTOR: float = float(os.environ.get("MPF_ZOOM_FACTOR", 1.08))
# Target near a triple-boundary (empirically chosen)
ANIM_CENTER_X: float = float(os.environ.get("MPF_CX", 0.05))
ANIM_CENTER_Y: float = float(os.environ.get("MPF_CY", 0.55))
ANIM_INITIAL_EXTENT: float = float(os.environ.get("MPF_INITIAL_EXTENT", 1.5))
# Raise max steps per frame as we zoom: multiplied by frame index factor
ANIM_STEPS_SCALE: float = float(os.environ.get("MPF_STEPS_SCALE", 1.5))
