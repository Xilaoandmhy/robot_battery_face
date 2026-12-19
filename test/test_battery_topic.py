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

from contextlib import ExitStack
import os
import pty
import select
import signal
import subprocess
import termios
import time

import rclpy
from std_msgs.msg import Int16


def read_frame(terminal):
    """Read one complete terminal update, including the color reset."""
    data = bytearray()
    deadline = time.monotonic() + 5
    while b'\033[0m' not in data:
        remaining = max(0, deadline - time.monotonic())
        if not select.select([terminal], [], [], remaining)[0]:
            raise AssertionError(f'No complete robot display received: {data!r}')
        data.extend(os.read(terminal, 4096))
    return data.decode('utf-8')


def stop_node(process):
    """Stop the ros2 launcher and its node, including after a failed check."""
    if process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGINT)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait()


def test_battery_topic(monkeypatch):
    """Start the installed node and update the same robot over ROS 2."""
    # A private topic keeps manual battery publishers out of this test.
    topic = f'/test_{os.getpid()}/battery_percent'
    monkeypatch.setenv('ROS_AUTOMATIC_DISCOVERY_RANGE', 'LOCALHOST')
    monkeypatch.setenv('TERM', 'xterm-256color')
    for name in ('NO_COLOR', 'COLUMNS', 'LINES'):
        monkeypatch.delenv(name, raising=False)

    command = [
        'ros2', 'run', 'robot_battery_face', 'battery_face',
        '--ros-args', '-r', f'battery_percent:={topic}',
    ]
    with ExitStack() as cleanup:
        rclpy.init(args=[])
        cleanup.callback(rclpy.try_shutdown)
        sender = rclpy.create_node('test_battery_sender')
        cleanup.callback(sender.destroy_node)
        publisher = sender.create_publisher(Int16, topic, 10)
        terminal, screen = pty.openpty()
        cleanup.callback(os.close, terminal)
        cleanup.callback(os.close, screen)
        termios.tcsetwinsize(screen, (24, 80))
        process = subprocess.Popen(command, stdout=screen, start_new_session=True)
        cleanup.callback(stop_node, process)

        deadline = time.monotonic() + 15
        while publisher.get_subscription_count() == 0:
            assert process.poll() is None, 'battery_face exited during startup'
            assert time.monotonic() < deadline, 'No battery_percent subscriber found'
            time.sleep(0.05)

        publisher.publish(Int16(data=10))
        hungry = read_frame(terminal)
        assert '10%' in hungry and 'ご飯ちょうだい' in hungry
        assert '\033[91m' in hungry

        publisher.publish(Int16(data=999))
        error = read_frame(terminal)
        assert 'ERR 999' in error and 'なにこれ' in error
        assert '\033[95m' in error
        assert '\033[12F' in error

        publisher.publish(Int16(data=80))
        happy = read_frame(terminal)
        assert '80%' in happy and '元気満々' in happy
        assert '\033[92m' in happy
        assert happy.count('\033[2K') == 12
