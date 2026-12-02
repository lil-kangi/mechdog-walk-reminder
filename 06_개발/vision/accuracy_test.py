# Face detection accuracy test for MechDog (UT-01 in 07_test/test plan).
# One trial = sit PRESENT_S seconds + leave ABSENT_S seconds. Run TRIALS trials per condition.
# Follow the beeps:
#   1 beep  = within GAP_S seconds sit down (do the CONDITION: normal work, head turned, ...)
#   2 beeps = within GAP_S seconds leave (no face in front of the camera)
#   3 beeps = finished
# The GAP_S seconds after each beep are not scored.
#
# Trial judge (same idea as sit_dog.py):
#   sit   O = face seen within FIRST_S seconds, and never lost for MISS_S seconds or more
#   leave O = face never seen
# Each trial is saved to acc_result.txt on the MechDog right away (safe if USB drops).

import time
import Hiwonder
import Hiwonder_IIC

# ---------------- settings ----------------
CONDITION = "normal"  # normal / head_turned / head_down / dark
TRIALS = 5            # 4 conditions x 5 trials = 20 (UT-01)
PRESENT_S = 30
ABSENT_S = 30
GAP_S = 5             # time to move after a beep (not scored)
SAMPLE_MS = 300
FIRST_S = 10          # sit: face must be seen within this many seconds
MISS_S = 15           # sit: losing the face this long = "got up" in demo mode (AWAY_RESET)
POSE = "down"         # "down" = lie down like when counting (Yuna's motion), "stand" = default pose
USE_BODY = False      # True = same as sit_dog USE_BODY: after the first face, an ultrasonic reading
                      # BODY_MIN_CM..BODY_MAX_CM within BODY_HOLD_MS also counts as "there" (12/2)
BODY_MIN_CM = 35
BODY_MAX_CM = 75
BODY_HOLD_MS = 5000

# Body slot number -> number for Hiwonder_IIC.IIC() (they are swapped)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01

cam = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])
sonar = Hiwonder_IIC.I2CSonar(Hiwonder_IIC.IIC(1))   # built-in ultrasonic (USE_BODY)
buzzer = Hiwonder.Buzzer()
read_errors = 0


def beep(n):
    for i in range(n):
        try:
            buzzer.playTone(1500, 150, True)
        except Exception as e:
            print("beep error:", e)
        time.sleep_ms(150)


def read_face():
    global read_errors
    try:
        rec = cam.readfrom_mem(ESP32CAM_ADDR, ESP32CAM_FACE, 4)
        return 1 if len(rec) == 4 and rec[2] > 0 else 0
    except Exception:
        read_errors += 1
        return 0


body_at = None


def body_near():
    # True if the ultrasonic saw something BODY_MIN_CM..BODY_MAX_CM within BODY_HOLD_MS
    global body_at
    try:
        d = sonar.getDistance()
    except Exception:
        d = 0
    now = time.ticks_ms()
    if BODY_MIN_CM <= d <= BODY_MAX_CM:
        body_at = now
    return body_at is not None and time.ticks_diff(now, body_at) <= BODY_HOLD_MS


def record(seconds, sitting=False):
    # returns (first face time s or -1, longest miss s after the first face, frames seen, frames total)
    # sitting=True: the dog already thinks someone sits (leave phase), so the body counts from the start
    global body_at
    body_at = None
    start = time.ticks_ms()
    first = -1
    last = None
    longest = 0
    seen = 0
    n = 0
    while time.ticks_diff(time.ticks_ms(), start) < seconds * 1000:
        t = time.ticks_diff(time.ticks_ms(), start) / 1000
        n += 1
        there = read_face()
        if there and first < 0:
            sitting = True
        if USE_BODY and body_near() and sitting:
            there = 1
        if there:
            seen += 1
            if first < 0:
                first = t
            if last is not None and t - last > longest:
                longest = t - last
            last = t
        time.sleep_ms(SAMPLE_MS)
    if last is not None and seconds - last > longest:
        longest = seconds - last
    return first, longest, seen, n


def save(line):
    print(line)
    try:
        with open("acc_result.txt", "a") as f:
            f.write(line + "\n")
    except Exception as e:
        print("save error:", e)


# ---------------- pose ----------------
from HW_MechDog import MechDog
mechdog = MechDog()
time.sleep(1)
mechdog.set_default_pose(duration = 500)
time.sleep(1.5)
if POSE == "down":
    try:
        from motion import play, setup
        setup(mechdog)
        play("down")
    except Exception as e:
        print("no motion.py, use built-in go_prone:", e)
        mechdog.action_run("go_prone")
        time.sleep(2)

if ESP32CAM_ADDR not in cam.scan():
    beep(5)
    raise SystemExit("CAMERA NOT FOUND: check the 4-pin cable (camera box <-> body slot %d)" % CAM_SLOT)
read_face()   # first read can be wrong, skip it

save("==== UT-01 %s, pose %s, %d trials, body %s ====" % (CONDITION, POSE, TRIALS, "on" if USE_BODY else "off"))
sit_ok = 0
leave_ok = 0
for r in range(TRIALS):
    beep(1)
    time.sleep(GAP_S)
    first, miss, seen, n = record(PRESENT_S)
    s_ok = 0 <= first <= FIRST_S and miss < MISS_S
    beep(2)
    time.sleep(GAP_S)
    first2, miss2, seen2, n2 = record(ABSENT_S, sitting=s_ok)
    l_ok = seen2 == 0
    sit_ok += s_ok
    leave_ok += l_ok
    save("trial %d/%d %s: sit %s (first face %.1fs, longest miss %.1fs, seen %d/%d) | leave %s (seen %d/%d)"
         % (r + 1, TRIALS, CONDITION, "O" if s_ok else "X", first, miss, seen, n,
            "O" if l_ok else "X", seen2, n2))
beep(3)

total = 2 * TRIALS
save("---- %s: sit O %d/%d (missed %d), leave O %d/%d (false face %d), all %d/%d = %.0f%%, read errors %d ----"
     % (CONDITION, sit_ok, TRIALS, TRIALS - sit_ok, leave_ok, TRIALS, TRIALS - leave_ok,
        sit_ok + leave_ok, total, 100.0 * (sit_ok + leave_ok) / total, read_errors))
print("ACC_DONE")
