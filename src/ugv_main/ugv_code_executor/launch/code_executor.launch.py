from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='ugv_code_executor',
            executable='executor_node',
            name='code_executor_node',
            output='screen',
            emulate_tty=True  # ensures pretty logs with colors
        )
    ])