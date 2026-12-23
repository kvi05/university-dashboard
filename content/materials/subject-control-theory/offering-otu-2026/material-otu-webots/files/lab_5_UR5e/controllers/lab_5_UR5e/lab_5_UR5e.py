from controller import Robot
import math

TIME_STEP = 64
SPEED = 0.6
JOINT_NAMES = [
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_joint",
    "wrist_1_joint",
    "wrist_2_joint",
    "wrist_3_joint",
]

robot = Robot()
joints = [robot.getDevice(name) for name in JOINT_NAMES]
for joint in joints:
    joint.setVelocity(SPEED)

grip_left = robot.getDevice("gripper::left")
grip_right = robot.getDevice("gripper::right")


def pose(*angles):
    return [math.radians(angle) for angle in angles]


def move_to(target, seconds):
    for joint, angle in zip(joints, target):
        joint.setPosition(angle)
    for _ in range(round(seconds * 1000 / TIME_STEP)):
        if robot.step(TIME_STEP) == -1:
            return False
    return True


# Рабочие положения рассчитаны для координат банки и верхней грани коробки.
home = pose(0, -90, 120, -90, 0, 0)
above_can = pose(-33, -60, 125, -130, 0, 0)
pick_can  = pose(-33, -50, 115, -140, 0, 0)
above_box = pose(0, -60, 120, -140, 0, 0)
place_can = pose(0, -20, 80, -140, 0, 0)

# Открыть захват перед подходом к банке.
grip_left.setPosition(0.3)
grip_right.setPosition(0.3)
move_to(home, 1.0)
move_to(above_can, 3.0)
move_to(pick_can, 1)

# Захватить банку и выдержать паузу для закрытия пальцев.
grip_left.setPosition(0.001)
grip_right.setPosition(0.001)
move_to(pick_can, 0.5)

# Перенести банку на верхнюю грань коробки.
move_to(above_can, 1)
move_to(above_box, 1.5)
move_to(place_can, 1.5)

# Освободить банку на коробке.
grip_left.setPosition(0.3)
grip_right.setPosition(0.3)
# задержка
move_to(place_can, 0.5)

move_to(home, 3.0)

while robot.step(TIME_STEP) != -1:
    pass