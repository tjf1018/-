from setuptools import setup  # 导入setuptools的setup函数，用于打包Python包
from glob import glob      # 导入glob函数，用于文件路径匹配
import os

package_name = 'qr_code_detection'  # 定义包名

setup(
    name=package_name,     # 包名
    version='0.0.0',       # 版本号
    packages=[package_name],  # 包含的Python包列表
    data_files=[
        # 数据文件配置，用于安装时拷贝文件到指定位置
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),  # 注册包到ament索引
        ('share/' + package_name, ['package.xml']),  # 安装package.xml文件
        # launch 文件相关配置，安装launch目录下的所有launch.py文件
        ('share/' + package_name, glob("launch/*.launch.py")),
        # 模型文件配置，安装model目录下的所有文件
        ('share/' + package_name+'/model', glob("model/*.*"))
    ],
    install_requires=['setuptools', 
    		      'opencv-contrib-python>=4.5.0',],  # 包含wechat_qrcode模块],  # 安装依赖
    zip_safe=True,         # 是否支持zip格式安装
    maintainer='root',     # 维护者名称
    maintainer_email='root@todo.todo',  # 维护者邮箱
    description='TODO: Package description',  # 包描述
    license='TODO: License declaration',      # 许可证声明
    tests_require=['pytest'],                 # 测试依赖
    entry_points={
        'console_scripts': [
            # 控制台脚本入口点配置，定义可执行命令
            # 格式：'命令名 = 包名.模块名:函数名'
            'qr_detection_node = qr_code_detection.qr_detection_node:main',     # 微信QR码检测器节
            'qr_detecter_node = qr_code_detection.qr_detecter_node:main',     # 微信QR码检测器节
           
        ],
    },
)
