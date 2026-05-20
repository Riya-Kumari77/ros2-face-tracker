import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge
import cv2
import os


class FaceTracker(Node):
    def __init__(self):
        super().__init__('face_tracker')

        # Camera subscriber
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10
        )

        # Robot velocity publisher
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)

        self.bridge = CvBridge()

        # ✅ SAFE HAAR CASCADE LOADING with fallbacks
        def _find_haarcascade(filename="haarcascade_frontalface_default.xml"):
            candidates = []
            # prefer cv2.data if available
            try:
                data = getattr(cv2, 'data', None)
                if data and getattr(data, 'haarcascades', None):
                    candidates.append(os.path.join(data.haarcascades, filename))
            except Exception:
                pass

            # next, look relative to cv2 package
            try:
                cv2_dir = os.path.dirname(cv2.__file__)
                candidates.append(os.path.join(cv2_dir, 'data', filename))
                candidates.append(os.path.join(cv2_dir, '..', 'data', filename))
            except Exception:
                pass

            # common system locations
            candidates += [
                f"/usr/share/opencv4/haarcascades/{filename}",
                f"/usr/share/opencv/haarcascades/{filename}",
                f"/usr/local/share/opencv4/haarcascades/{filename}",
            ]

            for p in candidates:
                if p and os.path.exists(p):
                    return p
            return None

        cascade_path = _find_haarcascade()
        if cascade_path is None:
            self.get_logger().error("Haar cascade file not found; face detection may fail")
            self.face_cascade = cv2.CascadeClassifier()
        else:
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            if self.face_cascade.empty():
                self.get_logger().error(f"Failed to load Haar cascade from {cascade_path}")
            else:
                self.get_logger().info(f"Face cascade loaded successfully from {cascade_path}")

        self.get_logger().info("Face Tracker Node Started!")

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )

        twist = Twist()

        frame_width = frame.shape[1]
        frame_center = frame_width // 2

        if len(faces) > 0:
            (x, y, w, h) = faces[0]
            face_center_x = x + w // 2

            # Draw box
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            error = face_center_x - frame_center

            # Smooth turning control
            twist.angular.z = float(-error) * 0.002

            self.get_logger().info(f"Face detected | error: {error}")

        else:
            twist.angular.z = 0.0
            self.get_logger().info("No face detected")

        self.publisher.publish(twist)

        cv2.imshow("Face Tracker", frame)
        cv2.waitKey(1)


def main(args=None):
    rclpy.init(args=args)
    node = FaceTracker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
    cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
