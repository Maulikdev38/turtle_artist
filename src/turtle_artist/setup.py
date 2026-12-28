from setuptools import find_packages, setup

package_name = 'turtle_artist'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='maulik',
    maintainer_email='maulikgpt38@gmail.com',
    description='a multi-node system in python where turtlesim draws geometric shapes via an action server, a second turtle tracks  the artist using tf2 and a dedicated node tracks session metrics via a custom service',
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'shape_server = turtle_artist.shape_server:main',
            'stats_node = turtle_artist.stats_node:main',
            'tf2_broadcaster = turtle_artist.tf2_broadcaster:main',
        ],
    },
)
