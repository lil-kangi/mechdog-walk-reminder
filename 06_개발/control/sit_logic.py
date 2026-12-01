# Sitting judge logic (no hardware here).
# Works on both MechDog (MicroPython) and PC (Python).
# Follows the state flow in the requirements doc (01_plan, FR-001 to FR-008)
#
#   IDLE --face--> SITTING --25/30/32--> NAGGING --hand 2s (once)--> WAITING 15 --> NAGGING
#                                          |  `-- keep ignoring --> SULKING
#                                          `-- face gone 30s --> STRETCH (together) --face--> GREET --> SITTING
#   SITTING --face gone 30s (before nagging)--> IDLE (no reaction, FR-006)
#
# update(face_seen, hand_near, now) returns a list of event strings.

# 1 = test (seconds), 60 = real (minutes)
UNIT = 60

AWAY_RESET = 30          # face not seen this long -> owner got up (always seconds)
HAND_HOLD = 2            # hand in front of the ultrasonic this long -> "wait" (seconds)
STAGE_TIMES = [25 * UNIT, 30 * UNIT, 32 * UNIT, 45 * UNIT]
STAGE_NAMES = ["look", "play_pose", "come_and_paw", "sulk"]
WAIT_TIME = 15 * UNIT

# Demo mode times in seconds. Same numbers as the DEMO block in sit_dog.py.
DEMO_STAGE_TIMES = [10, 25, 40, 80]   # 15 s between nag stages so each scene plays out; sulk 80 s leaves about 20 s after the paw for the hand
DEMO_WAIT_TIME = 10
DEMO_AWAY_RESET = 15


def use_demo():
    # switch this module to demo times (used by sim_pc.py; sit_dog.py has DEMO = True)
    global STAGE_TIMES, WAIT_TIME, AWAY_RESET, UNIT
    UNIT = 1
    STAGE_TIMES = list(DEMO_STAGE_TIMES)
    WAIT_TIME = DEMO_WAIT_TIME
    AWAY_RESET = DEMO_AWAY_RESET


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
