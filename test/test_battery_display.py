# Copyright 2026 Xilao
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import pytest

from robot_battery_face.battery_face import battery_color, draw_robot, face_for


@pytest.mark.parametrize('level, expected_face, color', [
    (-1, 'なにこれ (?_?)', 95),
    (0, '死ぬ (X_X)', 91),
    (1, 'ご飯ちょうだい (T_T)', 91),
    (19, 'ご飯ちょうだい (T_T)', 91),
    (20, '疲れた (-_-)', 93),
    (49, '疲れた (-_-)', 93),
    (50, '普通 (０▽０)', 96),
    (79, '普通 (０▽０)', 96),
    (80, '元気満々 (^▽^)', 92),
    (100, '元気満々 (^▽^)', 92),
    (101, 'なにこれ (?_?)', 95),
])
def test_face_and_color(level, expected_face, color):
    """Check the readings immediately before and after each change."""
    assert face_for(level) == expected_face
    assert battery_color(level) == f'\033[{color}m'


@pytest.mark.parametrize('level, filled', [
    (0, 0), (4, 0), (5, 1), (50, 10), (99, 19), (100, 20),
])
def test_battery_gauge(level, filled):
    """Each full five percent lights one of the twenty cells."""
    robot = draw_robot(level)
    assert f'{level}%' in robot
    assert robot.count('█') == filled
    assert robot.count('░') == 20 - filled


@pytest.mark.parametrize('level', [-32768, 999, 32767])
def test_invalid_reading(level):
    """Show the invalid Int16 value without displaying a charge level."""
    robot = draw_robot(level)
    assert f'ERR {level}' in robot
    assert '?????????? ??????????' in robot
    assert 'なにこれ' in robot
    assert '%' not in robot
