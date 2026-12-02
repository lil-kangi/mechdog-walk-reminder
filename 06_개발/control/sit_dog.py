# MechDog: face camera + ultrasonic hand + sitting judge + actions (one file).
# Also download Yuna's 4 files first: dog_faces.py, sound_face.py (06_dev/sound),
# dog_moves.py, motion.py (06_dev/motion). Without them it still runs (built-in actions).
# The judge part below is a COPY of sit_logic.py (tested on PC with sim_pc.py).
# If you change the rules, change both files.
#
# State flow (requirements FR-001 to FR-008):
#   IDLE --face--> SITTING --25/30/32--> NAGGING --hand 2s (once)--> WAITING 15 --> NAGGING
#                                          |  `-- keep ignoring --> SULKING
#                                          `-- face gone 30s --> STRETCH (together) --face--> GREET --> SITTING
#   SITTING --face gone 30s (before nagging)--> IDLE (no reaction)

import time
import struct
import Hiwonder
import Hiwonder_IIC
from HW_MechDog import MechDog

# ---------------- settings ----------------
# 1 = test (seconds), 60 = real (minutes)
UNIT = 1
# True = demo for the mentor: short fixed seconds (see DEMO block below). False = use UNIT
DEMO = True

# Body slot number (printed on MechDog) -> number for Hiwonder_IIC.IIC()
# They are swapped: slot 1 = IIC(2), slot 2 = IIC(1)
SLOT_TO_IIC = {1: 2, 2: 1}
CAM_SLOT = 1    # camera cable is in body slot 1
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01

HAND_CM = 20    # hand closer than this to the ultrasonic eyes = hand. Flat palm in front of both eyes.
                # 11/25: sonar reads 4-5 cm more than real. Lying down, the hand can not get closer
                # than 16-17 cm -> 15 missed all (0/5), 20 got 3/5. No hand: never under 20 (min 21).
HAND_HITS = 3   # hand = this many near readings ...
HAND_WINDOW_MS = 5000  # ... within the last 5 s (readings come and go, Yuna 11/24)
USE_BODY = True # after the first face, an ultrasonic reading BODY_MIN_CM..BODY_MAX_CM within BODY_HOLD_MS
                # also counts as "still there" (head down / turned: the camera finds only front faces).
                # 12/2 test: head down 50% -> 90%. A person sitting read 48-63 cm, an empty chair nothing.
                # Starting still needs a face (a wall or monitor must not start the nagging). False = face only
BODY_MIN_CM = 35
BODY_MAX_CM = 75
BODY_HOLD_MS = 5000
WALK_S = 0.5    # stage 3 walk time. 0 = no walk (narrow desk), 0.5 s = about 10 cm (demo),
                # 1 s = about 20 cm (11/18 meeting), 2 s = about 30 cm
REST_POSE = "down"  # pose while counting: "down" (Yuna) or "stand" (if the camera misses the face)
SOUND_VOLUME = 90 # Aram's MP3 is heard only at about 90 (11/20). 0 = Yuna's volumes as is
VOICE = True      # short voice after the dog sound, so people know what the dog wants (mentor 11/27).
                  # Needs 0008-0015.mp3 on the TF card. A MechDog without them: set False (dog sounds only).
VOICE_GAP = 1.0   # seconds of dog sound before the voice starts
LOW_BATTERY_MIN = 100  # battery scene this many minutes after power on (0 = off).
                       # Battery test 11/24: full charge lasted about 125 min -> 100 min = about 20% left.
                       # Voltage can not be used: with the dot matrix in slot 3, Battery_power() is always 12432 (11/25).
                       # So start with a full charge.
BATTERY_DEMO_S = 8  # DEMO only: battery scene this many s after greet, then the demo ends (0 = off, team timetable 12/2)

# ---------------- judge (copy of sit_logic.py) ----------------
AWAY_RESET = 30          # face not seen this long -> owner got up (always seconds)
HAND_HOLD = 2            # hand in front of the ultrasonic this long -> "wait" (seconds)
STAGE_TIMES = [25 * UNIT, 30 * UNIT, 32 * UNIT, 45 * UNIT]
STAGE_NAMES = ["look", "play_pose", "come_and_paw", "sulk"]
WAIT_TIME = 15 * UNIT

# Demo times in seconds (only in this file, not in sit_logic.py)
# Team timetable 12/2. Sulk 60: the paw (walk + steady + paw twice + bark, from 22 s) takes
# about 20 s, then about 15 s for the hand (11/26 real test: with 30 or 40 there was no time)
if DEMO:
    STAGE_TIMES = [8, 14, 22, 60]
    WAIT_TIME = 20
    AWAY_RESET = 15      # shorter than 15 s: short camera misses look like "got up"

