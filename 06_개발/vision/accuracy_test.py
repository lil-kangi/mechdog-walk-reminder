# Face detection accuracy test for MechDog.
# Follow the beeps (eye light also changes):
#   1 beep  (eyes GREEN) = within GAP_S seconds sit down and look at your screen as usual
#   2 beeps (eyes BLUE)  = within GAP_S seconds leave (no face in front of the camera)
#   3 beeps              = finished
# The GAP_S seconds after each beep are not scored.
# On our MechDog the red eye light does not show (it stays blue), so we use beeps.
# At the end it prints accuracy, precision, recall for each smoothing rule.

import time
import Hiwonder
import Hiwonder_IIC

# ---------------- settings ----------------
LABEL = "test"        # write the condition, e.g. "desk15cm_dist50_light_on"
ROUNDS = 3            # one round = PRESENT_S + ABSENT_S
PRESENT_S = 30
ABSENT_S = 30
GAP_S = 5             # yellow time between phases (not scored)
SAMPLE_MS = 300
SMOOTH_S = (0, 1, 2, 3)   # "face if seen in the last N seconds"
# Raise the front of the body so the camera looks up at a seated face.
# 11/18 low table, dist 50cm, height diff 30cm: 0 steps = no face, 12 steps (about 11 deg) = 10/10
PITCH_STEPS = 13

# Body slot number -> number for Hiwonder_IIC.IIC() (they are swapped)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01

cam = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])
sonar = Hiwonder_IIC.I2CSonar(Hiwonder_IIC.IIC(1))   # built-in ultrasonic (eye light)


def led(r, g, b):
    # index 0 (both eyes) did not work on our MechDog -> set eye 1 and eye 2
    for eye in (1, 2):
        try:
            sonar.setRGB(eye, r, g, b)
        except Exception as e:
            print("led error:", e)


buzzer = Hiwonder.Buzzer()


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


T0 = time.ticks_ms()
# Score while measuring (no big list -> no MemoryError)
# counts[s] = [TP, FN, FP, TN] for smoothing rule s
counts = {}
for s in SMOOTH_S:
    counts[s] = [0, 0, 0, 0]
last_face_t = -100000
read_errors = 0


def record(truth, seconds):
    global last_face_t
    start = time.ticks_ms()
    bits = bytearray()
    while time.ticks_diff(time.ticks_ms(), start) < seconds * 1000:
        f = read_face()
        t = time.ticks_diff(time.ticks_ms(), T0)
        if f:
            last_face_t = t
        for s in SMOOTH_S:
            pred = 1 if t - last_face_t <= s * 1000 else 0
            c = counts[s]
            if truth and pred:
                c[0] += 1
            elif truth:
                c[1] += 1
            elif pred:
                c[2] += 1
            else:
                c[3] += 1
        bits.append(49 if f else 48)
        time.sleep_ms(SAMPLE_MS)
    return bits.decode()


def tilt():
    # body tilt in degrees (shows the raised pose is still held)
    if PITCH_STEPS:
        return "tilt %.1f" % imu.read_angle()[1]
    return ""


def gap(n_beeps, color):
    led(color[0], color[1], color[2])
    beep(n_beeps)
    time.sleep(GAP_S)


if PITCH_STEPS:
    from HW_MechDog import MechDog
    mechdog = MechDog()
    imu = Hiwonder_IIC.MPU()
    time.sleep(1)
    mechdog.set_default_pose(duration = 500)
    time.sleep(1.5)
    for i in range(PITCH_STEPS):
        mechdog.transform([0, 0, 0], [0, 1, 0], 80)
        time.sleep_ms(150)
    time.sleep(0.5)

print("accuracy test start:", LABEL, "pitch steps", PITCH_STEPS)
if ESP32CAM_ADDR not in cam.scan():
    beep(5)
    raise SystemExit("CAMERA NOT FOUND: check the 4-pin cable (camera box <-> body slot %d)" % CAM_SLOT)
read_face()   # first read can be wrong, skip it
for r in range(ROUNDS):
    gap(1, (0, 255, 0))
    print("round", r + 1, "/", ROUNDS, "PRESENT", record(1, PRESENT_S), tilt())
    gap(2, (0, 0, 255))
    print("round", r + 1, "/", ROUNDS, "ABSENT ", record(0, ABSENT_S), tilt())
beep(3)

lines = ["---- result: %s ----" % LABEL, "camera read errors: %d" % read_errors]
for s in SMOOTH_S:
    tp, fn, fp, tn = counts[s]
    n = tp + fn + fp + tn
    acc = 100.0 * (tp + tn) / n if n else 0
    pre = 100.0 * tp / (tp + fp) if tp + fp else 0
    rec = 100.0 * tp / (tp + fn) if tp + fn else 0
    lines.append("smooth %ds: accuracy %.1f%%  precision %.1f%%  recall %.1f%%  (TP %d FN %d FP %d TN %d, n %d)"
                 % (s, acc, pre, rec, tp, fn, fp, tn, n))
for line in lines:
    print(line)
# also save on MechDog, so the result is not lost if the USB connection drops
try:
    with open("acc_result.txt", "a") as f:
        for line in lines:
            f.write(line + "\n")
    print("saved to acc_result.txt")
except Exception as e:
    print("save error:", e)
print("ACC_DONE")
