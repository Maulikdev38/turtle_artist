import rclpy
import math
import time
from rcl_interfaces.msg import SetParametersResult
from turtlesim.srv import SetPen
from std_msgs.msg import String
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from geometry_msgs.msg import Twist

from turtle_artist_interfaces.action import DrawShape


class ShapeServer(Node):
    def __init__(self):
        super().__init__('shape_server')

        self.callback_group = ReentrantCallbackGroup()

        self._action_server = ActionServer(
            self,
            DrawShape,
            'draw_shape',
            self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback,
            callback_group=self.callback_group
        )

        self.publisher = self.create_publisher(
            Twist,
            '/turtle1/cmd_vel',
            10
        )

        self.declare_parameter('linear_speed', 1.0)
        self.declare_parameter('angular_speed', 1.0)
        self.declare_parameter('pen_r', 255)
        self.declare_parameter('pen_g', 255)
        self.declare_parameter('pen_b', 255)

        self.pen_client = self.create_client(
         SetPen,
         '/turtle1/set_pen'
         )

        self.previous_colour = None

        self.create_timer(0.1, self.update_pen)

    def update_pen(self):

     r = self.get_parameter('pen_r').value
     g = self.get_parameter('pen_g').value
     b = self.get_parameter('pen_b').value

     colour = (r, g, b)

     if colour == self.previous_colour:
        return

     if not self.pen_client.service_is_ready():
        return

     request = SetPen.Request()
 
     request.r = r
     request.g = g
     request.b = b
     request.width = 3
     request.off = 0

     self.pen_client.call_async(request)

     self.previous_colour = colour

    def goal_callback(self, goal_request):

        if goal_request.shape not in ['square', 'triangle']:
            self.get_logger().error('Invalid shape requested!')
            return GoalResponse.REJECT

        self.get_logger().info('Goal accepted!')
        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):

        self.get_logger().warning('Cancellation requested!')

        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):

        self.get_logger().info('Executing goal...')

        request = goal_handle.request

        shape = request.shape
        size = request.size

        if shape == 'square':
            sides = 4
        elif shape == 'triangle':
            sides = 3

        turn_angle = math.radians(360.0 / sides)

        msg = Twist()
        linear_speed = self.get_parameter('linear_speed').value
        angular_speed = self.get_parameter('angular_speed').value

        feedback_msg = DrawShape.Feedback()

        for side in range(sides):

            distance_moved = 0.0
            previous_time = time.monotonic()

            while distance_moved < size:

                if goal_handle.is_cancel_requested:

                    msg = Twist()
                    self.publisher.publish(msg)

                    goal_handle.canceled()

                    self.get_logger().warning('Goal cancelled!')

                    result = DrawShape.Result()
                    result.success = False
                    result.message = 'Drawing cancelled!'

                    return result

                current_time = time.monotonic()
                dt = current_time - previous_time
                previous_time = current_time

                linear_speed = self.get_parameter('linear_speed').value

                distance_moved += linear_speed * dt

                feedback_msg.side_number = side + 1

                percentage = (distance_moved / size) * 100

                if percentage > 100.0:
                    percentage = 100.0

                feedback_msg.percent_complete = percentage

                goal_handle.publish_feedback(feedback_msg)

                if distance_moved >= size:
                    break

                msg = Twist()
                msg.linear.x = linear_speed
                msg.angular.z = 0.0

                self.publisher.publish(msg)
                time.sleep(0.01)

            msg = Twist()
            self.publisher.publish(msg)

            angle_turned = 0.0
            previous_time = time.monotonic()

            while angle_turned < turn_angle:

                if goal_handle.is_cancel_requested:

                    msg = Twist()
                    self.publisher.publish(msg)

                    goal_handle.canceled()

                    self.get_logger().warning('Goal cancelled!')

                    result = DrawShape.Result()
                    result.success = False
                    result.message = 'Drawing cancelled!'

                    return result

                current_time = time.monotonic()
                dt = current_time - previous_time
                previous_time = current_time

                angular_speed = self.get_parameter('angular_speed').value

                angle_turned += angular_speed * dt

                if angle_turned >= turn_angle:
                    break

                msg = Twist()
                msg.linear.x = 0.0
                msg.angular.z = angular_speed

                self.publisher.publish(msg)
                time.sleep(0.01)

            msg = Twist()
            self.publisher.publish(msg)

        goal_handle.succeed()

        result = DrawShape.Result()
        result.success = True
        result.message = f'{shape} drawn successfully!'

        return result



def main(args=None):

    rclpy.init(args=args)

    node = ShapeServer()

    executor = MultiThreadedExecutor()

    executor.add_node(node)

    executor.spin()

    node.destroy_node()

    rclpy.shutdown()


if __name__ == '__main__':
    main()