IDLE = "IDLE"
SITTING = "SITTING"        # counting, not nagging yet
NAGGING = "NAGGING"        # stage 1..3
WAITING = "WAITING"        # owner asked to wait (hand)
SULKING = "SULKING"        # stage 4
AWAY = "AWAY"              # owner got up while nagging, waiting for return


class SitJudge:
    def __init__(self, unit=UNIT):
        self.stage_times = [t * unit // UNIT for t in STAGE_TIMES]
        self.wait_time = WAIT_TIME * unit // UNIT
        self.reset()

    def reset(self):
        self.state = IDLE
        self.sit_start = None
        self.last_seen = None
        self.stage = 0
        self.paused = 0          # seconds spent waiting (not counted as sitting)
        self.wait_used = False
        self.wait_start = None
        self.hand_start = None
        self.hand_ignored = False

    def sit_time(self, now):
        if self.sit_start is None:
            return 0
        t = now - self.sit_start - self.paused
        if self.state == WAITING:
            t -= now - self.wait_start
        return t

    def _start_sitting(self, now, events):
        self.reset()
        self.state = SITTING
        self.sit_start = now
        self.last_seen = now
        events.append("sit_start")

    def _hand(self, hand_near, now):
        # True once when the hand has been held for HAND_HOLD seconds
        if not hand_near:
            self.hand_start = None
            self.hand_ignored = False
            return False
        if self.hand_start is None:
            self.hand_start = now
        return now - self.hand_start >= HAND_HOLD

    def update(self, face_seen, hand_near, now):
        events = []

        # ---- nobody yet / came back ----
        if self.state == IDLE:
            if face_seen:
                self._start_sitting(now, events)
            return events

        if self.state == AWAY:
            if face_seen:
                events.append("greet")              # FR-005
                self._start_sitting(now, events)
            return events

        # ---- waiting (hand) ----
        # The dog lies down while waiting, so the camera cannot see the face.
        # Do not judge "got up" while waiting.
        if self.state == WAITING:
            if now - self.wait_start >= self.wait_time:
                self.paused += now - self.wait_start
                self.wait_start = None
                self.last_seen = now
                self.state = NAGGING
                events.append("wait_end")
            return events

        # ---- owner is (or was just) at the desk ----
        if face_seen:
            self.last_seen = now
        elif now - self.last_seen >= AWAY_RESET:
            if self.state == SITTING:
                events.append("got_up_quiet")       # FR-006: no reaction
                self.reset()
            else:
                events.append("stretch_together")   # FR-004
                self.reset()
                self.state = AWAY
            return events

        # ---- hand only while nagging (sulking is nagging too) ----
        if self.state in (NAGGING, SULKING) and self._hand(hand_near, now):
            if not self.wait_used:
                self.wait_used = True
                self.state = WAITING
                self.wait_start = now
                self.hand_start = None
                events.append("wait_start")         # FR-003
                return events
            if not self.hand_ignored:
                self.hand_ignored = True
                events.append("hand_ignored")       # second time: keep nagging

        # ---- stages (only when the owner is actually there) ----
        if face_seen and self.stage < len(self.stage_times):
            if self.sit_time(now) >= self.stage_times[self.stage]:
                events.append("stage%d_%s" % (self.stage + 1, STAGE_NAMES[self.stage]))
                self.stage += 1
                self.state = SULKING if self.stage == len(self.stage_times) else NAGGING

        return events


# ---------------- hardware ----------------
# read_hand() already needs HAND_HITS readings in HAND_WINDOW_MS, so no extra hold time here.
# (sit_logic.py keeps HAND_HOLD = 2 for the PC test with a simple hand on/off)
HAND_HOLD = 0

mechdog = MechDog()
cam = Hiwonder_IIC.IIC(SLOT_TO_IIC[CAM_SLOT])
sonar = Hiwonder_IIC.I2CSonar(Hiwonder_IIC.IIC(1))   # built-in ultrasonic
time.sleep(2)
mechdog.set_default_pose(duration = 1500)   # slow first stand at power on
time.sleep(2)

cam_error_shown = False
hand_hits = []


def read_face():
    # True if a face is seen
    global cam_error_shown
    try:
        rec = cam.readfrom_mem(ESP32CAM_ADDR, ESP32CAM_FACE, 4)
    except Exception as e:
        if not cam_error_shown:
            print("camera read error:", e)
            cam_error_shown = True
        return False
    if len(rec) != 4:
        return False
    x, y, w, h = struct.unpack('<BBBB', rec)
    return w > 0


def read_hand():
    # Hand = HAND_HITS real readings closer than HAND_CM within HAND_WINDOW_MS.
    # A fail (6553.5) is NOT a hand: the sonar fails even with nobody there (11/23).
    # Near readings come and go, so count them in a time window (Yuna 11/24:
    # no hand 30 tries -> 0 near readings, hand 10 cm -> 19 in a row).
    global body_at
    try:
        d = sonar.getDistance()
    except Exception:
        d = 0
    t = time.ticks_ms()
    if BODY_MIN_CM <= d <= BODY_MAX_CM:
        body_at = t                  # a body in front (used by body_near, USE_BODY)
    if 0 < d < HAND_CM:
        hand_hits.append(t)
    while hand_hits and time.ticks_diff(t, hand_hits[0]) > HAND_WINDOW_MS:
        hand_hits.pop(0)
    return len(hand_hits) >= HAND_HITS


body_at = None


def body_near():
    # True if read_hand() saw something BODY_MIN_CM..BODY_MAX_CM within BODY_HOLD_MS
    return body_at is not None and time.ticks_diff(time.ticks_ms(), body_at) <= BODY_HOLD_MS


def do_action(name, wait):
    # built-in Hiwonder action
    mechdog.set_default_pose(duration = 500)
    time.sleep(1)
    mechdog.action_run(name)
    time.sleep(wait)


# ---------------- Yuna's sound, face, motions ----------------
# Needs dog_faces.py, sound_face.py (06_dev/sound) and dog_moves.py,
# motion.py (06_dev/motion) on the MechDog. Missing -> built-in actions only.
try:
    import sound_face
    from sound_face import react
    if SOUND_VOLUME:
        sound_face.VOLUME = SOUND_VOLUME
        for _n in sound_face.VOLUME_BY_SOUND:
            sound_face.VOLUME_BY_SOUND[_n] = SOUND_VOLUME
except Exception as e:
    react = None
    print("no sound_face: no sound/face", e)

try:
    from motion import play, setup, wait_steady, play_safe
    setup(mechdog)                 # share the same MechDog object (do not make two)
except Exception as e:
    play = None
    print("no motion: built-in actions only", e)

PAW_TILT = 18   # put the paw down if the body tilts more than this (degrees, Yuna 11/20)

# judge event -> scene name in sound_face.py (None = no sound/face change)
SCENE_FOR_EVENT = {
    "sit_start": "wait",
    "stage1_look": "look",
    "stage2_play_pose": "play_pose",
    "stage3_come_and_paw": "come_and_paw",
    "stage4_sulk": "sulk",
    "wait_start": "hand",
    "wait_end": "look",            # nag again (Yuna, motion README 11/19)
    "hand_ignored": None,
    "stretch_together": "stretch",
    "greet": "welcome",
    "got_up_quiet": "wait",
}

# Yuna's motion if motion.py is there, else this built-in action
FALLBACK = {
    "stand": ("nodding_motion", 2),
    "down": ("go_prone", 2),
    "playbow": ("stretch_oneself", 5),
    "stomp": None,
    "welcome": ("handshake", 4),
}


# scene -> voice file on the TF card, played after the dog sound (VOICE = True)
# Team timetable 12/2 (one voice per scene): 8 "it's 25 min", 9 "30 min, stand up together?",
# 10 "32 min, hand if you need more time", 11 "you never got up", 12 "I will wait 15 more min",
# 13 "well done, stretch together", 14 "welcome back", 15 "I'm hungry, charge me"
VOICE_FOR_SCENE = {"look": 8, "play_pose": 9, "come_and_paw": 10, "sulk": 11,
                   "hand": 12, "stretch": 13, "welcome": 14, "battery": 15}
NO_VOICE_EVENTS = ("wait_end",)   # nag again after waiting: same face/sound, but not "it's 25 min" again


def show_scene(scene, voice=True):
    # sound + face first, then the voice, then the motion
    if react is None or scene is None:
        return
    try:
        react(scene)
        n = VOICE_FOR_SCENE.get(scene)
        if VOICE and voice and n:
            time.sleep(VOICE_GAP)
            sound_face.say(n)
    except Exception as e:
        print("sound/face error:", e)   # keep nagging even if MP3/dot fails


def move(name, times=1):
    if play is not None:
        try:
            play(name, times)
            return
        except Exception as e:
            print("motion error:", e)
    fb = FALLBACK.get(name)
    if fb is not None:
        do_action(fb[0], fb[1])


def bark():
    if react is None:
        return
    try:
        sound_face.say(2)
    except Exception as e:
        print("sound error:", e)


def paw_twice():
    # Yuna's paw (11/20): wait until steady, one front paw up twice, bark between.
    # The paw goes down if the body tilts more than PAW_TILT.
    if play is not None:
        try:
            wait_steady()
            play_safe("paw_a", PAW_TILT)
            if not VOICE:
                bark()             # with VOICE the bark cut voice 0010 in the middle (Yuna 12/2): the scene already barked
            play_safe("paw_a", PAW_TILT)
            return
        except Exception as e:
            print("motion error:", e)
    do_action("handshake", 4)      # built-in paw if Yuna's files are missing


def rest():
    # pose while counting / waiting for the owner
    if REST_POSE == "down":
        move("down")
    else:
        mechdog.set_default_pose(duration = 500)
        time.sleep(1)


def on_event(ev):
    print(ev)
    show_scene(SCENE_FOR_EVENT.get(ev), voice=ev not in NO_VOICE_EVENTS)
    if ev == "stage1_look":            # 25 min: stand still and look
        move("stand")
    elif ev == "stage2_play_pose":     # 30 min: play pose + stomp
        move("playbow")
        move("stomp", 2)
        move("stand")                  # stand up again: in the bow pose the camera looks down (11/20)
    elif ev == "stage3_come_and_paw":  # 32 min: walk (WALK_S) + one paw twice (Yuna)
        if WALK_S > 0:
            mechdog.set_default_pose(duration = 500)
            time.sleep(1)
            mechdog.move(80, 0)
            time.sleep(WALK_S)
            mechdog.move(0, 0)
        paw_twice()
        move("stand")                  # stand up again: after the paw the camera lost the face 2 of 2 (12/1)
    elif ev == "stage4_sulk":          # still ignored
        move("down")
    elif ev == "wait_start":           # hand -> lie down and wait
        move("down")
    elif ev == "wait_end":             # nag again
        move("stand")
    elif ev == "stretch_together":     # owner got up: stretch (built-in)
        do_action("stretch_oneself", 5)
    elif ev == "greet":                # owner came back: wiggle -> lie down
        move("welcome")
    elif ev == "got_up_quiet":         # left before nagging: no reaction
        rest()


def check_battery(now):
    # time based: LOW_BATTERY_MIN minutes after power on -> battery scene once
    global battery_warned
    if not LOW_BATTERY_MIN or battery_warned:
        return
    if now - power_on_at >= LOW_BATTERY_MIN * 60:
        battery_warned = True
        print("battery low: %d min after power on" % LOW_BATTERY_MIN)
        show_scene("battery")      # whine + tired face
        move("down")


# ---------------- main loop ----------------
judge = SitJudge(unit = UNIT)
last_seen_print = None
battery_warned = False
power_on_at = time.time()
last_battery = 0
battery_demo_at = 0
print("sit_dog start", "DEMO" if DEMO else "UNIT=%d" % UNIT)
try:
    Hiwonder.Buzzer().playTone(1500, 300, True)   # start beep
except Exception:
    pass
show_scene("wait")                 # basic face
rest()

while True:
    now = time.time()
    face = read_face()
    hand = read_hand()
    # USE_BODY: no face, but someone already sits and the ultrasonic sees a body -> still there
    if USE_BODY and not face and judge.state in (SITTING, NAGGING, SULKING) and body_near():
        face = True

    if face != last_seen_print:
        print("face" if face else "no face", " state =", judge.state, " sit =", int(judge.sit_time(now)))
        last_seen_print = face

    # DEMO: after greet only wait for the battery scene. Without this, stage 1 (8 s) came
    # at the same time as the battery scene (8 s after greet) and "it's 25 min" played again (12/2)
    events = [] if battery_demo_at else judge.update(face, hand, now)
    for ev in events:
        on_event(ev)
        if DEMO and BATTERY_DEMO_S and ev == "greet":
            battery_demo_at = time.time() + BATTERY_DEMO_S
    # While the dog moves (the paw takes about 20 s) the camera can not watch the owner.
    # Do not count that time as "face not seen": start the AWAY_RESET count again after the motion.
    # Without this, one miss right after the paw = "got up" at once (12/2, 1 of 3 demo runs)
    if events and judge.state in (SITTING, NAGGING, SULKING) and judge.last_seen is not None:
        judge.last_seen = max(judge.last_seen, time.time())

    if battery_demo_at and time.time() >= battery_demo_at:
        battery_demo_at = 0
        print("battery low (demo)")
        show_scene("battery")          # whine + tired face (demo of the battery scene)
        move("down")
        print("demo end")              # turn the power off and on to start again
        break

    if now - last_battery >= 10:
        last_battery = now
        check_battery(now)

    time.sleep(0.2)
