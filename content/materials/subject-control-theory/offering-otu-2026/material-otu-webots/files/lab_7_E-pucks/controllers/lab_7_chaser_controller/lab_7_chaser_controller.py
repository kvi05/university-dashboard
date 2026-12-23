import math
from controller import Robot

TIME_STEP = 32
MAX_SPEED = 6.28
BASE_SPEED = 3.0
K_P_HEADING = 2.5
K_P_DISTANCE = 6
STOP_DISTANCE = 0.1

robot = Robot()

left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")
left_motor.setPosition(float("inf"))
right_motor.setPosition(float("inf"))
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

gps = robot.getDevice("chaser_gps")
gps.enable(TIME_STEP)

compass = robot.getDevice("chaser_compass")
compass.enable(TIME_STEP)

receiver = robot.getDevice("receiver")
receiver.enable(TIME_STEP)

x_target = None
y_target = None


def get_heading(compass_values):
    return math.atan2(compass_values[0], compass_values[1])


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


while robot.step(TIME_STEP) != -1:
    while receiver.getQueueLength() > 0:
        message = receiver.getString()
        x_str, y_str = message.split(",")
        x_target = float(x_str)
        y_target = float(y_str)
        receiver.nextPacket()

    position = gps.getValues()
    compass_values = compass.getValues()

    if (
        x_target is None
        or y_target is None
        or math.isnan(position[0])
        or math.isnan(compass_values[0])
    ):
        left_motor.setVelocity(0.0)
        right_motor.setVelocity(0.0)
        continue

    dx = x_target - position[0]
    dy = y_target - position[1]
    distance = math.hypot(dx, dy)

    if distance < STOP_DISTANCE:
        left_motor.setVelocity(0.0)
        right_motor.setVelocity(0.0)
        continue

    theta_goal = math.atan2(dy, dx)
    theta_current = get_heading(compass_values)
    heading_error = normalize_angle(theta_goal - theta_current)

    forward_speed = min(BASE_SPEED, K_P_DISTANCE * distance)
    turn_speed = K_P_HEADING * heading_error

    left_speed = forward_speed - turn_speed
    right_speed = forward_speed + turn_speed
    left_speed = max(min(left_speed, MAX_SPEED), -MAX_SPEED)
    right_speed = max(min(right_speed, MAX_SPEED), -MAX_SPEED)

    left_motor.setVelocity(left_speed)
    right_motor.setVelocity(right_speed)
