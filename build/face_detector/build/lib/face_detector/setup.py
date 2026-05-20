from setuptools import setup, find_packages

package_name = 'face_detector'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=[
        'setuptools',
        'rclpy',
        'sensor_msgs',
        'geometry_msgs',
        'opencv-python',
    ],
    zip_safe=True,
    maintainer='Riya Kumari',
    maintainer_email='rnrmp754@gmail.com',
    description='Face Detection Robot using OpenCV and ROS 2',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'face_tracker = face_detector.face_tracker:main',
        ],
    },
)