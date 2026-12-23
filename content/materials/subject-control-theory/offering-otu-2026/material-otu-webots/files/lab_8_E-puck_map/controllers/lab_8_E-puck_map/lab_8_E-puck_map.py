import math
import os
import random

import matplotlib.pyplot as plt
from controller import Robot


TIME_STEP = 64
MAX_SPEED = 6.28
SENSOR_THRESHOLD = 90.0
MAP_THRESHOLD = 100.0
SENSOR_OFFSET = 0.005
TURN_MIN_ANGLE = math.radians(55)
TURN_MAX_ANGLE = math.radians(140)
TURN_TOLERANCE = math.radians(4)
TURN_SPEED = 0.35 * MAX_SPEED
OBSTACLE_SENSOR_INDICES = (0, 1, 2, 5, 6, 7)

# Sensor directions relative to the robot's forward direction, in ps0..ps7 order.
SENSOR_ANGLES = [-17, -50, -90, -150, 150, 90, 50, 17]
MAX_SENSOR_DISTANCE = 0.070
DISTANCE_TABLE = [
    (0.002, 4095.0),
    (0.005, 2133.33),
    (0.010, 1465.73),
    (0.015, 601.46),
    (0.020, 383.84),
    (0.030, 234.93),
    (0.040, 158.03),
    (0.050, 120.0),
    (0.060, 104.09),
    (0.070, 67.19),
]

robot = Robot()
left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")
left_motor.setPosition(float("inf"))
right_motor.setPosition(float("inf"))
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

proximity_sensors = []
for index in range(8):
    sensor = robot.getDevice("ps{}".format(index))
    sensor.enable(TIME_STEP)
    proximity_sensors.append(sensor)

gps = robot.getDevice("gps")
gps.enable(TIME_STEP)
compass = robot.getDevice("compass")
compass.enable(TIME_STEP)

obstacle_x = []
obstacle_y = []
path_x = []
path_y = []
step_count = 0
turn_target = None


def estimate_distance(value):
    """Interpolate the e-puck distance sensor lookup table."""
    for (near_distance, near_value), (far_distance, far_value) in zip(
        DISTANCE_TABLE, DISTANCE_TABLE[1:]
    ):
        if far_value <= value <= near_value:
            fraction = (near_value - value) / (near_value - far_value)
            return near_distance + fraction * (far_distance - near_distance)
    if value > DISTANCE_TABLE[0][1]:
        return DISTANCE_TABLE[0][0]
    return MAX_SENSOR_DISTANCE


def angle_difference(target, current):
    return math.atan2(math.sin(target - current), math.cos(target - current))


try:
    while robot.step(TIME_STEP) != -1:
        position = gps.getValues()
        robot_x, robot_y = position[0], position[1]
        north = compass.getValues()
        heading = math.atan2(north[0], north[1])
        sensor_values = [sensor.getValue() for sensor in proximity_sensors]

        step_count += 1
        if step_count % 5 == 0:
            path_x.append(robot_x)
            path_y.append(robot_y)

        # Convert detected ranges into points in the arena's world coordinates.
        if step_count % 3 == 0:
            for index, value in enumerate(sensor_values):
                if value >= MAP_THRESHOLD:
                    distance = SENSOR_OFFSET + estimate_distance(value)
                    angle = heading + math.radians(SENSOR_ANGLES[index])
                    obstacle_x.append(robot_x + distance * math.cos(angle))
                    obstacle_y.append(robot_y + distance * math.sin(angle))

        if turn_target is not None:
            turn_error = angle_difference(turn_target, heading)
            if abs(turn_error) <= TURN_TOLERANCE:
                turn_target = None
                left_speed = right_speed = 0.0
            else:
                turn_direction = 1 if turn_error > 0 else -1
                left_speed = -turn_direction * TURN_SPEED
                right_speed = turn_direction * TURN_SPEED
        elif max(sensor_values[index] for index in OBSTACLE_SENSOR_INDICES) >= SENSOR_THRESHOLD:
            left_speed = right_speed = 0.0

            # ps1/ps2 face right; ps5/ps6 face left. Turn away from the stronger side.
            left_hazard = max(sensor_values[5], sensor_values[6], sensor_values[7])
            right_hazard = max(sensor_values[0], sensor_values[1], sensor_values[2])
            if left_hazard > right_hazard + 15.0:
                turn_direction = -1
            elif right_hazard > left_hazard + 15.0:
                turn_direction = 1
            else:
                turn_direction = random.choice((-1, 1))

            turn_angle = random.uniform(TURN_MIN_ANGLE, TURN_MAX_ANGLE)
            turn_target = heading + turn_direction * turn_angle
        else:
            base_speed = 0.48 * MAX_SPEED
            left_speed = right_speed = base_speed

        left_motor.setVelocity(left_speed)
        right_motor.setVelocity(right_speed)

finally:
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)

    figure, axis = plt.subplots(figsize=(8, 8))
    if obstacle_x:
        axis.scatter(
            obstacle_x,
            obstacle_y,
            label="Detected obstacles",
            color="crimson",
            s=12,
            marker="x",
        )
    if path_x:
        axis.plot(path_x, path_y, color="royalblue", linewidth=1, label="Robot path")
        axis.scatter(path_x[0], path_y[0], color="green", s=35, label="Start")
        axis.scatter(path_x[-1], path_y[-1], color="black", s=35, label="Finish")

    half_size = 0.75
    axis.plot(
        [-half_size, half_size, half_size, -half_size, -half_size],
        [-half_size, -half_size, half_size, half_size, -half_size],
        color="black",
        linewidth=1.5,
        label="Arena boundary",
    )
    axis.set(
        title="E-puck 2D obstacle map",
        xlabel="X (m)",
        ylabel="Y (m)",
        xlim=(-0.8, 0.8),
        ylim=(-0.8, 0.8),
        aspect="equal",
    )
    axis.grid(True, linestyle=":", alpha=0.6)
    axis.legend(loc="upper right")
    figure.tight_layout()
    map_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "robot_obstacles.png")
    figure.savefig(map_path, dpi=300)
    plt.close(figure)
    print("2D obstacle map saved to: {}".format(map_path))
