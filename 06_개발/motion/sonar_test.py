import time
import Hiwonder_IIC
from sound_face import say

# sonar test while sitting in front of the dog, like the demo
# a sound plays at the start of each step
sonar = Hiwonder_IIC.I2CSonar(Hiwonder_IIC.IIC(1))
time.sleep(1)

STEPS = [
    ("1 sit in front, no hand", 7),
    ("2 hand at 20 cm", 7),
    ("3 hand at 10 cm", 7),
    ("4 hand at 5 cm", 7),
    ("5 nobody in front (move away)", 7),
]

for name, n in STEPS:
    say(7)                      # sniff sound = next step
    print("---", name, "---")
    time.sleep(2)               # time to move
    vals = []
    fail = 0
    for i in range(n * 3):
        try:
            d = sonar.getDistance()
        except Exception:
            d = -1
        if d > 6000 or d < 0:
            fail += 1
        else:
            vals.append(d)
        time.sleep(0.3)
    if vals:
        print(name, "ok", len(vals), "min", min(vals), "max", max(vals), "fail", fail)
    else:
        print(name, "ok 0  fail", fail)

print("done")
