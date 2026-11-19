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
