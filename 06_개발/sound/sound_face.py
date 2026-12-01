import time
import Hiwonder
import Hiwonder_IIC
from dog_faces import FACES

# MP3 module: body slot 2 = IIC(1), dot matrix: body slot 3
BRIGHTNESS = 1
VOLUME = 90
VOLUME_BY_SOUND = {1: 90, 2: 90, 3: 90, 4: 90, 5: 90, 6: 90, 7: 90, 25: 90}

# sounds: 1 happy bark, 2 bark x3 + x2, 3 welcome bark, 4 sulk whine, 5 yawn, 6 short pant, 7 puppy whine, 25 tired groan
# scene: (sound, face), None = no sound
SCENES = {
"wait": (None, "basic"),
"look": (7, "stare"),
"play_pose": (1, "pitiful"),
"come_and_paw": (2, "bark"),
"sulk": (4, "sad"),
"hand": (6, "closed"),
"stretch": (5, "squeeze"),
"welcome": (3, "smile"),
"battery": (25, "tired"),
}

i2c1 = Hiwonder_IIC.IIC(1)
mp3 = Hiwonder_IIC.MP3(i2c1)
tm = Hiwonder.Digitaltube()
tm.setBrightness(BRIGHTNESS)


def to_bitmap(rows):
    # one number = one column, right column first
    # 0x80 = top dot, 0x01 = bottom dot
    buf = [0] * 16
    for x in range(16):
        col = 0
        for y in range(8):
            if rows[y][x] == "#":
                col |= 0x80 >> y
        buf[15 - x] = col
    return buf


BITMAPS = {}
for _name in FACES:
    BITMAPS[_name] = to_bitmap(FACES[_name])


def say(n):
    # play() alone makes no sound, volume() must follow
    mp3.play(n)
    mp3.volume(VOLUME_BY_SOUND.get(n, VOLUME))


def face(name):
    tm.drawBitMap(BITMAPS[name])


def face_off():
    tm.clear()


def react(scene):
    sound, face_name = SCENES[scene]
    face(face_name)
    if sound is not None:
        say(sound)


if __name__ == "__main__":
    for scene in SCENES:
        print(scene)
        react(scene)
        time.sleep(5)
    mp3.pause()
    face("basic")
    print("done")
