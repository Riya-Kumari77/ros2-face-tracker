from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='face_detector',
            executable='face_tracker',
            name='face_tracker',
            output='screen',
            remappings=[
                ('/camera/image_raw', '/camera/image_raw'),
            ],
        ),
    ])
