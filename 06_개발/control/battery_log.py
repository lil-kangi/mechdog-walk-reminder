# Battery measurement (WBS 2.2.2).
# Run on a fully charged MechDog and leave it (USB unplugged).
# Every LOG_S seconds it writes "minutes, mV" to battery_log.txt on the MechDog.
# The file stays even after the battery dies -> read it next time.
#
# Start without USB: put "import battery_log" in main.py, unplug USB, turn the power on.
# Unplug the dot matrix (slot 3) to get real voltage: with it, Battery_power() is always 12432 (11/25).
# Without voltage the 6.8 V stop does not work -> the battery just runs out (about 125 min, 11/24).
#
# The factory low-battery beep is turned off while logging (Hiwonder.disableLowPowerAlarm).
# So this program beeps by itself and stops logging below STOP_MV (protect the battery).

import time
import Hiwonder
import Hiwonder_IIC
from HW_MechDog import MechDog

LOG_S = 30          # write every 30 seconds
POSE = "down"       # "down" = lie down like when counting (Yuna's motion), "stand" = default pose
STOP_MV = 6800      # below this: stop, beep every 10 s (6.8 V = 3.4 V per cell, a guess to protect the battery)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1

mechdog = MechDog()
cam = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])   # keep reading the camera like the real program
bz = Hiwonder.Buzzer()
time.sleep(1)
try:
    Hiwonder.disableLowPowerAlarm()
except Exception as e:
    print("alarm off error:", e)

mechdog.set_default_pose(duration = 500)
time.sleep(1)
if POSE == "down":
    try:
        from motion import play, setup
        setup(mechdog)
        play("down")
    except Exception as e:
        print("no motion.py, use built-in go_prone:", e)
        mechdog.action_run("go_prone")
        time.sleep(2)


def log(line):
    print(line)
    try:
        with open("battery_log.txt", "a") as f:
            f.write(line + "\n")
    except Exception as e:
        print("save error:", e)


log("start, pose %s, stop below %d mV" % (POSE, STOP_MV))
bz.playTone(1500, 300, True)    # start beep: logging started, you can leave it

t0 = time.time()
low_count = 0
while True:
    mv = Hiwonder.Battery_power()
    minutes = (time.time() - t0) / 60
    log("%.1f, %d" % (minutes, mv))
    # 2 low readings in a row -> stop (one reading can dip while servos move)
    low_count = low_count + 1 if 0 < mv < STOP_MV else 0
    if low_count >= 2:
        log("stop at %.1f min, %d mV" % (minutes, mv))
        break
    t_end = time.time() + LOG_S
    while time.time() < t_end:
        try:
            cam.readfrom_mem(0x52, 0x01, 4)
        except Exception:
            pass
        time.sleep(0.2)

# Logging finished: beep so someone turns it off and charges it
while True:
    for i in range(3):
        bz.playTone(1000, 200, True)
        time.sleep(0.2)
    time.sleep(10)
