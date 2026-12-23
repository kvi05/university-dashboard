from controller import Robot, GPS, Compass
import math

# Параметры параболы: y = ax^2 + bx + c
a = 0.5
b = -1.0
c = 3

# Параметры ПИД-регулятора
Kp = 1.0
Ki = 0.3
Kd = 0.1

# Настройки
TIME_STEP = 64
MAX_SPEED = 6.28  # Максимальная скорость колес e-puck

# Инициализация робота
robot = Robot()
gps = robot.getDevice("gps")
gps.enable(TIME_STEP)

compass = robot.getDevice("compass")
compass.enable(TIME_STEP)

left_motor = robot.getDevice("left wheel motor")
right_motor = robot.getDevice("right wheel motor")

left_motor.setPosition(float('inf'))
right_motor.setPosition(float('inf'))
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

# PID переменные
prev_error = 0.0
integral = 0.0


def pid_controller(error, prev_error, integral, dt):
    """Рассчитывает выход ПИД-регулятора."""
    integral += error * dt
    derivative = (error - prev_error) / dt
    correction = Kp * error + Ki * integral + Kd * derivative
    return correction, error, integral


def get_bearing(north):
    dir_x = north[0]
    dir_y = north[1]
    angle_rad = math.atan2(dir_x, dir_y)
    # angle_deg = math.degrees(angle_rad)
    # if angle_deg < 0:
    #     angle_deg += 360.0
    print(f"Угол между направлением робота и осью X: {math.degrees(angle_rad):.1f}°")
    return angle_rad

while robot.step(TIME_STEP) != -1:

    # Текущие координаты
    position = gps.getValues()
    x = position[0]
    y = position[1]

    # Целевая точка на параболе (по текущему x)
    target_y = a * x**2 + b * x + c

    # Производная для получения направления касательной
    dy_dx = 2 * a * x + b
    target_theta = math.atan(dy_dx)

    # Текущий угол поворота
    compass_val = compass.getValues()
    current_theta = get_bearing(compass_val)

    # Ошибка по направлению
    error = target_theta - current_theta
    error = math.atan2(math.sin(error), math.cos(error))  # нормализация

    # PID-регулятор
    correction, prev_error, integral = pid_controller(
        error, prev_error, integral, TIME_STEP / 1000.0
    )

    # Расчет скоростей колес
    left_speed = MAX_SPEED * (1.0 - correction)
    right_speed = MAX_SPEED * (1.0 + correction)

    # Ограничение скорости
    left_speed = max(min(left_speed, MAX_SPEED), -MAX_SPEED)
    right_speed = max(min(right_speed, MAX_SPEED), -MAX_SPEED)

    # Установка скоростей
    left_motor.setVelocity(left_speed)
    right_motor.setVelocity(right_speed)
