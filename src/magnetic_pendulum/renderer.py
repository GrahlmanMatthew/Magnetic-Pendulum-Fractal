from pathlib import Path

import numpy as np
from PIL import Image

from magnetic_pendulum.config.constants import MAGNET_COLORS, UNSETTLED_COLOR


def colorize(
    magnet_idx: np.ndarray,
    steps: np.ndarray,
    max_steps: int,
    colors: np.ndarray = MAGNET_COLORS,
    unsettled_color: np.ndarray = UNSETTLED_COLOR,
    shade: bool = True,
) -> np.ndarray:
    """Convert (magnet_idx, steps) arrays into an RGB uint8 image array.

    With shade=True, brightness varies from 1.0 (fastest settler) to 0.75
    (slowest settler), normalised against the actual step range in the frame.
    The 0.75 floor keeps all hues vivid — yellow at 75% still looks clearly
    yellow, not olive or grey. shade=False produces flat, unshaded colors.
    """
    height, width = magnet_idx.shape
    rgb = np.zeros((height, width, 3), dtype=np.uint8)

    if shade:
        settled_steps = steps[magnet_idx >= 0]
        if settled_steps.size > 0:
            actual_min = float(settled_steps.min())
            actual_max = float(settled_steps.max())
            span = actual_max - actual_min if actual_max > actual_min else 1.0
        else:
            actual_min, span = 0.0, 1.0

        t = np.where(magnet_idx >= 0, (steps.astype(np.float64) - actual_min) / span, 0.0)
        # Linear curve, floor at 0.85: fast → 1.0, slow → 0.85
        brightness = 0.85 + 0.15 * (1.0 - t)
    else:
        brightness = np.ones((height, width), dtype=np.float64)

    for i in range(colors.shape[0]):
        mask = magnet_idx == i
        for ch in range(3):
            rgb[:, :, ch] = np.where(
                mask,
                np.clip(colors[i, ch] * brightness, 0, 255).astype(np.uint8),
                rgb[:, :, ch],
            )

    for ch in range(3):
        rgb[:, :, ch] = np.where(magnet_idx < 0, unsettled_color[ch], rgb[:, :, ch])

    return rgb


def save_png(rgb: np.ndarray, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgb, "RGB").save(path, optimize=True)


def save_gif(frames: list[np.ndarray], path: Path, fps: int) -> None:
    """Save frames as a ping-pong looping GIF."""
    path.parent.mkdir(parents=True, exist_ok=True)
    ping_pong = frames + frames[-2:0:-1]

    pil_frames = []
    for frame in ping_pong:
        img = Image.fromarray(frame, "RGB")
        # Quantise to 256 colors, no dithering, for clean band edges
        img = img.quantize(colors=256, dither=Image.Dither.NONE)
        pil_frames.append(img)

    duration_ms = int(1000 / fps)
    pil_frames[0].save(
        path,
        save_all=True,
        append_images=pil_frames[1:],
        loop=0,
        duration=duration_ms,
        optimize=True,
    )
