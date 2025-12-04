# File: dual_gemini_336l.launch.py
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import PathJoinSubstitution, LaunchConfiguration


def generate_launch_description():
    # 声明外部可传入的参数（序列号）
    front_serial = LaunchConfiguration('front_serial')
    back_serial = LaunchConfiguration('back_serial')

    # -------------------------- 找到奥比中光官方 launch 文件 --------------------------
    orbbec_share_dir = get_package_share_directory('orbbec_camera')
    orbbec_launch_file = os.path.join(
        orbbec_share_dir,
        'launch',
        'gemini_330_series.launch.py'
    )

    return LaunchDescription([
        # 可选：允许用户通过命令行指定序列号
        DeclareLaunchArgument('front_serial', default_value='CP8Y54P0001N', description='Serial number of front camera'),
        DeclareLaunchArgument('back_serial', default_value='CP8Y54P0000D', description='Serial number of back camera'),

        # 启动前向相机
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

        # 启动后向相机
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
    ])