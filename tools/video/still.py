"""Keeps the tutor's mouth still whenever he says nothing.
The lip sync redraws the mouth on every picture, and during silences it lets it wander a little: the lips move with no sound.
Every picture of the assembled video sits on a known picture of the body video, so for each of those poses the usual closed mouth is worked out
(the middle value over all the silent pictures on that pose) and put back on the silent pictures, fading in and out over two pictures around speech.

Usage: python3 tools/video/still.py   (run where all.mp3, cuts.json and synced.mp4 are; writes fixed.mp4, same pictures, no sound)"""
import cv2, numpy as np, json, subprocess, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from assemble import body, BLINK, F, FPS
Y0, Y1, X0, X1 = 225, 335, 205, 340            # the lower face, with a margin: the only part the lip sync changes
QUIET, NEAR, FAR = 120, 1, 3                   # loudness under which he is silent; pictures from speech where the fix starts, and where it is full
cuts = json.load(open('cuts.json'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'all.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
au = np.frombuffer(raw, np.int16).astype(np.float32); step = 16000 // FPS
cap = cv2.VideoCapture('synced.mp4'); N = int(cap.get(7)); W, H = int(cap.get(3)), int(cap.get(4))
loud = np.array([np.sqrt((au[i * step:(i + 1) * step] ** 2).mean()) if len(au[i * step:(i + 1) * step]) else 0 for i in range(N)])
talk = np.where(loud > QUIET)[0]
dist = np.array([np.abs(talk - i).min() for i in range(N)])                 # pictures to the nearest spoken one
pose = np.full(N, F)
for k, (t, L, f0, n) in cuts.items():
    for q in range(n):
        if f0 + q < N: pose[f0 + q] = F if k in ('blink', 'tail') else body(min(q, n - 1 - q))
box = np.zeros((N, Y1 - Y0, X1 - X0, 3), np.uint8)
for i in range(N):
    ok, f = cap.read(); box[i] = f[Y0:Y1, X0:X1]
calm = {p: np.median(box[(pose == p) & (dist >= 6)], 0) for p in set(pose)}
print({int(p): int(((pose == p) & (dist >= 6)).sum()) for p in calm})
m = np.zeros((Y1 - Y0, X1 - X0), np.float32); m[14:-14, 14:-14] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]   # soft edge
cap = cv2.VideoCapture('synced.mp4')
w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', 'fixed.mp4'], stdin=subprocess.PIPE)
for i in range(N):
    ok, f = cap.read(); a = float(np.clip((dist[i] - NEAR) / (FAR - NEAR), 0, 1))
    if a > 0: f[Y0:Y1, X0:X1] = (f[Y0:Y1, X0:X1] * (1 - a * m) + calm[pose[i]] * (a * m)).astype(np.uint8)
    w.stdin.write(f.tobytes())
w.stdin.close(); w.wait(); print(N, 'pictures,', int((dist >= FAR).sum()), 'fully stilled')
