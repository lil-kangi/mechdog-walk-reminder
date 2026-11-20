# make sit_dog.py start by itself when the MechDog is turned on
# keeps the original main.py as main_backup.py (only the first time)
import os

files = os.listdir()
if "main_backup.py" not in files:
    f = open("main.py")
    old = f.read()
    f.close()
    f = open("main_backup.py", "w")
    f.write(old)
    f.close()
    print("backup saved: main_backup.py", len(old))
else:
    print("backup already there: main_backup.py")

f = open("main.py", "w")
f.write("import sit_dog\n")
f.close()
print("main.py -> import sit_dog (turn the power off and on to start)")
