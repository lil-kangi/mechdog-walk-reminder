import time
import struct
import Hiwonder_IIC
from HW_MechDog import MechDog

# ESP32-S3 vision module (plugged into IIC port 1)
ESP32CAM_ADDR = 0x52
ESP32CAM_FACE = 0x01

mechdog = MechDog()
iic1 = Hiwonder_IIC.IIC(1)
time.sleep(2)

def read_face():
    # returns (x, y, w, h) or None
    try:
        rec = iic1.readfrom_mem(ESP32CAM_ADDR, ESP32CAM_FACE, 4)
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
