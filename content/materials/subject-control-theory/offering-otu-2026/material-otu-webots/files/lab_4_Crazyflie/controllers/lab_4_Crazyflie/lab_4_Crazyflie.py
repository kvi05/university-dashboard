from controller import Robot
from math import cos, sin

TIME_STEP = 64
DT = TIME_STEP / 1000.0
TARGET_ALTITUDE = 0.200  # h = 20 cm; Webots uses metres
TARGET_DISTANCE = 2.000  # 
MOVE_AXIS = 0            # 0: world X, 1: world Y
MOVE_DIRECTION = 1.0

robot = Robot()
gps = robot.getDevice("gps")
gps.enable(TIME_STEP)
inertial_unit = robot.getDevice("inertial_unit")
inertial_unit.enable(TIME_STEP)
gyro = robot.getDevice("gyro")
gyro.enable(TIME_STEP)

motors = []
for name in ("m1_motor", "m2_motor", "m3_motor", "m4_motor"):
    motor = robot.getDevice(name)
    motor.setPosition(float("inf"))
    motor.setVelocity(0.0)
    motors.append(motor)

# Starting values; tune them if the model oscillates in the selected world.
HOVER_THRUST = 55.0
MAX_THRUST = 90.0
Kp_z, Ki_z, Kd_z = 45.0, 1.0, 14.0
# One PID controls the selected horizontal coordinate.
Kp_horizontal, Ki_horizontal, Kd_horizontal = 0.5, 0.01, 0.5
MAX_HORIZONTAL_INTEGRAL = 0.02
MAX_INTEGRAL = 0.8
Kp_att, Kd_att = 6.0, 1.2
MAX_TILT = 0.08  # safety limit for the requested horizontal tilt, radians
MAX_ATTITUDE_CORRECTION = 6.0
ALTITUDE_TOLERANCE = 0.004
DISTANCE_TOLERANCE = 0.004

start_position = None
position_target = None
previous_error_z = 0.0
previous_error_xy = 0.0
integral_xy = 0.0
integral_z = 0.0
phase = "takeoff"
altitude_time = 0.0


def clamp(value, lower, upper):
    return max(lower, min(upper, value))


while robot.step(TIME_STEP) != -1:
    position = gps.getValues()
    attitude = inertial_unit.getRollPitchYaw()
    angular_velocity = gyro.getValues()

    if start_position is None:
        start_position = [position[0], position[1]]
        position_target = list(start_position)
        position_target[MOVE_AXIS] += MOVE_DIRECTION * TARGET_DISTANCE

    altitude = position[2]
    error_z = TARGET_ALTITUDE - altitude
    integral_z = clamp(integral_z + error_z * DT, -MAX_INTEGRAL, MAX_INTEGRAL)
    derivative_z = (error_z - previous_error_z) / DT
    previous_error_z = error_z
    vertical = Kp_z * error_z + Ki_z * integral_z + Kd_z * derivative_z

    horizontal = 0.0
    if phase == "takeoff":
        if abs(error_z) < ALTITUDE_TOLERANCE:
            altitude_time += DT
            if altitude_time >= 1.0:
                phase = "translate"
        else:
            altitude_time = 0.0
    elif phase == "translate":
        error_xy = position_target[MOVE_AXIS] - position[MOVE_AXIS]
        velocity_xy = (error_xy - previous_error_xy) / DT
        previous_error_xy = error_xy
        # One PID produces the horizontal correction for the selected axis.
        integral_xy = clamp(integral_xy + error_xy * DT,
                            -MAX_HORIZONTAL_INTEGRAL,
                            MAX_HORIZONTAL_INTEGRAL)
        horizontal = (Kp_horizontal * error_xy +
                      Ki_horizontal * integral_xy +
                      Kd_horizontal * velocity_xy)
        horizontal = clamp(horizontal, -MAX_TILT, MAX_TILT)
        # Stop the translation only after the position and speed are both small.
        if (abs(error_xy) < DISTANCE_TOLERANCE and
                abs(velocity_xy) < 0.02):
            phase = "hold"
    elif phase == "hold":
        # No horizontal command: attitude controller returns the drone to level.
        horizontal = 0.0

    # Transform the world-axis command into the current body frame.
    yaw = attitude[2]
    command_x = horizontal if MOVE_AXIS == 0 else 0.0
    command_y = horizontal if MOVE_AXIS == 1 else 0.0
    pitch_command = command_x * cos(yaw) + command_y * sin(yaw)
    roll_command = -command_x * sin(yaw) + command_y * cos(yaw)

    # The single horizontal PID directly produces the desired tilt angle.
    if MOVE_AXIS == 0:
        pitch_target = clamp(pitch_command, -MAX_TILT, MAX_TILT)
        roll_target = 0.0
    else:
        roll_target = clamp(roll_command, -MAX_TILT, MAX_TILT)
        pitch_target = 0.0
    if phase == "hold":
        roll_target = 0.0
        pitch_target = 0.0

    # The PID output is a motor-mixing correction and therefore has different units.
    roll_input = clamp(Kp_att * (roll_target - attitude[0])
                       - Kd_att * angular_velocity[0],
                       -MAX_ATTITUDE_CORRECTION, MAX_ATTITUDE_CORRECTION)
    pitch_input = -clamp(Kp_att * (pitch_target - attitude[1])
                        - Kd_att * angular_velocity[1],
                        -MAX_ATTITUDE_CORRECTION, MAX_ATTITUDE_CORRECTION)
    thrust = clamp(HOVER_THRUST + vertical, 0.0, MAX_THRUST)

    # Signs correspond to the thrust constants in Crazyflie.proto.
    motors[0].setVelocity(-(thrust - roll_input + pitch_input))
    motors[1].setVelocity(thrust - roll_input - pitch_input)
    motors[2].setVelocity(-(thrust + roll_input - pitch_input))
    motors[3].setVelocity(thrust + roll_input + pitch_input)

    # print("phase=%s altitude=%.3f m target=%.3f m position=(%.3f, %.3f)" %
    #       (phase, altitude, TARGET_ALTITUDE, position[0], position[1]))
    print(f"pitch_target {pitch_target}; pitch_input {pitch_input};")
#     print(
#     "yaw=%.3f horizontal=%.3f pitch=%.3f roll=%.3f" %
#     (yaw, horizontal, pitch_command, roll_command)
# )