# Copyright 2026 Xilao
# SPDX-License-Identifier: Apache-2.0
from setuptools import find_packages, setup

package_name = 'robot_battery_face'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Xilao',
    maintainer_email='liuiyuchen843@gmail.com',
    description='Displays robot facial expressions based on battery level.',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
