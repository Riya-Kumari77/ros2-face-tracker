import os
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class CameraPublisher(Node):
    def __init__(self):
        super().__init__('camera_publisher')

        self.declare_parameter('camera_device', 0)
        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('frame_rate', 30.0)
        self.declare_parameter('video_file', '')

        self.camera_device = int(self.get_parameter('camera_device').value)
        self.image_topic = self.get_parameter('image_topic').value
        self.frame_rate = float(self.get_parameter('frame_rate').value)
        self.video_file = self.get_parameter('video_file').value

        self.publisher = self.create_publisher(Image, self.image_topic, 10)
        self.bridge = CvBridge()

        self.cap = self._open_camera()
        if not self.cap or not self.cap.isOpened():
            self.get_logger().error(
                f'Unable to open camera device {self.camera_device} ' \
                f'or video file {self.video_file!r}. '
                'Check that a camera is connected, the device ID is correct, '
                'or provide a valid video_file path.'
            )
            return

        self.timer = self.create_timer(1.0 / self.frame_rate, self.publish_frame)
        source = self.video_file if self.video_file else f'device {self.camera_device}'
        self.get_logger().info(
            f'Camera publisher started from {source} -> topic {self.image_topic}'
        )

    def _open_camera(self):
        if self.video_file:
            if not os.path.exists(self.video_file):
                self.get_logger().warn(
                    f'Video file {self.video_file!r} does not exist; '
                    'skipping file fallback.'
                )
            else:
                self.get_logger().info(f'Trying video file fallback: {self.video_file}')
                cap = cv2.VideoCapture(self.video_file)
                if cap.isOpened():
                    return cap
                self.get_logger().warn(
                    f'Video file {self.video_file!r} could not be opened; '
                    'check codec support or file integrity.'
                )

        if self.camera_device is not None and self.camera_device >= 0:
            self.get_logger().info(f'Trying camera device {self.camera_device}')
            cap = cv2.VideoCapture(self.camera_device)
            if cap.isOpened():
                return cap

            self.get_logger().warn('Primary camera device failed; probing indices 0-4')
            for device_id in range(5):
                if device_id == self.camera_device:
                    continue
                self.get_logger().debug(f'Probing /dev/video{device_id}')
                candidate = cv2.VideoCapture(device_id)
                if candidate.isOpened():
                    self.get_logger().info(f'Found camera at device {device_id}')
                    return candidate
                candidate.release()

        return None

    def publish_frame(self):
        if not self.cap or not self.cap.isOpened():
            return

        success, frame = self.cap.read()
        if not success or frame is None:
            if self.video_file:
                self.get_logger().warning('Video file ended; rewinding to start')
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                success, frame = self.cap.read()
            if not success or frame is None:
                self.get_logger().warning('Camera frame not available')
                return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera'
        self.publisher.publish(msg)

        try:
            cv2.imshow('Camera Publisher', frame)
            cv2.waitKey(1)
        except Exception:
            pass

    def destroy_node(self):
        if self.cap and self.cap.isOpened():
            self.cap.release()
        cv2.destroyAllWindows()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = CameraPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
