# File: dual_gemini_336l_withtf.launch.py
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch_ros.actions import Node
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    # 相机序列号参数
    front_serial = LaunchConfiguration('front_serial')
    back_serial = LaunchConfiguration('back_serial')

    # 前相机 TF 参数
    front_x = LaunchConfiguration('front_x')
    front_y = LaunchConfiguration('front_y')
    front_z = LaunchConfiguration('front_z')
    front_roll = LaunchConfiguration('front_roll')
    front_pitch = LaunchConfiguration('front_pitch')
    front_yaw = LaunchConfiguration('front_yaw')

    # 后相机 TF 参数
    back_x = LaunchConfiguration('back_x')
    back_y = LaunchConfiguration('back_y')
    back_z = LaunchConfiguration('back_z')
    back_roll = LaunchConfiguration('back_roll')
    back_pitch = LaunchConfiguration('back_pitch')
    back_yaw = LaunchConfiguration('back_yaw')

    # 基准坐标系（通常为 base_link）
    base_frame = LaunchConfiguration('base_frame')

    # 相机子坐标系名称（需与驱动发布的 frame 一致）
    front_camera_frame = LaunchConfiguration('front_camera_frame')
    back_camera_frame = LaunchConfiguration('back_camera_frame')

    # -------------------------- 找到奥比中光官方 launch 文件 --------------------------
    orbbec_share_dir = get_package_share_directory('orbbec_camera')
    orbbec_launch_file = os.path.join(
        orbbec_share_dir,
        'launch',
        'gemini_330_series.launch.py'
    )

    return LaunchDescription([
        # === 序列号参数 ===
        DeclareLaunchArgument('front_serial', default_value='CP8Y54P0001N', description='Serial number of front camera'),
        DeclareLaunchArgument('back_serial', default_value='CP8Y54P0000D', description='Serial number of back camera'),

        # === 基准坐标系 ===
        DeclareLaunchArgument('base_frame', default_value='base_link', description='Robot base frame'),

        # === 前相机 TF 参数 ===
        DeclareLaunchArgument('front_x', default_value='0.3', description='X offset of front camera from base'),
        DeclareLaunchArgument('front_y', default_value='0.0', description='Y offset of front camera from base'),
        DeclareLaunchArgument('front_z', default_value='0.5', description='Z offset of front camera from base'),
        DeclareLaunchArgument('front_roll', default_value='0.0', description='Roll of front camera (rad)'),
        DeclareLaunchArgument('front_pitch', default_value='0.0', description='Pitch of front camera (rad)'),
        DeclareLaunchArgument('front_yaw', default_value='0.0', description='Yaw of front camera (rad)'),
        DeclareLaunchArgument('front_camera_frame', default_value='camera_front_link', description='TF frame name of front camera'),

        # === 后相机 TF 参数 ===
        DeclareLaunchArgument('back_x', default_value='-0.3', description='X offset of back camera from base'),
        DeclareLaunchArgument('back_y', default_value='0.0', description='Y offset of back camera from base'),
        DeclareLaunchArgument('back_z', default_value='0.5', description='Z offset of back camera from base'),
        DeclareLaunchArgument('back_roll', default_value='0.0', description='Roll of back camera (rad)'),
        DeclareLaunchArgument('back_pitch', default_value='0.0', description='Pitch of back camera (rad)'),
        DeclareLaunchArgument('back_yaw', default_value='3.14159265', description='Yaw of back camera (rad, ~180 deg)'),
        DeclareLaunchArgument('back_camera_frame', default_value='camera_back_link', description='TF frame name of back camera'),

        # === 启动前向相机 ===
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(orbbec_launch_file),
            launch_arguments={
                'camera_name': 'camera_front',
                'serial_number': front_serial,
                'color_width': '1280',
                'color_height': '800',
                'color_fps': '30',
                'depth_width': '1280',
                'depth_height': '800',
                'depth_fps': '30',
                'uvc_backend': 'libuvc',
                'enable_color': 'true',
                'enable_depth': 'true',
                'depth_registration': 'true',
            }.items()
        ),

        # === 启动后向相机 ===
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(orbbec_launch_file),
            launch_arguments={
                'camera_name': 'camera_back',
                'serial_number': back_serial,
                'color_width': '1280',
                'color_height': '800',
                'color_fps': '30',
                'depth_width': '1280',
                'depth_height': '800',
                'depth_fps': '30',
                'uvc_backend': 'libuvc',
                'enable_color': 'true',
                'enable_depth': 'true',
                'depth_registration': 'true',
            }.items()
        ),

        # === 发布前相机 TF ===
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_front',
            arguments=[
                front_x, front_y, front_z,
                front_roll, front_pitch, front_yaw,
                base_frame, front_camera_frame
            ]
        ),

        # === 发布后相机 TF ===
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_tf_pub_back',
            arguments=[
                back_x, back_y, back_z,
                back_roll, back_pitch, back_yaw,
                base_frame, back_camera_frame
            ]
        ),
    ])