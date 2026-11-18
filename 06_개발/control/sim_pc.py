# PC simulation of sit_logic.py with a fake camera and fake ultrasonic hand.
# Run:  python -B sim_pc.py
# Each scenario is a list of (seconds, face_seen, hand_near). Checked every 5 seconds.

from sit_logic import SitJudge

M = 60    # seconds per minute
STEP = 5  # check every 5 seconds


def run(title, plan):
    print("=" * 60)
    print(title)
    judge = SitJudge()
    now = 0
    for seconds, face, hand in plan:
        for _ in range(seconds // STEP):
            now += STEP
            for ev in judge.update(face, hand, now):
                who = "face" if face else "away"
                if hand:
                    who += "+hand"
                print("  %2d:%02d  %-9s  %-16s -> %s" % (now // M, now % M, who, ev, judge.state))
    print("  end: state %s, sit_time %d min, stage %d" % (judge.state, judge.sit_time(now) // M, judge.stage))


F, A = True, False   # face / away
H, N = True, False   # hand / no hand

run("1. sit 50 min -> all stages, sulk", [(50 * M, F, N)])
run("2. look away 20 sec -> ignored", [(10 * M, F, N), (20, A, N), (20 * M, F, N)])
run("3. leave before nagging -> quiet reset, start again", [(10 * M, F, N), (2 * M, A, N), (5 * M, F, N)])
run("4. leave while nagging -> stretch together, come back -> greet",
    [(26 * M, F, N), (2 * M, A, N), (5 * M, F, N)])
run("5. hand at stage 2 -> wait 15 min (dog lies down, no face), then nag again; 2nd hand ignored",
    [(31 * M, F, N), (10, F, H), (15 * M, A, N), (5 * M, F, N), (10, F, H), (5 * M, F, N)])
run("6. hand before nagging -> nothing (hand only while nagging)", [(10 * M, F, N), (10, F, H), (16 * M, F, N)])
run("7. empty desk", [(40 * M, A, N)])
