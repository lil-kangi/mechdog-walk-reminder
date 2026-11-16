import time
import struct
import Hiwonder_IIC
from HW_MechDog import MechDog

# ESP32-S3 vision module
# body slot 1 = IIC(2), body slot 2 = IIC(1). Camera is in slot 1.
CAM_IIC = 2
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01

mechdog = MechDog()
cam_iic = Hiwonder_IIC.IIC(CAM_IIC)
time.sleep(2)

def read_face():
    # returns (x, y, w, h) or None
    try:
        rec = cam_iic.readfrom_mem(ESP32CAM_ADDR, ESP32CAM_FACE, 4)
    except Exception as e:
        print("read error:", e)
        return None
    if len(rec) != 4:
        return None
    x, y, w, h = struct.unpack('<BBBB', rec)
    if w > 0:
        return (x, y, w, h)
    return None

print("face test start")
last = None

while True:
    face = read_face()
    seen = face is not None

    if seen != last:
        if seen:
            print("FACE   x,y,w,h =", face)
        else:
            print("no face")
        last = seen

    time.sleep(0.2)
