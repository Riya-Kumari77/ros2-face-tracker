import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory('face_detector')
    urdf_file = os.path.join(pkg_share, 'urdf', 'face_bot.urdf')

    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('use_sim', default_value='false'),
        Node(
            package='gazebo_ros',
            executable='gazebo',
            name='gazebo',
            output='screen',
            arguments=['--verbose', '-s', 'libgazebo_ros_factory.so'],
            condition=IfCondition(LaunchConfiguration('use_sim')),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': open(urdf_file).read()}],
            condition=IfCondition(LaunchConfiguration('use_sim')),
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=['-topic', 'robot_description', '-entity', 'face_bot'],
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_sim')),
        ),
        Node(
            package='face_detector',
            executable='face_tracker',
            name='face_tracker',
            output='screen',
            parameters=[
                {'image_topic': '/camera/image_raw'},
                {'display_enabled': False},
            ],
        ),
    ])
