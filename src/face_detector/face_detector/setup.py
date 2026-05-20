from setuptools import setup

package_name = 'face_detector'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Riya Kuamri',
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