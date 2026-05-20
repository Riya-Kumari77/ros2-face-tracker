import os
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2


class FaceTracker(Node):
    def __init__(self):
        super().__init__('face_tracker')

        self.declare_parameter('image_topic', '/camera/image_raw')
        self.declare_parameter('cmd_vel_topic', '/cmd_vel')
        self.declare_parameter('display_enabled', True)
        self.declare_parameter('scale_factor', 1.05)
        self.declare_parameter('min_neighbors', 4)
        self.declare_parameter('min_size', [20, 20])
        self.declare_parameter('angular_gain', 0.002)

        self.image_topic = self.get_parameter('image_topic').value
        self.cmd_vel_topic = self.get_parameter('cmd_vel_topic').value
        self.display_enabled = bool(self.get_parameter('display_enabled').value)
        self.scale_factor = float(self.get_parameter('scale_factor').value)
        self.min_neighbors = int(self.get_parameter('min_neighbors').value)
        self.angular_gain = float(self.get_parameter('angular_gain').value)
        min_size = self.get_parameter('min_size').value
        self.min_size = tuple(min_size) if isinstance(min_size, (list, tuple)) else (20, 20)

        self.subscription = self.create_subscription(
            Image,
            self.image_topic,
            self.image_callback,
            10
        )

        self.publisher = self.create_publisher(Twist, self.cmd_vel_topic, 10)
        self.bridge = CvBridge()

        def _find_haarcascade(filename='haarcascade_frontalface_default.xml'):
            candidates = []
            try:
                data = getattr(cv2, 'data', None)
                if data and getattr(data, 'haarcascades', None):
                    candidates.append(os.path.join(data.haarcascades, filename))
            except Exception:
                pass

            try:
                cv2_dir = os.path.dirname(cv2.__file__)
                candidates.append(os.path.join(cv2_dir, 'data', filename))
                candidates.append(os.path.join(cv2_dir, '..', 'data', filename))
            except Exception:
                pass

            candidates += [
                f'/usr/share/opencv4/haarcascades/{filename}',
                f'/usr/share/opencv/haarcascades/{filename}',
                f'/usr/local/share/opencv4/haarcascades/{filename}',
            ]

            for path in candidates:
                if path and os.path.exists(path):
                    return path
            return None

        cascade_path = _find_haarcascade()
        self.face_cascade = cv2.CascadeClassifier()
        if cascade_path is None:
            self.get_logger().error('Haar cascade file not found; face detection may fail')
        else:
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                self.get_logger().error(f'Failed to load Haar cascade from {cascade_path}')
            else:
                self.get_logger().info(f'Face cascade loaded successfully from {cascade_path}')

        self.get_logger().info(
            f'Face Tracker started. Subscribing to {self.image_topic}, publishing {self.cmd_vel_topic}'
        )

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as exc:
            self.get_logger().error(f'Failed to convert image: {exc}')
            return

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=self.scale_factor,
            minNeighbors=self.min_neighbors,
            minSize=self.min_size,
        )

        twist = Twist()
        frame_width = frame.shape[1]
        frame_center = frame_width // 2

        if len(faces) > 0:
            x, y, w, h = faces[0]
            face_center_x = x + w // 2
            error = face_center_x - frame_center
            twist.angular.z = float(-error) * self.angular_gain
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            self.get_logger().info(f'Face detected, steering error={error}')
        else:
            twist.angular.z = 0.0
            self.get_logger().info('No face detected')

        self.publisher.publish(twist)

        if self.display_enabled:
            try:
                cv2.imshow('Face Tracker', frame)
                cv2.waitKey(1)
            except Exception:
                pass


def main(args=None):
    rclpy.init(args=args)
    node = FaceTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
