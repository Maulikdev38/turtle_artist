import rclpy
import math

from rclpy.node import Node
from turtlesim.msg import Pose
from std_msgs.msg import Float64
from std_msgs.msg import String
from turtle_artist_interfaces.srv import GetStats


class StatsNode(Node):

    def __init__(self):
        super().__init__('stats_node')

        self.total_distance = 0.0
        self.shapes_completed = 0

        self.previous_x = None
        self.previous_y = None

        self.distance_publisher = self.create_publisher(
            Float64,
            'distance_travelled',
            50
        )

        self.pose_subscriber = self.create_subscription(
            Pose,
            '/turtle1/pose',
            self.pose_callback,
            50
        )

        self.shape_subscriber = self.create_subscription(
            String,
            '/shape_completed',
            self.shape_callback,
            50
        )

        self.stats_service = self.create_service(
            GetStats,
            'get_stats',
            self.get_stats_callback
        )

    def pose_callback(self, message):

        current_x = message.x
        current_y = message.y

        if self.previous_x is not None:

            distance = math.sqrt(
                (current_x - self.previous_x)**2 +
                (current_y - self.previous_y)**2 
            )

            self.total_distance += distance

        self.previous_x = current_x
        self.previous_y = current_y

        distance_msg = Float64()
        distance_msg.data = self.total_distance

        self.distance_publisher.publish(distance_msg)

    def shape_callback(self, message):

        self.shapes_completed += 1

    def get_stats_callback(self, request, response):

        response.total_distance = self.total_distance
        response.shapes_completed = self.shapes_completed

        return response

        
def main(args=None):

    rclpy.init(args=args)

    node = StatsNode()

    rclpy.spin(node)

    node.destroy_node()

    rclpy.shutdown()

if __name__ == '__main__':
    main()


