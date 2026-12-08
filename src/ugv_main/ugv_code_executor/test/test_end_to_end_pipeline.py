import os
import time
import pytest
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist

EXECUTION_TIMEOUT = 3.0  # seconds

@pytest.fixture(scope='module')
def ros_node():
    rclpy.init()
    node = rclpy.create_node('test_node')
    yield node
    node.destroy_node()
    rclpy.shutdown()

def test_send_velocity_executes_and_publishes(ros_node):
    received_twist = []

    # Step 1: Subscribe to /cmd_vel to catch velocity commands
    def cmd_vel_callback(msg):
        received_twist.append(msg)

    sub = ros_node.create_subscription(
        Twist,
        '/cmd_vel',
        cmd_vel_callback,
        10
    )

    # Step 2: Publish test code to /llm_code_input
    pub = ros_node.create_publisher(String, '/llm_code_input', 10)
    time.sleep(0.5)  # Give the system a moment

    test_code = String()
    test_code.data = 'print("Testing move")\nsend_velocity()'

    pub.publish(test_code)
    start_time = time.time()

    # Step 3: Spin and wait for cmd_vel to be received
    while time.time() - start_time < EXECUTION_TIMEOUT:
        rclpy.spin_once(ros_node, timeout_sec=0.1)
        if received_twist:
            break

    assert len(received_twist) > 0, "No velocity command was published!"
    twist = received_twist[0]
    assert twist.linear.x > 0.0, "Velocity command did not move forward"