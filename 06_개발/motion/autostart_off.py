# put the original main.py back (app control works again)
import os

if "main_backup.py" in os.listdir():
    f = open("main_backup.py")
    old = f.read()
    f.close()
    f = open("main.py", "w")
    f.write(old)
    f.close()
    print("main.py restored from main_backup.py", len(old))
else:
    print("no main_backup.py, main.py not changed")
