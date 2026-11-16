# MechDog: face camera + sitting judge + nag actions (one file).
# Upload this file alone with Hiwonder Python Editor.
# SitJudge below is a COPY of sit_logic.py (tested on PC with sim_pc.py).
# If you change the rules, change both files.

import time
import struct
import Hiwonder_IIC
from HW_MechDog import MechDog

# ---------------- settings ----------------
# 1 = test (seconds), 60 = real (minutes)
UNIT = 1

# got up: face not seen for more than 30 seconds (always seconds)
AWAY_RESET = 30
STAGE_TIMES = [25 * UNIT, 30 * UNIT, 32 * UNIT, 45 * UNIT]
STAGE_NAMES = ["look", "play_pose", "come_and_paw", "sulk"]

# ESP32-S3 vision module
# Body slot number (printed on MechDog) -> number for Hiwonder_IIC.IIC()
# They are swapped: slot 1 = IIC(2), slot 2 = IIC(1)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1    # camera cable is in body slot 1
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01


# ---------------- judge (copy of sit_logic.py) ----------------
class SitJudge:
    def __init__(self, away_reset=AWAY_RESET, stage_times=STAGE_TIMES):
        self.away_reset = away_reset
        self.stage_times = stage_times
        self.reset()

    def reset(self):
        self.sit_start = None
        self.last_seen = None
        self.stage = 0

    def sit_time(self, now):
        if self.sit_start is None:
            return 0
        return now - self.sit_start

    def update(self, face_seen, now):
        events = []

        if face_seen:
            if self.sit_start is None:
                self.sit_start = now
                events.append("sit_start")
            self.last_seen = now

        elif self.sit_start is not None:
            if now - self.last_seen >= self.away_reset:
                events.append("got_up")
                self.reset()
                return events

        # nag only when the owner is actually there
        if face_seen and self.stage < len(self.stage_times):
            if self.sit_time(now) >= self.stage_times[self.stage]:
                events.append("stage%d_%s" % (self.stage + 1, STAGE_NAMES[self.stage]))
                self.stage += 1

        return events


# ---------------- hardware ----------------
mechdog = MechDog()
cam_iic = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])
time.sleep(2)
mechdog.set_default_pose()
time.sleep(1)

cam_error_shown = False


def read_face():
    # True if a face is seen
    global cam_error_shown
    try:
        rec = cam_iic.readfrom_mem(ESP32CAM_ADDR, ESP32CAM_FACE, 4)
    except Exception as e:
        if not cam_error_shown:
            print("camera read error:", e)
            cam_error_shown = True
        return False
    if len(rec) != 4:
        return False
    x, y, w, h = struct.unpack('<BBBB', rec)
    return w > 0


def do_action(name, wait):
    mechdog.set_default_pose(duration = 500)
    time.sleep(1)
    mechdog.action_run(name)
    time.sleep(wait)


def on_event(ev):
    print(ev)
    if ev == "stage1_look":
        do_action("nodding_motion", 2)
    elif ev == "stage2_play_pose":
        do_action("stretch_oneself", 5)
    elif ev == "stage3_come_and_paw":
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)
        mechdog.move(80, 0)
        time.sleep(2)
        mechdog.move(0, 0)
        do_action("handshake", 4)
    elif ev == "stage4_sulk":
        do_action("go_prone", 2)
    elif ev == "got_up":
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)


# ---------------- main loop ----------------
judge = SitJudge()
last_seen_print = None
print("sit_dog start")

while True:
    now = time.time()
    face = read_face()

    if face != last_seen_print:
        print("face" if face else "no face", " sit =", int(judge.sit_time(now)))
        last_seen_print = face

    for ev in judge.update(face, now):
        on_event(ev)

    time.sleep(0.2)
