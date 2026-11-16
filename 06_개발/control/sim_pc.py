# PC simulation of sit_logic.py with a fake camera.
# Run:  python sim_pc.py
# Each scenario is a list of (seconds, face_seen). Checked every 5 seconds.

from sit_logic import SitJudge

M = 60    # seconds per minute
STEP = 5  # check every 5 seconds


def run(title, plan):
    print("=" * 50)
    print(title)
    judge = SitJudge()
    now = 0
    for seconds, face in plan:
        for _ in range(seconds // STEP):
            now += STEP
            for ev in judge.update(face, now):
                print("  %2d:%02d  %-4s  %s" % (now // M, now % M, "face" if face else "away", ev))
    print("  end: sit_time = %d min, stage = %d" % (judge.sit_time(now) // M, judge.stage))


# 1) sits for 50 min without moving -> all stages
run("1. sit 50 min", [(50 * M, True)])

# 2) looks away for 20 sec at 10 min -> ignored (under 30 sec)
run("2. away 20 sec is ignored", [(10 * M, True), (20, False), (20 * M, True)])

# 3) away for 40 sec at 10 min -> got up -> reset
run("3. away 40 sec -> got up", [(10 * M, True), (40, False), (5 * M, True)])

# 4) gets up after stage 1 (26 min) -> reset, starts again
run("4. got up after stage 1 -> reset", [(26 * M, True), (2 * M, False), (10 * M, True)])

# 5) nobody there at all -> nothing happens
run("5. empty desk", [(40 * M, False)])
