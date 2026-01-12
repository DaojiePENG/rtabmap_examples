import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

def generate_launch_description():
    # -------------------------- 1. 声明可配置参数 --------------------------
    # 相机分辨率/帧率参数（与建图时保持一致）
    color_width_arg = DeclareLaunchArgument(
        'color_width',
        default_value='1280',
        description='RGB image width'
    )
    color_height_arg = DeclareLaunchArgument(
        'color_height',
        default_value='800',
        description='RGB image height'
    )
    color_fps_arg = DeclareLaunchArgument(
        'color_fps',
        default_value='30',
        description='RGB image frame rate'
    )
    depth_width_arg = DeclareLaunchArgument(
        'depth_width',
        default_value='1280',
        description='Depth image width'
    )
    depth_height_arg = DeclareLaunchArgument(
        'depth_height',
        default_value='800',
        description='Depth image height'
    )
    depth_fps_arg = DeclareLaunchArgument(
        'depth_fps',
        default_value='30',
        description='Depth image frame rate'
    )
    
    # 地图文件路径参数
    map_database_arg = DeclareLaunchArgument(
        'map_database',
        default_value='/home/daojie/.ros/rtabmap_my_ob.db',
        description='Path to the pre-built RTAB-Map database'
    )

    # -------------------------- 2. 找到奥比中光相机的 launch 文件路径 --------------------------
    orbbec_camera_share_dir = get_package_share_directory('orbbec_camera')
    gemini_launch_file = os.path.join(
        orbbec_camera_share_dir,
        'launch',
        'gemini_330_series.launch.py'
    )

    # -------------------------- 3. 导入相机 launch 文件并传递参数 --------------------------
    orbbec_camera_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gemini_launch_file),
        launch_arguments={
            'color_width': LaunchConfiguration('color_width'),
            'color_height': LaunchConfiguration('color_height'),
            'color_fps': LaunchConfiguration('color_fps'),
            'depth_width': LaunchConfiguration('depth_width'),
            'depth_height': LaunchConfiguration('depth_height'),
            'depth_fps': LaunchConfiguration('depth_fps'),
        }.items()
    )

    # -------------------------- 4. RTAB-Map 定位模式参数 --------------------------
    # 关键修改：启用定位模式，禁用地图更新
    parameters = [{
        'frame_id': 'camera_link',
        'subscribe_depth': True,
        'approx_sync': True,
        'wait_imu_to_init': False,
        
        # -------------------------- 定位模式关键参数 --------------------------
        'Mem/IncrementalMemory': 'false',        # 禁用增量地图构建（核心定位模式开关）
        'Mem/InitWMWithAllNodes': 'true',        # 加载所有节点用于定位
        'Mem/STMSize': '0',                      # 禁用短期内存
        'Database/Path': LaunchConfiguration('map_database'),  # 指定已建地图路径
        'Database/ReadOnly': 'true',             # 只读模式，防止修改地图
        
        # -------------------------- 定位优化参数 --------------------------
        'RGBD/NeighborLinkRefining': 'true',     # 优化相邻帧链接
        'RGBD/ProximityBySpace': 'true',         # 使用空间距离进行邻近检测
        'RGBD/ProximityMaxGraphDepth': '0',      # 不限制图深度
        'RGBD/ProximityPathMaxNeighbors': '10',  # 邻近路径最大邻居数
        
        # -------------------------- 视觉里程计参数（与建图时保持一致） --------------------------
        'Odom/FeatureType': 'SURF',
        'Odom/MaxFeatures': 2000,
        'Odom/MinInliers': 10,
        'Vis/EstimationType': '0',
        
        # -------------------------- QoS 设置 --------------------------
        'qos_image': 2,
        'qos_camera_info': 2,
        'qos_scan': 2,
        'approx_sync_max_interval': 0.0005,
        
        # -------------------------- 定位增强参数 --------------------------
        'Kp/MaxFeatures': '3000',                # 增加特征点数量提高定位鲁棒性
        'Vis/MaxFeatures': '3000',
        'Vis/MinInliers': '15',                  # 提高内点要求确保定位精度
        'Vis/InlierDistance': '0.05',            # 内点距离阈值
    }]

    # -------------------------- 5. 话题重映射（与建图时保持一致） --------------------------
    remappings = [
        ('rgb/image', '/camera/color/image_raw'),
        ('rgb/camera_info', '/camera/color/camera_info'),
        ('depth/image', '/camera/depth/image_raw'),
    ]

    # -------------------------- 6. TF 变换发布节点 --------------------------
    # 发布 camera_link -> base_link 的变换（如果需要）
    static_transform_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_transform_publisher',
        output='screen',
        arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'camera_link']
    )

    # -------------------------- 7. RTAB-Map 节点定义 --------------------------
    # 视觉里程计节点（与建图时相同）
    rgbd_odometry_node = Node(
        package='rtabmap_odom',
        executable='rgbd_odometry',
        output='screen',
        parameters=parameters,
        remappings=remappings,
        arguments=['--ros-args', '--log-level', 'info'],
    )

    # RTAB-Map 定位节点（关键修改：移除 -d 参数，添加定位参数）
    rtabmap_localization_node = Node(
        package='rtabmap_slam',
        executable='rtabmap',
        output='screen',
        parameters=parameters,
        remappings=remappings,
        # 注意：移除了建图时的 -d 参数（不删除数据库）
        arguments=['--ros-args', '--log-level', 'info'],
    )

    # RTAB-Map 可视化节点（保持不变）
    rtabmap_viz_node = Node(
        package='rtabmap_viz',
        executable='rtabmap_viz',
        output='screen',
        parameters=parameters,
        remappings=remappings,
    )

    # -------------------------- 8. 组装所有启动项 --------------------------
    return LaunchDescription([
        # 先声明参数
        color_width_arg,
        color_height_arg,
        color_fps_arg,
        depth_width_arg,
        depth_height_arg,
        depth_fps_arg,
        map_database_arg,
        
        # 启动静态TF变换
        static_transform_node,
        
        # 启动相机
        orbbec_camera_launch,
        
        # 启动RTAB-Map系列节点
        rgbd_odometry_node,
        rtabmap_localization_node,
        rtabmap_viz_node,
    ])
