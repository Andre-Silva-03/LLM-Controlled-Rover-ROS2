import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # Package info
    package_name = 'ugv_gazebo'
    pkg_share = FindPackageShare(package=package_name).find(package_name) 

    # Get UGV model name
    UGV_MODEL = os.environ.get('UGV_MODEL', 'ugv01')  # safer than crashing
    urdf_model_path = os.path.join(pkg_share, 'urdf', f'{UGV_MODEL}.urdf')

    # Maze world path
    maze_world_path = os.path.join(pkg_share, 'worlds', 'ugv_world.world')

    # RViz config
    rviz_config_path = os.path.join(pkg_share, 'rviz/display.rviz')

    # Gazebo launch
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch', 'gazebo.launch.py'
            )
        ]),
        launch_arguments={'world': maze_world_path}.items()
    )

    # Robot state publisher
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        arguments=[urdf_model_path],
        output='screen'
    )

    # Joint state publisher
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        arguments=[urdf_model_path],
        name='joint_state_publisher',
        output='screen'
    )

    # RViz
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_path]
    )

    # Final launch description
    # Spawn robot after Gazebo is ready
    '''
    spawn_robot = Node(
    package='gazebo_ros',
    executable='spawn_entity.py',
    arguments=[
        '-entity', UGV_MODEL,
        '-file', urdf_model_path,
        '-x', '0.0', '-y', '0.0', '-z', '0.1'
    ],
    output='screen'
    )
    '''
# Final launch description
    ld = LaunchDescription()
    ld.add_action(gazebo_launch)
    ld.add_action(robot_state_publisher_node)
    ld.add_action(joint_state_publisher_node)
    ld.add_action(rviz2_node)
    #ld.add_action(TimerAction(period=3.0, actions=[spawn_robot]))

    return ld
