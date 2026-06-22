#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    # USB 摄像头设备参数
    declare_device_arg = DeclareLaunchArgument(
        'device',
        default_value='/dev/video0',
        description='Path to the USB camera device'
    )

    # 图像宽度参数
    declare_width_arg = DeclareLaunchArgument(
        'image_width',
        default_value='1920',
        description='Image width'
    )

    # 图像高度参数
    declare_height_arg = DeclareLaunchArgument(
        'image_height',
        default_value='1080',
        description='Image height'
    )

    # USB 摄像头节点（发布 CompressedImage，设置日志级别为 warn）
    usb_cam_node = Node(
        package='hobot_usb_cam',
        executable='hobot_usb_cam',
        name='usb_cam',
        output='screen',
        parameters=[{
            'video_device': LaunchConfiguration('device'),
            'image_width': LaunchConfiguration('image_width'),
            'image_height': LaunchConfiguration('image_height'),
            'pixel_format': 'mjpeg',        # 发布压缩图像
            'framerate': 10,
        }],
        arguments=['--ros-args', '--log-level', 'usb_cam:=warn', '--log-level', 'hobot_usb_cam:=warn']
    )

    # 二维码检测节点（订阅 /image 压缩图像）
    qr_detection_node = Node(
        package='qr_code_detection',
        executable='qr_detection_node',
        name='qr_detection_node',
        output='screen',
        remappings=[
            ('image_raw', '/image')          # 订阅摄像头发布的 /image 话题
        ]
    )

    # 动态导航节点（接收目标点并执行导航，发布完成信号）
    waypoint_publisher_node = Node(
        package='my_auto_nav',
        executable='waypoint_publisher',
        name='waypoint_publisher',
        output='screen'
    )

    # 云端图生文节点（ARK）
    ark_image2text_node = Node(
        package='ark_ros2_demo',
        executable='ark_image2text_node',
        name='ark_image2text_node',
        output='screen',
        remappings=[
            ('/image_ai', '/image')          # 订阅摄像头发布的 /image 话题
        ]
    )

    return LaunchDescription([
        # 参数声明
        declare_device_arg,
        declare_width_arg,
        declare_height_arg,
        # 节点启动（确保 waypoint_publisher 先启动，避免消息丢失）
        # waypoint_publisher_node,
        usb_cam_node,
        qr_detection_node,
        #ark_image2text_node,
    ])