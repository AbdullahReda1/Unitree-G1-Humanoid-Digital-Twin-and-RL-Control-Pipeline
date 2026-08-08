# g1_description/launch/display.launch.py
import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('g1_description')
    urdf_path = os.path.join(pkg_share, 'urdf', 'g1_23dof_rev_1_0.urdf')
    rviz_config = os.path.join(pkg_share, 'rviz', 'g1.rviz')
    

    with open(urdf_path, 'r') as f:
        robot_description = f.read()

    return LaunchDescription([
        Node(package='robot_state_publisher', executable='robot_state_publisher', output='screen', parameters=[{'robot_description': robot_description}]),
        Node(package='joint_state_publisher_gui', executable='joint_state_publisher_gui', output='screen'),
        Node(package='rviz2', executable='rviz2', output='screen', arguments=['-d', rviz_config]),
    ])