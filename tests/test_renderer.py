import numpy as np

from magnetic_pendulum.renderer import colorize
from magnetic_pendulum.config.constants import MAGNET_COLORS, UNSETTLED_COLOR


class TestColorize:
    def _make_arrays(self, h=4, w=4):
        magnet_idx = np.array(
            [[0, 1, 2, -1],
             [0, 0, 1,  2],
             [2, 1, 0, -1],
             [-1, 2, 1, 0]],
            dtype=np.int8,
        )
        steps = np.full((h, w), 100, dtype=np.int32)
        return magnet_idx, steps

    def test_output_shape(self):
        magnet_idx, steps = self._make_arrays()
        rgb = colorize(magnet_idx, steps, max_steps=1000)
        assert rgb.shape == (4, 4, 3)
        assert rgb.dtype == np.uint8

    def test_unsettled_pixels_get_unsettled_color(self):
        magnet_idx = np.array([[-1]], dtype=np.int8)
        steps = np.array([[500]], dtype=np.int32)
        rgb = colorize(magnet_idx, steps, max_steps=1000)
        np.testing.assert_array_equal(rgb[0, 0], UNSETTLED_COLOR)

    def test_fast_settler_brighter_than_slow(self):
        # Two pixels: same magnet, different step counts — fast should be brighter
        magnet_idx = np.array([[0, 0]], dtype=np.int8)
        steps = np.array([[10, 900]], dtype=np.int32)
        rgb = colorize(magnet_idx, steps, max_steps=1000)
        brightness_fast = rgb[0, 0].astype(float).mean()
        brightness_slow = rgb[0, 1].astype(float).mean()
        assert brightness_fast > brightness_slow

    def test_magnet_hue_identity(self):
        # A pixel that settled at magnet 0 should have more red than blue
        magnet_idx = np.array([[0]], dtype=np.int8)
        steps = np.array([[1]], dtype=np.int32)
        rgb = colorize(magnet_idx, steps, max_steps=2000)
        assert rgb[0, 0, 0] > rgb[0, 0, 2], "Magnet 0 (crimson) should be more red than blue"

    def test_magnet_1_hue_identity(self):
        # Magnet 1 is royal blue — more blue than red
        magnet_idx = np.array([[1]], dtype=np.int8)
        steps = np.array([[1]], dtype=np.int32)
        rgb = colorize(magnet_idx, steps, max_steps=2000)
        assert rgb[0, 0, 2] > rgb[0, 0, 0], "Magnet 1 (blue) should be more blue than red"

    def test_all_values_valid_uint8(self):
        magnet_idx, steps = self._make_arrays()
        rgb = colorize(magnet_idx, steps, max_steps=1000)
        assert rgb.min() >= 0
        assert rgb.max() <= 255

    def test_all_unsettled_returns_unsettled_color(self):
        # All-unsettled image: every pixel gets the unsettled color
        magnet_idx = np.full((3, 3), -1, dtype=np.int8)
        steps = np.full((3, 3), 1000, dtype=np.int32)
        rgb = colorize(magnet_idx, steps, max_steps=1000)
        for row in range(3):
            for col in range(3):
                np.testing.assert_array_equal(rgb[row, col], UNSETTLED_COLOR)
