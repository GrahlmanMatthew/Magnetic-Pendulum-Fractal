import argparse
import logging
import os
import time
from pathlib import Path

import numpy as np

from magnetic_pendulum.config import settings
from magnetic_pendulum.config.constants import MAGNET_POSITIONS, SETTLE_RADIUS, SETTLE_SPEED
from magnetic_pendulum.renderer import colorize, save_png
from magnetic_pendulum.simulator import render_frame

logging.basicConfig(
    level=logging.DEBUG if os.environ.get("DEBUG") else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Magnetic pendulum fractal — still PNG renderer")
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
        help="Image width in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--img-height",
        type=int,
        default=settings.STILL_HEIGHT,
        help="Image height in pixels (default %(default)s)",
    )
    parser.add_argument(
        "--extent",
        type=float,
        default=settings.WORLD_EXTENT,
        help="World half-extent (default %(default)s)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Output directory (default %(default)s)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    logger.info(
        "Magnetic Pendulum Fractal (k=%.2f c=%.2f h=%.2f dt=%.3f)",
        args.k,
        args.c,
        args.h,
        args.dt,
    )
    logger.info("Rendering %dx%d", args.width, args.img_height)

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
    logger.info("Simulation done in %.1fs", time.perf_counter() - t0)

    rgb = colorize(magnet_idx, steps, args.max_steps, shade=False)
    out_path = args.output_dir / "fractal.png"
    save_png(rgb, out_path)
    logger.info("Saved to %s", out_path)


if __name__ == "__main__":
    main()
