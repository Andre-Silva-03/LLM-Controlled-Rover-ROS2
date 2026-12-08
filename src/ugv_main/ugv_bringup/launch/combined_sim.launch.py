from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ugv_gazebo'),
                'launch',
                'display.launch.py'
            )
        )
    )
    spawn_robot = IncludeLaunchDescription(
    PythonLaunchDescriptionSource(
        os.path.join(
            get_package_share_directory('ugv_description'),
            'launch',
            'display.launch.py'
        )
    )
)
    executor_node = Node(
        package='ugv_code_executor',
        executable='executor_node',
        name='code_executor_node',
        output='screen'
    )

    return LaunchDescription([
    gazebo_launch,
    spawn_robot,
    executor_node
    ])