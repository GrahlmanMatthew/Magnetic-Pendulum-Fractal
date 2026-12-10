import argparse
import logging
import os
import time
from pathlib import Path

import numpy as np

from magnetic_pendulum.config import settings
from magnetic_pendulum.config.constants import MAGNET_POSITIONS, SETTLE_RADIUS, SETTLE_SPEED
from magnetic_pendulum.renderer import colorize, save_gif, save_png
from magnetic_pendulum.simulator import render_frame

logging.basicConfig(
    level=logging.DEBUG if os.environ.get("DEBUG") else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Magnetic pendulum fractal — still PNG and/or zoom GIF"
    )
    parser.add_argument("--animate", action="store_true", help="Render zoom animation GIF")
    parser.add_argument(
        "--still", action="store_true", help="Render still PNG (default if no flag)"
    )
    parser.add_argument(
        "-k", type=float, default=settings.K, help="Restoring force (default %(default)s)"
    )
    parser.add_argument(
        "-c", type=float, default=settings.C, help="Friction damping (default %(default)s)"
    )
    parser.add_argument(
        "--height",
        type=float,
        default=settings.H,
        dest="h",
        help="Bob height above magnets (default %(default)s)",
    )
    parser.add_argument(
        "--dt", type=float, default=settings.DT, help="Integration time step (default %(default)s)"
    )
    parser.add_argument(
        "--max-steps",
        type=int,
        default=settings.MAX_STEPS,
        help="Max integration steps per pixel (default %(default)s)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=settings.STILL_WIDTH,
        help="Still image width in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--img-height",
        type=int,
        default=settings.STILL_HEIGHT,
        help="Still image height in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--extent",
        type=float,
        default=settings.WORLD_EXTENT,
        help="World half-extent for still (default %(default)s)",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=settings.ANIM_FRAMES,
        help="Number of zoom frames (default %(default)s)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=settings.ANIM_FPS,
        help="GIF frames per second (default %(default)s)",
    )
    parser.add_argument(
        "--anim-width",
        type=int,
        default=settings.ANIM_WIDTH,
        help="Animation width in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--anim-height",
        type=int,
        default=settings.ANIM_HEIGHT,
        help="Animation height in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--cx",
        type=float,
        default=settings.ANIM_CENTER_X,
        help="Zoom centre x (default %(default)s)",
    )
    parser.add_argument(
        "--cy",
        type=float,
        default=settings.ANIM_CENTER_Y,
        help="Zoom centre y (default %(default)s)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Output directory (default %(default)s)",
    )
    return parser.parse_args()


def run_still(args: argparse.Namespace) -> None:
    logger.info(
        "Rendering still %dx%d (k=%.2f c=%.2f h=%.2f)",
        args.width,
        args.img_height,
        args.k,
        args.c,
        args.h,
    )
    magnets = np.ascontiguousarray(MAGNET_POSITIONS)
    t0 = time.perf_counter()
    magnet_idx, steps = render_frame(
        args.width,
        args.img_height,
        -args.extent,
        args.extent,
        -args.extent,
        args.extent,
        magnets,
        args.k,
        args.c,
        args.h,
        args.dt,
        args.max_steps,
        SETTLE_RADIUS,
        SETTLE_SPEED,
    )
    elapsed = time.perf_counter() - t0
    logger.info("Simulation done in %.1fs", elapsed)

    rgb = colorize(magnet_idx, steps, args.max_steps, shade=True)
    out_path = args.output_dir / "fractal.png"
    save_png(rgb, out_path)
    logger.info("Saved still to %s", out_path)


def run_animation(args: argparse.Namespace) -> None:
    logger.info(
        "Rendering animation %d frames at %dx%d (zoom centre %.3f, %.3f)",
        args.frames,
        args.anim_width,
        args.anim_height,
        args.cx,
        args.cy,
    )
    magnets = np.ascontiguousarray(MAGNET_POSITIONS)
    frames: list = []
    initial_extent = settings.ANIM_INITIAL_EXTENT
    zoom_factor = settings.ANIM_ZOOM_FACTOR
    base_max_steps = args.max_steps

    for f in range(args.frames):
        half = initial_extent * (zoom_factor ** (-f))
        frame_max_steps = int(
            base_max_steps * (1.0 + settings.ANIM_STEPS_SCALE * f / args.frames)
        )
        x_min = args.cx - half
        x_max = args.cx + half
        y_min = args.cy - half
        y_max = args.cy + half
        logger.info(
            "Frame %d/%d  half_extent=%.4f  max_steps=%d",
            f + 1,
            args.frames,
            half,
            frame_max_steps,
        )

        magnet_idx, steps = render_frame(
            args.anim_width,
            args.anim_height,
            x_min,
            x_max,
            y_min,
            y_max,
            magnets,
            args.k,
            args.c,
            args.h,
            args.dt,
            frame_max_steps,
            SETTLE_RADIUS,
            SETTLE_SPEED,
        )
        rgb = colorize(magnet_idx, steps, frame_max_steps)
        frames.append(rgb)

    out_path = args.output_dir / "fractal_zoom.gif"
    save_gif(frames, out_path, args.fps)
    logger.info("Saved animation to %s", out_path)


def main() -> None:
    args = parse_args()
    logger.info(
        "Magnetic Pendulum Fractal (k=%.2f c=%.2f h=%.2f dt=%.3f)",
        args.k,
        args.c,
        args.h,
        args.dt,
    )

    render_still = args.still or not args.animate
    if render_still:
        run_still(args)
    if args.animate:
        run_animation(args)


if __name__ == "__main__":
    main()
