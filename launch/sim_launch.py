import os
import xacro
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

def generate_launch_description():
    pkg_my_sim = get_package_share_directory('my_turtle_sim')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # 1. World & Robot Path
    world_path = os.path.join(pkg_my_sim, 'world', 'arena.sdf')
    xacro_file = os.path.join(pkg_my_sim, 'urdf', 'my_robot.urdf.xacro')
    robot_description = xacro.process_file(xacro_file).toxml()

    # 2. Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')),
        launch_arguments={'gz_args': f'-r {world_path}'}.items(),
    )

    # 3. Nodes
    return LaunchDescription([
        gazebo,
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': robot_description, 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-name', 'my_robot', '-topic', 'robot_description', '-z', '0.1']),
        # Bridge untuk Lidar dan Pergerakan
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             arguments=['/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
                        '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
                        '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
                        '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock'],
             output='screen')
    ])