import time
from HW_MechDog import MechDog

# 1 = test (seconds), 60 = real (minutes)
UNIT = 1

STAGE1 = 25 * UNIT
STAGE2 = 30 * UNIT
STAGE3 = 32 * UNIT
SULK   = 45 * UNIT

mechdog = MechDog()
time.sleep(2)
mechdog.set_default_pose()
time.sleep(1)

def do_action(name, wait):
    mechdog.set_default_pose(duration = 500)
    time.sleep(1)
    mechdog.action_run(name)
    time.sleep(wait)

start = time.time()
stage = 0
print("start sitting timer")

while True:
    sit_time = time.time() - start

    if stage == 0 and sit_time >= STAGE1:
        print("stage 1: look at owner")
        do_action("nodding_motion", 2)
        stage = 1

    elif stage == 1 and sit_time >= STAGE2:
        print("stage 2: play pose")
        do_action("stretch_oneself", 5)
        stage = 2

    elif stage == 2 and sit_time >= STAGE3:
        print("stage 3: come and paw")
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
        mechdog.move(80, 0)
        time.sleep(2)
        mechdog.move(0, 0)
        do_action("handshake", 4)
        stage = 3

    elif stage == 3 and sit_time >= SULK:
        print("ignored: sulk")
        do_action("go_prone", 2)
        print("end")
        break

    time.sleep(0.2)
