# Battery measurement (WBS 2.2.2).
# Run on a fully charged MechDog and leave it until the battery is empty.
# Every LOG_S seconds it writes "minutes, mV" to battery_log.txt on the MechDog.
# The file stays even after the battery dies -> read it next time.
#
# The factory low-battery beep is turned off while logging (Hiwonder.disableLowPowerAlarm).

import time
import Hiwonder
import Hiwonder_IIC
from HW_MechDog import MechDog

LOG_S = 30          # write every 30 seconds
POSE = "sit"        # "sit" = sit_dowm (less heat), "stand" = default pose (more load)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1

mechdog = MechDog()
cam = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])   # keep reading the camera like the real program
time.sleep(1)
try:
    Hiwonder.disableLowPowerAlarm()
except Exception as e:
    print("alarm off error:", e)

mechdog.set_default_pose(duration = 500)
time.sleep(1)
if POSE == "sit":
    mechdog.action_run("sit_dowm")
    time.sleep(3)

with open("battery_log.txt", "a") as f:
    f.write("start, pose %s\n" % POSE)

t0 = time.time()
print("battery log start, pose", POSE)
while True:
    mv = Hiwonder.Battery_power()
    minutes = (time.time() - t0) / 60
    line = "%.1f, %d" % (minutes, mv)
    print(line)
    with open("battery_log.txt", "a") as f:
        f.write(line + "\n")
    t_end = time.time() + LOG_S
    while time.time() < t_end:
        try:
            cam.readfrom_mem(0x52, 0x01, 4)
        except Exception:
            pass
        time.sleep(0.2)
