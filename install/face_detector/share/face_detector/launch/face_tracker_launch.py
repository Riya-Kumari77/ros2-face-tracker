from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='face_detector',
            executable='camera_publisher',
            name='camera_publisher',
            output='screen',
            parameters=[
                {'camera_device': 0},
                {'image_topic': '/camera/image_raw'},
                {'frame_rate': 30.0},
            ],
        ),
        Node(
            package='face_detector',
            executable='face_tracker',
            name='face_tracker',
            output='screen',
            parameters=[
                {'image_topic': '/camera/image_raw'},
                {'display_enabled': True},
            ],
        ),
    ])
