# PC simulation of sit_logic.py with a fake camera and fake ultrasonic hand.
# Run:  python -B sim_pc.py
# Each scenario is a list of (seconds, face_seen, hand_near) and the events we expect.
# It prints PASS / FAIL for each scenario, and checks that sit_dog.py has the same judge code.

import re
import sit_logic
from sit_logic import SitJudge

M = 60    # seconds per minute
F, A = True, False   # face / away
H, N = True, False   # hand / no hand
results = []


def run(title, plan, expect, step):
    judge = SitJudge(unit=sit_logic.UNIT)
    now = 0
    got = []
    lines = []
    for seconds, face, hand in plan:
        for _ in range(int(seconds // step)):
            now += step
            for ev in judge.update(face, hand, now):
                got.append(ev)
                who = ("face" if face else "away") + ("+hand" if hand else "")
                lines.append("  %3d:%02d  %-9s  %-20s -> %s" % (now // M, now % M, who, ev, judge.state))
    ok = got == expect
    results.append(ok)
    print("=" * 64)
    print(("PASS  " if ok else "FAIL  ") + title)
    for line in lines:
        print(line)
    if not ok:
        print("  expected:", expect)
        print("  got:     ", got)


def same_judge_in_sit_dog():
    # sit_dog.py keeps a copy of the judge (the editor uploads one file). Both must match.
    a = open("sit_logic.py", encoding="utf-8").read()
    b = open("sit_dog.py", encoding="utf-8").read()
    ca = a[a.index("class SitJudge"):].strip()
    cb = b[b.index("class SitJudge"):b.index("# ---------------- hardware")].strip()
    demo_b = re.search(r"if DEMO:\s+STAGE_TIMES = (\[[^\]]*\])\s+WAIT_TIME = (\d+)\s+AWAY_RESET = (\d+)", b)
    demo_same = demo_b is not None and (
        eval(demo_b.group(1)) == sit_logic.DEMO_STAGE_TIMES
        and int(demo_b.group(2)) == sit_logic.DEMO_WAIT_TIME
        and int(demo_b.group(3)) == sit_logic.DEMO_AWAY_RESET)
    ok = ca == cb and demo_same
    results.append(ok)
    print("=" * 64)
    print(("PASS  " if ok else "FAIL  ") + "sit_dog.py has the same judge code and demo times")
    if ca != cb:
        print("  class SitJudge differs -> copy sit_logic.py into sit_dog.py")
    if not demo_same:
        print("  DEMO times differ between sit_logic.py and sit_dog.py")


# ---------------- real times (UNIT = 60, checked every 5 s) ----------------
S = 5
run("R1. sit 50 min -> all stages, sulk", [(50 * M, F, N)],
    ["sit_start", "stage1_look", "stage2_play_pose", "stage3_come_and_paw", "stage4_sulk"], S)
run("R2. look away 20 sec -> ignored (time keeps counting)", [(10 * M, F, N), (20, A, N), (20 * M, F, N)],
    ["sit_start", "stage1_look", "stage2_play_pose"], S)
run("R3. leave before nagging -> quiet reset, start again", [(10 * M, F, N), (2 * M, A, N), (5 * M, F, N)],
    ["sit_start", "got_up_quiet", "sit_start"], S)
run("R4. leave while nagging -> stretch together, come back -> greet",
    [(26 * M, F, N), (2 * M, A, N), (5 * M, F, N)],
    ["sit_start", "stage1_look", "stretch_together", "greet", "sit_start"], S)
run("R5. hand at stage 2 -> wait 15 min, nag again, 2nd hand ignored",
    [(31 * M, F, N), (10, F, H), (15 * M, A, N), (5 * M, F, N), (10, F, H), (5 * M, F, N)],
    ["sit_start", "stage1_look", "stage2_play_pose", "wait_start", "wait_end",
     "stage3_come_and_paw", "hand_ignored"], S)
run("R6. hand before nagging -> nothing", [(10 * M, F, N), (10, F, H), (16 * M, F, N)],
    ["sit_start", "stage1_look"], S)
run("R7. empty desk", [(40 * M, A, N)], [], S)

# ---------------- demo times (DEMO = True in sit_dog.py, checked every 1 s) ----------------
sit_logic.use_demo()
D = 1
run("D1. demo scenes 1-6: nag, hand after paw, wait, 2nd hand, leave, come back",
    [(24, F, N), (3, F, H), (21, A, N), (3, F, N), (3, F, H), (20, A, N), (3, F, N)],   # timetable 12/2
    ["sit_start", "stage1_look", "stage2_play_pose", "stage3_come_and_paw", "wait_start", "wait_end",
     "hand_ignored", "stretch_together", "greet", "sit_start"], D)
run("D2. camera misses the face 8 s at a time while nagging -> no stretch (11/20 real test)",
    [(12, F, N), (8, A, N), (2, F, N), (8, A, N), (2, F, N), (8, A, N), (2, F, N),
     (8, A, N), (2, F, N), (8, A, N), (2, F, N)],   # 62 s: sulk is at 60 s (timetable 12/2)
    ["sit_start", "stage1_look", "stage2_play_pose", "stage3_come_and_paw", "stage4_sulk"], D)
run("D3. hand early, right after stage 1 -> wait first, other stages after (11/23 real test)",
    [(9, F, N), (3, F, H), (21, A, N), (14, F, N)],   # timetable 12/2
    ["sit_start", "stage1_look", "wait_start", "wait_end", "stage2_play_pose", "stage3_come_and_paw"], D)
run("D4. leave before nagging -> quiet", [(5, F, N), (16, A, N)],
    ["sit_start", "got_up_quiet"], D)

same_judge_in_sit_dog()
print("=" * 64)
print("%d / %d PASS" % (sum(results), len(results)))
