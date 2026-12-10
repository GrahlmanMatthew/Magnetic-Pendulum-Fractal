import numpy as np
from numba import njit, prange


@njit
def _compute_acceleration(
    x: float,
    y: float,
    vx: float,
    vy: float,
    magnets: np.ndarray,
    k: float,
    c: float,
    h: float,
) -> tuple[float, float]:
    ax = -k * x - c * vx
    ay = -k * y - c * vy
    for i in range(magnets.shape[0]):
        mx, my = magnets[i, 0], magnets[i, 1]
        dx = mx - x
        dy = my - y
        dist_sq = dx * dx + dy * dy
        denom = (dist_sq + h * h) ** 1.5
        ax += dx / denom
        ay += dy / denom
    return ax, ay


@njit
def _rk4_step(
    x: float,
    y: float,
    vx: float,
    vy: float,
    magnets: np.ndarray,
    k: float,
    c: float,
    h: float,
    dt: float,
) -> tuple[float, float, float, float]:
    ax1, ay1 = _compute_acceleration(x, y, vx, vy, magnets, k, c, h)
    k1x, k1y, k1vx, k1vy = vx, vy, ax1, ay1

    ax2, ay2 = _compute_acceleration(
        x + 0.5 * dt * k1x,
        y + 0.5 * dt * k1y,
        vx + 0.5 * dt * k1vx,
        vy + 0.5 * dt * k1vy,
        magnets,
        k,
        c,
        h,
    )
    k2x, k2y, k2vx, k2vy = (
        vx + 0.5 * dt * k1vx,
        vy + 0.5 * dt * k1vy,
        ax2,
        ay2,
    )

    ax3, ay3 = _compute_acceleration(
        x + 0.5 * dt * k2x,
        y + 0.5 * dt * k2y,
        vx + 0.5 * dt * k2vx,
        vy + 0.5 * dt * k2vy,
        magnets,
        k,
        c,
        h,
    )
    k3x, k3y, k3vx, k3vy = (
        vx + 0.5 * dt * k2vx,
        vy + 0.5 * dt * k2vy,
        ax3,
        ay3,
    )

    ax4, ay4 = _compute_acceleration(
        x + dt * k3x,
        y + dt * k3y,
        vx + dt * k3vx,
        vy + dt * k3vy,
        magnets,
        k,
        c,
        h,
    )
    k4x, k4y, k4vx, k4vy = vx + dt * k3vx, vy + dt * k3vy, ax4, ay4

    new_x = x + (dt / 6.0) * (k1x + 2.0 * k2x + 2.0 * k3x + k4x)
    new_y = y + (dt / 6.0) * (k1y + 2.0 * k2y + 2.0 * k3y + k4y)
    new_vx = vx + (dt / 6.0) * (k1vx + 2.0 * k2vx + 2.0 * k3vx + k4vx)
    new_vy = vy + (dt / 6.0) * (k1vy + 2.0 * k2vy + 2.0 * k3vy + k4vy)
    return new_x, new_y, new_vx, new_vy


@njit
def simulate_pixel(
    x0: float,
    y0: float,
    magnets: np.ndarray,
    k: float,
    c: float,
    h: float,
    dt: float,
    max_steps: int,
    settle_radius: float,
    settle_speed: float,
) -> tuple[int, int]:
    """Integrate from (x0, y0) until the bob settles or max_steps is reached.

    Returns (magnet_index, steps). magnet_index == -1 means never settled.
    """
    x, y, vx, vy = x0, y0, 0.0, 0.0
    settle_radius_sq = settle_radius * settle_radius
    settle_speed_sq = settle_speed * settle_speed
    for step in range(max_steps):
        x, y, vx, vy = _rk4_step(x, y, vx, vy, magnets, k, c, h, dt)
        speed_sq = vx * vx + vy * vy
        if speed_sq < settle_speed_sq:
            for i in range(magnets.shape[0]):
                dx = magnets[i, 0] - x
                dy = magnets[i, 1] - y
                if dx * dx + dy * dy < settle_radius_sq:
                    return i, step
    return -1, max_steps


@njit(parallel=True)
def render_frame(
    width: int,
    height: int,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    magnets: np.ndarray,
    k: float,
    c: float,
    h: float,
    dt: float,
    max_steps: int,
    settle_radius: float,
    settle_speed: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate every pixel and return (magnet_idx, steps) arrays."""
    magnet_idx = np.full((height, width), -1, dtype=np.int8)
    steps = np.full((height, width), max_steps, dtype=np.int32)

    for row in prange(height):
        y0 = y_max - row * (y_max - y_min) / (height - 1)
        for col in range(width):
            x0 = x_min + col * (x_max - x_min) / (width - 1)
            m, s = simulate_pixel(
                x0, y0, magnets, k, c, h, dt, max_steps, settle_radius, settle_speed
            )
            magnet_idx[row, col] = m
            steps[row, col] = s

    return magnet_idx, steps
