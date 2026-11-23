import time

# safety: stop if this file got broken during Download (letters without line breaks)
EXPECT = 2710
_f = open("demo_scenes.py")
_t = _f.read()
_f.close()
_n = len(_t) - _t.count(chr(13)) - _t.count(chr(10))
if _n != EXPECT:
    print("demo_scenes.py BROKEN", _n, "expected", EXPECT, "-> Download again")
    raise SystemExit

import Hiwonder_IIC
from HW_MechDog import MechDog
from sound_face import react, say
from motion import play, setup, wait_steady, play_safe

# demo: scenes 1 ~ 6 in order, no camera
# scene 4 waits for a real hand on the ultrasonic (max HAND_WAIT s)
GAP = 4             # seconds between scenes (time to explain)
HAND_CM = 15
HAND_WAIT = 15
WALK_S = 1          # 1 s walk = about 20 cm (+10 cm when stopping)
SHOW_BATTERY = True

mechdog = MechDog()
setup(mechdog)
sonar = Hiwonder_IIC.I2CSonar(Hiwonder_IIC.IIC(1))
time.sleep(1)


def next_scene(name):
    time.sleep(GAP)
    print(name)


def wait_hand():
    # real readings under HAND_CM only (6553 fail value also comes with no hand)
    # about half the readings fail even at 10 cm -> 3 hits, gaps under 1.5 s
    print(">> put your hand 10 cm in front of the blue eyes")
    hits = 0
    last_hit = 0
    t_end = time.time() + HAND_WAIT
    while time.time() < t_end:
        try:
            d = sonar.getDistance()
        except Exception:
            d = 0
        now = time.time()
        if 0 < d < HAND_CM:
            if now - last_hit > 1.5:
                hits = 0
            hits += 1
            last_hit = now
            if hits >= 3:
                print("hand")
                return
        time.sleep(0.2)
    print("no hand, go on")


def builtin(name, wait):
    mechdog.set_default_pose(duration = 500)
    time.sleep(1)
    mechdog.action_run(name)
    time.sleep(wait)


print("1 wait (counting)")
react("wait")
play("down")

next_scene("2 look (25 min)")
react("look")
play("stand")

next_scene("3 play pose (30 min)")
react("play_pose")
play("playbow")
play("stomp", 2)

next_scene("3 come and paw (32 min)")
react("come_and_paw")
mechdog.set_default_pose(duration = 500)
time.sleep(1)
try:
    mechdog.move(80, 0)
    time.sleep(WALK_S)
finally:
    mechdog.move(0, 0)   # always stop walking, even after an error
wait_steady()       # tilt sensor: wait until it stops shaking (fell once without this)
play_safe("paw_a", 18)   # paw down if it tilts more than 18 deg
say(2)
play_safe("paw_a", 18)   # same paw again (other paw tipped over sometimes)

time.sleep(GAP)
wait_hand()
print("4 hand -> wait")
react("hand")
play("down")

next_scene("5 stretch together")
react("stretch")
builtin("stretch_oneself", 5)

next_scene("6 welcome")
react("welcome")
play("welcome")

if SHOW_BATTERY:
    next_scene("battery low")
    react("battery")
    play("down")

time.sleep(GAP)
react("wait")
print("done")
