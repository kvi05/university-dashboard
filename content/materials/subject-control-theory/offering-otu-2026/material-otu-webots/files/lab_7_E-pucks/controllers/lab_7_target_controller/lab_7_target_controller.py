import math
from controller import Robot

TIME_STEP = 32
MAX_SPEED = 6.28
BASE_SPEED = 3.0

K_P_HEADING = 2.0
K_P_CROSS = 3.0
WAYPOINT_TOLERANCE = 0.08

# Замкнутый контур буквы «А».
A_WAYPOINTS = [
    (-0.80, -0.80),
    (0.00,  0.80),
    (0.80, -0.80),
    (-0.45, -0.15),
    (0.45, -0.15),
]


def get_heading(compass_values):
    return math.atan2(compass_values[0], compass_values[1])


def normalize_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def main():
    robot = Robot()

    left_motor = robot.getDevice("left wheel motor")
    right_motor = robot.getDevice("right wheel motor")
    left_motor.setPosition(float("inf"))
    right_motor.setPosition(float("inf"))
    left_motor.setVelocity(0.0)
    right_motor.setVelocity(0.0)

    gps = robot.getDevice("target_gps")
    gps.enable(TIME_STEP)

    compass = robot.getDevice("target_compass")
    compass.enable(TIME_STEP)

    emitter = robot.getDevice("emitter")
    waypoint_index = 1

    print('Запуск движения по траектории буквы "А"...')

    while robot.step(TIME_STEP) != -1:
        position = gps.getValues()
        compass_values = compass.getValues()

        if math.isnan(position[0]) or math.isnan(compass_values[0]):
            continue

        x_curr, y_curr = position[0], position[1]

        x_goal, y_goal = A_WAYPOINTS[waypoint_index]
        if math.hypot(x_goal - x_curr, y_goal - y_curr) < WAYPOINT_TOLERANCE:
            waypoint_index = (waypoint_index + 1) % len(A_WAYPOINTS)
            x_goal, y_goal = A_WAYPOINTS[waypoint_index]

        emitter.send(f"{x_curr}, {y_curr}".encode("utf-8"))

        previous_index = (waypoint_index - 1) % len(A_WAYPOINTS)
        x_start, y_start = A_WAYPOINTS[previous_index]
        dx_segment = x_goal - x_start
        dy_segment = y_goal - y_start
        segment_length = math.hypot(dx_segment, dy_segment)

        if segment_length < 1e-6:
            continue

        theta_ref = math.atan2(dy_segment, dx_segment)
        cross_track = (
            -dy_segment * (x_curr - x_start)
            + dx_segment * (y_curr - y_start)
        ) / segment_length

        theta_curr = get_heading(compass_values)
        heading_error = normalize_angle(theta_ref - theta_curr)
        turn_speed = K_P_HEADING * heading_error - K_P_CROSS * cross_track

        left_speed = BASE_SPEED - turn_speed
        right_speed = BASE_SPEED + turn_speed
        left_speed = max(min(left_speed, MAX_SPEED), -MAX_SPEED)
        right_speed = max(min(right_speed, MAX_SPEED), -MAX_SPEED)

        left_motor.setVelocity(left_speed)
        right_motor.setVelocity(right_speed)


if __name__ == "__main__":
    main()
