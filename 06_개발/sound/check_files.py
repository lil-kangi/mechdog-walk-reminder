# check that files on the board are not broken after Download
# counts letters without line breaks (the editor changes line breaks)
# numbers from the PC copy, change them when the files change
EXPECT = {"dog_faces.py": 1620, "sound_face.py": 1591}

for name in EXPECT:
    try:
        f = open(name)
        text = f.read()
        f.close()
        n = len(text) - text.count("\r") - text.count("\n")
    except Exception:
        n = -1
    if n == EXPECT[name]:
        print(name, n, "OK")
    else:
        print(name, n, "BROKEN, expected", EXPECT[name], "-> Download again")
