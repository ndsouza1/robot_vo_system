import os
from os import pathsep
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.launch_description_sources import PythonLaunchDescriptionSource
from pathlib import Path
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution, TextSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    os.environ['RCUTILS_LOGGING_SEVERITY_THRESHOLD'] = 'ERROR'

    pkg_share = FindPackageShare('bumperbot_description').find('bumperbot_description')
    default_model_path = os.path.join(pkg_share, 'urdf', 'bumperbot.urdf.xacro')

    # Gazebo resource path
    model_path = str(Path(pkg_share).parent.resolve())
    model_path += pathsep + os.path.join(pkg_share, "models")

    gazebo_resource_path = SetEnvironmentVariable(
        name="GZ_SIM_RESOURCE_PATH",
        value=model_path
    )

    declare_use_sim_time = DeclareLaunchArgument('use_sim_time', default_value='true')
    declare_model = DeclareLaunchArgument('model', default_value=default_model_path)
    declare_world_name = DeclareLaunchArgument('world_name', default_value='empty.world')

    use_sim_time = LaunchConfiguration('use_sim_time')
    model = LaunchConfiguration('model')

    world_path = PathJoinSubstitution([pkg_share, 'worlds', LaunchConfiguration('world_name')])

    # robot_state_publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'use_sim_time': use_sim_time,
            'robot_description': Command([
                'xacro ', model,
                ' is_sim:=true',
                ' is_ignition:=false'
            ])
        }]
    )

    # Launch Gazebo Sim
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            FindPackageShare('ros_gz_sim').find('ros_gz_sim'),
            '/launch/gz_sim.launch.py'
        ]),
        launch_arguments={
            'gz_args': ['-r -v 4 ', world_path]
        }.items()
    )

    # =============================
    # BRIDGES (FIXED)
    # =============================

    # CLOCK
    clock_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock]'],
        output='screen'
    )

    # IMU
    imu_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/imu@sensor_msgs/msg/Imu[gz.msgs.IMU]'],
        output='screen'
    )

    # LIDAR
    laser_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScanStamped]'],
        output='screen'
    )

    camera_bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '/camera@sensor_msgs/msg/Image@gz.msgs.Image',
            '/camera_info@sensor_msgs/msg/CameraInfo@gz.msgs.CameraInfo'
        ],
        output='screen'
    )


    # Spawn robot into Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-name', 'bumperbot', '-topic', 'robot_description'],
        output='screen'
    )

    return LaunchDescription([
        declare_use_sim_time,
        declare_model,
        declare_world_name,
        gazebo_resource_path,
        robot_state_publisher,
        gazebo_launch,
        clock_bridge,
        imu_bridge,
        laser_bridge,
        camera_bridge,
        spawn_robot
    ])
