import time
from HW_MechDog import MechDog
from motion import play, setup, wait_steady, play_safe

# repeat one motion TIMES times and count (motion test, WBS 4.1.3)
# MOTION: "stand", "down", "playbow", "paws", "welcome", "stretch"
MOTION = "stand"
TIMES = 10
GAP = 2        # seconds between tries
WALK_BACK = True  # paws: walk back after each try (stays on the desk)

time.sleep(2)  # tilt sensor needs time after reset
mechdog = MechDog()
setup(mechdog)
time.sleep(1)


def one_try():
    if MOTION == "playbow":
        play("playbow")
        play("stomp", 2)
        play("stand")
    elif MOTION == "paws":
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
        try:
            mechdog.move(80, 0)
            time.sleep(0.5)
        finally:
            mechdog.move(0, 0)
        wait_steady()
        t1 = play_safe("paw_a", 18)
        t2 = play_safe("paw_a", 18)
        print("  worst tilt", int(max(t1, t2)))
        if WALK_BACK:
            mechdog.set_default_pose(duration = 500)
            time.sleep(1)
            try:
                mechdog.move(-80, 0)    # walk back so it does not reach the desk edge
                time.sleep(0.5)
            finally:
                mechdog.move(0, 0)
            time.sleep(1)
    elif MOTION == "stretch":
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
        mechdog.action_run("stretch_oneself")
        time.sleep(5)
    else:
        play(MOTION)


for i in range(TIMES):
    print("try", i + 1, "/", TIMES, MOTION)
    one_try()
    time.sleep(GAP)

play("stand")
print("done", MOTION, TIMES)
