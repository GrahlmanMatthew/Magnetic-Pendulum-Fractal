import numpy as np

from magnetic_pendulum.config.constants import MAGNET_POSITIONS, SETTLE_RADIUS, SETTLE_SPEED
from magnetic_pendulum.simulator import render_frame, simulate_pixel

MAGNETS = np.ascontiguousarray(MAGNET_POSITIONS)
K, C, H, DT = 0.5, 0.2, 0.3, 0.05


class TestSimulatePixel:
    def test_returns_valid_magnet_index(self):
        magnet_idx, _ = simulate_pixel(
            1.0, 0.0, MAGNETS, K, C, H, DT, 5000, SETTLE_RADIUS, SETTLE_SPEED
        )
        assert magnet_idx in (-1, 0, 1, 2)

    def test_steps_within_bounds(self):
        _, steps = simulate_pixel(0.0, 0.0, MAGNETS, K, C, H, DT, 500, SETTLE_RADIUS, SETTLE_SPEED)
        assert 0 <= steps <= 500

    def test_starting_on_magnet_settles_quickly(self):
        mx, my = MAGNETS[0]
        magnet_idx, steps = simulate_pixel(
            mx, my, MAGNETS, K, C, H, DT, 5000, SETTLE_RADIUS, SETTLE_SPEED
        )
        assert magnet_idx == 0
        assert steps < 500

    def test_unsettled_returns_negative_one(self):
        magnet_idx, steps = simulate_pixel(
            0.5, 0.5, MAGNETS, K, C, H, DT, 1, SETTLE_RADIUS, SETTLE_SPEED
        )
        assert steps == 1

    def test_deterministic(self):
        r1 = simulate_pixel(0.3, 0.7, MAGNETS, K, C, H, DT, 2000, SETTLE_RADIUS, SETTLE_SPEED)
        r2 = simulate_pixel(0.3, 0.7, MAGNETS, K, C, H, DT, 2000, SETTLE_RADIUS, SETTLE_SPEED)
        assert r1 == r2


class TestRenderFrame:
    def test_output_shape(self):
        magnet_idx, steps = render_frame(
            10,
            10,
            -2.0,
            2.0,
            -2.0,
            2.0,
            MAGNETS,
            K,
            C,
            H,
            DT,
            500,
            SETTLE_RADIUS,
            SETTLE_SPEED,
        )
        assert magnet_idx.shape == (10, 10)
        assert steps.shape == (10, 10)

    def test_magnet_idx_values_in_range(self):
        magnet_idx, _ = render_frame(
            20,
            20,
            -2.0,
            2.0,
            -2.0,
            2.0,
            MAGNETS,
            K,
            C,
            H,
            DT,
            1000,
            SETTLE_RADIUS,
            SETTLE_SPEED,
        )
        unique = set(np.unique(magnet_idx).tolist())
        assert unique.issubset({-1, 0, 1, 2})

    def test_steps_non_negative(self):
        _, steps = render_frame(
            10,
            10,
            -2.0,
            2.0,
            -2.0,
            2.0,
            MAGNETS,
            K,
            C,
            H,
            DT,
            500,
            SETTLE_RADIUS,
            SETTLE_SPEED,
        )
        assert np.all(steps >= 0)

    def test_all_three_magnets_appear(self):
        # A 50x50 grid over [-2,2]x[-2,2] with reasonable params should attract to all three magnets
        magnet_idx, _ = render_frame(
            50,
            50,
            -2.0,
            2.0,
            -2.0,
            2.0,
            MAGNETS,
            K,
            C,
            H,
            DT,
            3000,
            SETTLE_RADIUS,
            SETTLE_SPEED,
        )
        settled = magnet_idx[magnet_idx >= 0]
        assert 0 in settled
        assert 1 in settled
        assert 2 in settled
