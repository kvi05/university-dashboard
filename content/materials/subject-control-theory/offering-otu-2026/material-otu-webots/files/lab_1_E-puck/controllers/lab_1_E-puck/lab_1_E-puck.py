from controller import Robot

TIME_STEP = 64
MAX_SPEED = 6.28
CRUISE_SPEED = 3.2
TURN_SPEED = 3.0

robot = Robot()
left_motor = robot.getDevice('left wheel motor')
right_motor = robot.getDevice('right wheel motor')
left_motor.setPosition(float('inf'))
right_motor.setPosition(float('inf'))

proximity_sensors = []
for index in range(8):
    sensor = robot.getDevice(f'ps{index}')
    sensor.enable(TIME_STEP)
    proximity_sensors.append(sensor)

leds = []
for index in range(10):
    try:
        leds.append(robot.getDevice(f'led{index}'))
    except Exception:
        pass


def set_speed(left, right):
    """Устанавливает скорость левого и правого колёс."""
    left_motor.setVelocity(max(-MAX_SPEED, min(MAX_SPEED, left)))
    right_motor.setVelocity(max(-MAX_SPEED, min(MAX_SPEED, right)))


def set_leds(value):
    """Включает или выключает светодиоды робота."""
    for led in leds:
        led.set(value)


def obstacle_detected():
    """обнаружение препятствий"""
    front_left = proximity_sensors[7].getValue()
    front_right = proximity_sensors[0].getValue()
    side_left = proximity_sensors[6].getValue()
    side_right = proximity_sensors[1].getValue()
    return max(front_left, front_right) > 80 or max(side_left, side_right) > 110


def avoid_obstacle():
    """Отъезжает от препятствия и выполняет поворот в безопасную сторону."""
    front_left = proximity_sensors[7].getValue()
    front_right = proximity_sensors[0].getValue()
    turn_left = front_right > front_left

    # отезжаем назад
    set_speed(-TURN_SPEED, -TURN_SPEED)
    for _ in range(5):
        if robot.step(TIME_STEP) == -1:
            return

    # поворачиваем
    if turn_left:
        set_speed(-TURN_SPEED, TURN_SPEED)
    else:
        set_speed(TURN_SPEED, -TURN_SPEED)
    for _ in range(12):
        if robot.step(TIME_STEP) == -1:
            return

    set_leds(0)


set_leds(0)
while robot.step(TIME_STEP) != -1:
    if obstacle_detected():
        set_leds(1)
        avoid_obstacle()
    else:
        left_side = proximity_sensors[5].getValue() + proximity_sensors[6].getValue()
        right_side = proximity_sensors[1].getValue() + proximity_sensors[2].getValue()
        correction = (right_side - left_side) * 0.003
        set_speed(CRUISE_SPEED + correction, CRUISE_SPEED - correction)