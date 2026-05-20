from setuptools import find_packages, setup

package_name = 'face_detector'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='riya',
    maintainer_email='riya@example.com',
    description='Face tracking robot',
    license='Apache License 2.0',
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'face_tracker = face_detector.face_tracker:main',
        ],
    },
)
