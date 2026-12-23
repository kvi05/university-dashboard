import math
from controller import Robot

# Создание робота и получение шага моделирования.
robot = Robot()
timestep = int(robot.getBasicTimeStep())

# Подключение приводов левого и правого колёс.
left_motor = robot.getDevice('left wheel')
right_motor = robot.getDevice('right wheel')
left_motor.setPosition(float('inf'))
right_motor.setPosition(float('inf'))
left_motor.setVelocity(0.0)
right_motor.setVelocity(0.0)

# Включение энкодеров для измерения вращения колёс.
left_encoder = left_motor.getPositionSensor()
right_encoder = right_motor.getPositionSensor()
left_encoder.enable(timestep)
right_encoder.enable(timestep)

# Геометрические параметры робота и ограничение скорости колёс.
WHEEL_RADIUS = 0.0975
AXLE_LENGTH = 0.331
# в рад\с
MAX_SPEED = 5.24

# Координаты маршрута в системе координат Webots.
waypoints = [(1.5, -3.7), (-5.0, 2.4), (4.8, 5.9)]
current_wp_index = 0

x, y, theta = 0.0, 0.0, 0.0
last_left_enc = 0.0
last_right_enc = 0.0

POSITION_THRESHOLD = 0.1
# в м\с
LINEAR_SPEED_LIMIT = 0.4
# Коэфф силы влияния ошибки направления к текущей цели
ANGULAR_GAIN = 0.8

while robot.step(timestep) != -1:
    # Считываем текущие углы поворота колёс.
    left_enc = left_encoder.getValue()
    right_enc = right_encoder.getValue()

    d_left = (left_enc - last_left_enc) * WHEEL_RADIUS
    d_right = (right_enc - last_right_enc) * WHEEL_RADIUS
    last_left_enc = left_enc
    last_right_enc = right_enc

    # Вычисляем пройденное расстояние и изменение курса робота.
    d_center = (d_left + d_right) / 2.0
    d_theta = (d_right - d_left) / AXLE_LENGTH
    x += d_center * math.cos(theta + d_theta / 2.0)
    y += d_center * math.sin(theta + d_theta / 2.0)
    theta = math.atan2(math.sin(theta + d_theta), math.cos(theta + d_theta))

    if current_wp_index >= len(waypoints):
        left_motor.setVelocity(0.0)
        right_motor.setVelocity(0.0)
        break

    # Выбираем текущую точку и определяем расстояние до неё.
    target_x, target_y = waypoints[current_wp_index]
    dx = target_x - x
    dy = target_y - y
    distance = math.hypot(dx, dy)

    if distance < POSITION_THRESHOLD:
        current_wp_index += 1
        continue

    # Находим требуемый угол движения и ошибку ориентации.
    target_theta = math.atan2(dy, dx)
    alpha = math.atan2(math.sin(target_theta - theta),
                       math.cos(target_theta - theta))

    # Движение к точке с уменьшением скорости на резких поворотах.
    v_linear = min(LINEAR_SPEED_LIMIT, 0.5 * distance*2) * max(0.1, math.cos(alpha))
    v_angular = ANGULAR_GAIN * alpha

    # Пересчёт линейной и угловой скоростей в скорости колёс.
    v_left = (v_linear - v_angular * AXLE_LENGTH / 2.0) / WHEEL_RADIUS
    v_right = (v_linear + v_angular * AXLE_LENGTH / 2.0) / WHEEL_RADIUS
    v_left = max(-MAX_SPEED, min(MAX_SPEED, v_left))
    v_right = max(-MAX_SPEED, min(MAX_SPEED, v_right))

    left_motor.setVelocity(v_left)
    right_motor.setVelocity(v_right)
