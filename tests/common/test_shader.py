# SPDX-License-Identifier: MIT OR GPL-3.0-or-later
import math
from unittest import TestCase

from io_scene_vrm.common import shader


class TestShader(TestCase):
    def test_float_to_int_socket_value(self) -> None:
        self.assertEqual(shader._float_to_int_socket_value(math.nan), 0)
        self.assertEqual(shader._float_to_int_socket_value(math.inf), 1_000_000_000)
        self.assertEqual(shader._float_to_int_socket_value(-math.inf), -1_000_000_000)
        self.assertEqual(shader._float_to_int_socket_value(-1.5), -2)
