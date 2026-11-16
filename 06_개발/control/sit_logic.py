# Sitting judge logic (no hardware here).
# Works on both MechDog (MicroPython) and PC (Python).
#
# Rules
# - start counting when a face is seen
# - short absence is ignored (face detection can flicker)
# - absent longer than AWAY_RESET -> owner got up -> reset to 0
# - stage goes up at STAGE_TIMES

# 1 = test (seconds), 60 = real (minutes)
UNIT = 60

# got up: face not seen for more than 30 seconds (always seconds)
AWAY_RESET = 30
STAGE_TIMES = [25 * UNIT, 30 * UNIT, 32 * UNIT, 45 * UNIT]
STAGE_NAMES = ["look", "play_pose", "come_and_paw", "sulk"]


class SitJudge:
    def __init__(self, away_reset=AWAY_RESET, stage_times=STAGE_TIMES):
        self.away_reset = away_reset
        self.stage_times = stage_times
        self.reset()

    def reset(self):
        self.sit_start = None   # time when sitting started
        self.last_seen = None   # time when face was seen last
        self.stage = 0          # 0 = no nagging yet

    def sit_time(self, now):
        if self.sit_start is None:
            return 0
        return now - self.sit_start

    def update(self, face_seen, now):
        # call this often. returns a list of events (strings)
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
