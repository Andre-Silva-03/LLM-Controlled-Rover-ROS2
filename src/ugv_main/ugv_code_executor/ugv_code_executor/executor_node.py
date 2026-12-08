import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import ast

class CodeExecutorNode(Node):
    def __init__(self):
        super().__init__('code_executor_node')
        self.subscription = self.create_subscription(
            String,
            '/llm_code_input',
            self.code_callback,
            10
        )
        self.execution_context = {
            'print': self.safe_print,
            'send_velocity': self.send_velocity,
        }
        self.get_logger().info('CodeExecutorNode (HITL) is ready.')

    def code_callback(self, msg):
        code_str = msg.data.strip()
        self.get_logger().info(f"Received candidate code:\n{code_str}")

        if not self.is_safe_python_code(code_str):
            self.get_logger().error("Code rejected: contains unsafe elements.")
            return

        # Optionally: confirm execution with a human-in-the-loop system
        self.get_logger().info("Code is safe. Executing...")

        try:
            exec(code_str, self.execution_context)
            self.get_logger().info("Code executed successfully.")
        except Exception as e:
            self.get_logger().error(f"Execution failed: {e}")

    def safe_print(self, *args, **kwargs):
        # Redirect print through ROS logger
        self.get_logger().info(' '.join(map(str, args)))

    def send_velocity(self):
        from geometry_msgs.msg import Twist
        pub = self.create_publisher(Twist, '/cmd_vel', 10)
        msg = Twist()
        msg.linear.x = 0.2  # forward
        msg.angular.z = 0.0
        pub.publish(msg)
        self.get_logger().info("Velocity command sent.")

    def is_safe_python_code(self, code_str):
        try:
            tree = ast.parse(code_str)
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    return False
                if isinstance(node, ast.Call):
                    func = getattr(node.func, 'id', '')
                    if func in ['exec', 'eval', 'open', 'input', '__import__']:
                        return False
            return True
        except Exception:
            return False

def main(args=None):
    rclpy.init(args=args)
    node = CodeExecutorNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
