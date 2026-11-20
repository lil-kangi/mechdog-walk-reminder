import time
from dog_moves import MOVES

# play our own motions with set_servo
# use: from motion import play
#      play("welcome") / play("stomp", 2)

_dog = None


def setup(mechdog):
    # main code can give its MechDog object (do not make two)
    global _dog
    _dog = mechdog


def _get_dog():
    global _dog
    if _dog is None:
        from HW_MechDog import MechDog
        _dog = MechDog()
        time.sleep(1)
    return _dog


def pose(values, ms):
    dog = _get_dog()
    for i in range(8):
        dog.set_servo(i + 1, values[i], ms)
    time.sleep(ms / 1000 + 0.05)


def play(name, times=1):
    for _ in range(times):
        for ms, values in MOVES[name]:
            pose(values, ms)


# ---- tilt sensor (IMU) safety ----
_imu = None


def angles():
    # (roll, pitch) in degrees, None if the sensor fails
    global _imu
    try:
        if _imu is None:
            import Hiwonder_IIC
            _imu = Hiwonder_IIC.MPU()
        a = _imu.read_angle()
        return a[0], a[1]
    except Exception:
        return None


def wait_steady(max_s=3):
    # wait until the body stops shaking (e.g. after walking)
    last = angles()
    if last is None:
        time.sleep(1.5)
        return
    calm = 0
    t_end = time.time() + max_s
    while time.time() < t_end:
        time.sleep(0.1)
        a = angles()
        if a is None:
            return
        if abs(a[0] - last[0]) < 1 and abs(a[1] - last[1]) < 1:
            calm += 1
            if calm >= 5:
                return
        else:
            calm = 0
        last = a


def play_safe(name, limit=99):
    # like play(), but puts the paw down if the body tilts more than limit degrees
    # returns the biggest tilt seen
    from dog_moves import STAND
    dog = _get_dog()
    base = angles()
    worst = 0
    for ms, values in MOVES[name]:
        for i in range(8):
            dog.set_servo(i + 1, values[i], ms)
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < ms + 50:
            a = angles()
            if base is not None and a is not None:
                tilt = max(abs(a[0] - base[0]), abs(a[1] - base[1]))
                worst = max(worst, tilt)
                if tilt > limit:
                    print("tilt", int(tilt), "-> paw down")
                    pose(STAND, 400)
                    return worst
            time.sleep(0.03)
    return worst

if __name__ == "__main__":
    print("playbow + stomp x2")
    play("playbow")
    play("stomp", 2)
    time.sleep(1)
    print("welcome")
    play("welcome")
    time.sleep(1)
    play("stand")
    print("done")
