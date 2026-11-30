# pitch.py IN.wav OUT.wav PITCH STRETCH
# pitch up by PITCH, final length = original * STRETCH (OLA time stretch, then resample)
import sys, wave, array, math, audioop, warnings
warnings.filterwarnings("ignore")
src, dst, P, S = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
w = wave.open(src); n = w.getnframes(); raw = w.readframes(n); w.close()
x = array.array("h", raw)
# trim silence
th = 300
s = 0
while s < len(x) and abs(x[s]) < th: s += 1
e = len(x) - 1
while e > s and abs(x[e]) < th: e -= 1
x = x[max(0, s - 480): min(len(x), e + 2400)]
# OLA stretch by P*S
R = P * S
if S <= 0:          # no OLA (no echo): only resample, so it also gets P times faster
    R = 1.0
N = 1920            # 40 ms window at 48 kHz
Ha = N // 4         # analysis hop
Hs = int(Ha * R)    # synthesis hop
win = [0.5 - 0.5 * math.cos(2 * math.pi * i / N) for i in range(N)]
frames = max(1, (len(x) - N) // Ha)
out_len = frames * Hs + N
y = [0.0] * out_len
wsum = [0.0] * out_len
for f in range(frames):
    a = f * Ha; b = f * Hs
    for i in range(N):
        y[b + i] += x[a + i] * win[i]
        wsum[b + i] += win[i]
ys = array.array("h", [max(-32767, min(32767, int(y[i] / wsum[i]))) if wsum[i] > 1e-3 else 0 for i in range(out_len)])
if S <= 0:
    ys = x
# resample: play P times faster -> pitch up
z, _ = audioop.ratecv(ys.tobytes(), 2, 1, int(48000 * P), 48000, None)
peak = max(1, audioop.max(z, 2))
z = audioop.mul(z, 2, min(3.0, 26000.0 / peak))
z = audioop.tostereo(z, 2, 1, 1)
o = wave.open(dst, "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(48000); o.writeframes(z); o.close()
print(dst.split("\\")[-1], "%.2f s" % (len(z) / 4 / 48000))
