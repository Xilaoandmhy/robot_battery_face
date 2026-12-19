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
import rclpy
from std_msgs.msg import Int16


def face_for(level):
    """Choose a face for an integer battery percentage."""
    if level < 0 or level > 100:
        return 'なにこれ (?_?)'
    if level >= 80:
        return '元気満々 (^▽^)'
    if level >= 50:
        return '普通 (０▽０)'
    if level >= 20:
        return '疲れた (-_-)'
    if level > 0:
        return 'ご飯ちょうだい (T_T)'
    return '死ぬ (X_X)'


def main(args=None):
    """Listen for battery readings and log each percentage."""
    rclpy.init(args=args)
    node = rclpy.create_node('battery_face')

    def show_battery(msg):
        face = face_for(msg.data)
        node.get_logger().info(f'Battery: {msg.data}%  {face}')

    node.create_subscription(Int16, 'battery_percent', show_battery, 10)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
