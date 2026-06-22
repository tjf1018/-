#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
import cv2
from cv_bridge import CvBridge, CvBridgeError
import os
import time
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy
from sensor_msgs.msg import CompressedImage
from std_srvs.srv import Trigger
from ament_index_python.packages import get_package_share_directory

class QrCodeDetection(Node):
    def __init__(self):
        super().__init__('qr_detection_node')
        self.get_logger().info("✅ QR检测节点启动 (永久订阅 /image 压缩图像)")

        # 加载微信二维码模型
        try:
            modelPath = os.path.join(get_package_share_directory('qr_code_detection'), 'model/')
            self.detect_obj = cv2.wechat_qrcode_WeChatQRCode(
                modelPath + 'detect.prototxt',
                modelPath + 'detect.caffemodel',
                modelPath + 'sr.prototxt',
                modelPath + 'sr.caffemodel'
            )
            self.get_logger().info('✅ 二维码模型初始化成功')
        except Exception as e:
            self.get_logger().error(f'❌ 模型加载失败: {str(e)}')
            self.detect_obj = None

        # 核心：固定QoS + 永久订阅 /image (压缩图)
        self.bridge = CvBridge()
        self.qos_profile = QoSProfile(
            depth=10,
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE
        )
        self.latest_image = None  # 缓存最新图像
        # 直接订阅你的相机话题：/image
        self.image_sub = self.create_subscription(
            CompressedImage,
            "/image",
            self.image_callback,
            self.qos_profile
        )

        # 创建触发服务
        self.srv = self.create_service(Trigger, '/qr_detect_trigger', self.detect_callback)

    def image_callback(self, msg):
        """永久接收图像，缓存最新帧"""
        try:
            # 转换压缩图像为OpenCV格式
            self.latest_image = self.bridge.compressed_imgmsg_to_cv2(msg, "bgr8")
        except CvBridgeError as e:
            self.get_logger().error(f'图像转换失败: {e}')

    def shutdown_node(self):
        """节点关闭函数"""
        self.get_logger().info("🔚 二维码检测成功，节点自动退出")
        self.destroy_node()
        rclpy.shutdown()

    def detect_callback(self, request, response):
        """服务触发检测"""
        # 1. 模型未初始化
        if self.detect_obj is None:
            response.success = False
            response.message = "ERROR: 模型未加载"
            self.get_logger().error('❌ 检测失败：二维码模型未加载')
            return response
        
        # 2. 未收到任何相机图像
        if self.latest_image is None:
            response.success = False
            response.message = "NO_IMAGE: 未收到相机图像"
            self.get_logger().warn('⚠️ 检测失败：未接收到相机的图像数据')
            return response
        
        # 3. 收到图像，但图像为空/无效
        if self.latest_image.size == 0:
            response.success = False
            response.message = "INVALID_IMAGE: 图像数据无效"
            self.get_logger().error('❌ 检测失败：接收到的图像为空')
            return response

        # 4. 执行二维码检测
        qr_content_list, _ = self.detect_obj.detectAndDecode(self.latest_image)
        if qr_content_list and len(qr_content_list) > 0:
            qr_content = qr_content_list[0].strip()
            # 方向判断：奇数=1(顺时针)，偶数=2(逆时针)
            direction = 0
            try:
                num = int(qr_content)
                direction = 1 if num % 2 == 1 else 2
            except ValueError:
                direction = 0

            response.success = True
            response.message = f"{qr_content},{direction}"
            self.get_logger().info(f'✅ 检测成功：内容={qr_content}, 方向={direction}')
            
            # ==============================================
            # 🔥 核心修改：检测成功后，延迟0.1秒退出节点
            # ==============================================
            #time.sleep(1.0)
            #self.shutdown_node()
            
        else:
            # 5. 收到图像，但无二维码
            response.success = False
            response.message = "NO_QR_CODE: 图像中未检测到二维码"
            self.get_logger().info('❌ 检测完成：已收到图像，但未找到二维码')

        return response

def main(args=None):
    rclpy.init(args=args)
    node = QrCodeDetection()
    try:
        rclpy.spin(node)
    except:
        pass
    finally:
        if rclpy.ok():
            node.destroy_node()
            rclpy.shutdown()

if __name__ == '__main__':
    main()