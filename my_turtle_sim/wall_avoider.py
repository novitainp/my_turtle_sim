import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist
from enum import Enum

class State(Enum):
    FORWARD = 0
    TURNING = 1

class WallAvoiderFSM(Node):
    def __init__(self):
        super().__init__('wall_avoider_fsm')
        self.publisher = self.create_publisher(Twist, '/cmd_vel', 10)
        self.subscription = self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)
        
        # Inisialisasi State
        self.current_state = State.FORWARD
        self.cmd = Twist()
        
        # Threshold Jarak (Mengingat arena sekarang kecil)
        self.safe_distance = 0.6  # meter

    def scan_callback(self, msg):
        # Mengambil jarak minimum di area depan (30 derajat)
        scan_range = msg.ranges[300:340]
        min_dist = min(scan_range)

        # Logika Transisi State
        if self.current_state == State.FORWARD:
            if min_dist < self.safe_distance:
                self.current_state = State.TURNING
                self.get_logger().info('STATE: FORWARD -> TURNING')
            else:
                self.drive_forward()

        elif self.current_state == State.TURNING:
            if min_dist > (self.safe_distance + 0.2): # Histeresis agar tidak jitter
                self.current_state = State.FORWARD
                self.get_logger().info('STATE: TURNING -> FORWARD')
            else:
                self.spin_around()

        self.publisher.publish(self.cmd)

    def drive_forward(self):
        self.cmd.linear.x = 0.2
        self.cmd.angular.z = 0.0

    def spin_around(self):
        self.cmd.linear.x = 0.0
        self.cmd.angular.z = 0.7  # Berputar mencari ruang kosong

def main(args=None):
    rclpy.init(args=args)
    node = WallAvoiderFSM()
    rclpy.spin(node)
    rclpy.shutdown()