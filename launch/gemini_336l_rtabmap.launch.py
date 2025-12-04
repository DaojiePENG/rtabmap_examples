# gemini_336l_rtabmap.launch.py
# Compatible with ROS 2 Foxy + Orbbec Gemini 336L + RTAB-Map from source

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():

    # Common parameters for rtabmap_odom, rtabmap, and rtabmap_viz
    parameters = [{
        'frame_id': 'camera_link',
        'subscribe_depth': True,
        'approx_sync': True,           # Gemini 336L supports hardware sync
        'wait_imu_to_init': False,      # No IMU used
        'Odom/FeatureType': 'SURF', # 可尝试 ORB, SIFT, SURF 等
        'Odom/MaxFeatures': 1000,    # 增加特征点数量
        'Odom/MinInliers': 10,       # 减少最小内点要求
        'Vis/EstimationType': '0',   # 使用视觉里程计（默认）
        'qos_image': 2,                 # Best effort (match Orbbec driver default)
        'qos_camera_info': 2,
        'qos_scan': 2,
        'approx_sync_max_interval': 0.01,  # 可选：最大允许时间差（秒），默认 0.01s=10ms
    }]

    # Remap topics to match Orbbec Gemini 336L output
    remappings = [
        ('rgb/image', '/camera/color/image_raw'),
        ('rgb/camera_info', '/camera/color/camera_info'),
        ('depth/image', '/camera/depth/image_raw'),
    ]

    return LaunchDescription([

        # RGB-D Visual Odometry (optional but recommended for better tracking)
        Node(
            package='rtabmap_odom',
            executable='rgbd_odometry',
            output='screen',
            parameters=parameters,
            remappings=remappings,
            arguments=['--ros-args', '--log-level', 'info'],
        ),

        # RTAB-Map SLAM node
        Node(
            package='rtabmap_slam',
            executable='rtabmap',
            output='screen',
            parameters=parameters,
            remappings=remappings,
            arguments=['-d'],  # Delete previous database on startup
        ),

        # RTAB-Map Visualization tool (like RVIZ but built-in)
        Node(
            package='rtabmap_viz',
            executable='rtabmap_viz',
            output='screen',
            parameters=parameters,
            remappings=remappings,
        ),
    ])