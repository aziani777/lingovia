"""Gives the tutor a slight smile on some praise lines, so that he does not raise his thumb every time.
The corners of his mouth go up and a little outwards, his cheeks lift a little: a gentle bend of the picture, nothing drawn.
It follows the small movements of his head (measured on the body video), comes in over the first pictures of the clip and goes over the last ones,
so the clip still starts and ends on the resting face.

Usage: python3 tools/video/smile.py BODY.mp4   (run where cuts.json, poses.json and fixed.mp4 are; changes fixed.mp4 for the clips in assemble.SMILES)"""
import cv2, numpy as np, json, subprocess, sys, os
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from assemble import SMILES, FPS
from still import moves, CY, CX
CORNERS = ((248, 260, -1), (300, 260, 1))      # the corners of his mouth on picture F (x, y, which side)
STRENGTH, RAMP = 4.0, 8                        # pixels the corners rise; pictures to come in and to go

def bend(img, s, T):
    H, W = img.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); dx = np.zeros((H, W), np.float32); dy = np.zeros((H, W), np.float32)
    for cx, cy, side in CORNERS:
        x, y = T @ np.array([cx - CX, cy - CY, 1.0], np.float32); x += CX; y += CY        # where that corner is on this picture
        g = np.exp(-(((xx - x) / 10) ** 2 + ((yy - y) / 8) ** 2) / 2); dy -= s * g; dx += side * 0.45 * s * g
        c = np.exp(-(((xx - (x + side * 4)) / 14) ** 2 + ((yy - (y - 14)) / 10) ** 2) / 2); dy -= 0.35 * s * c
    return cv2.remap(img, xx - dx, yy - dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

if __name__ == '__main__':
    cap = cv2.VideoCapture(sys.argv[1]); src = []
    while True:
        ok, f = cap.read()
        if not ok: break
        src.append(f)
    cuts, poses = json.load(open('cuts.json')), json.load(open('poses.json')); T = moves(src, set(poses))
    level = {}
    for k in SMILES:
        if k not in cuts: continue
        f0, n = cuts[k][2], cuts[k][3]
        for i in range(n): level[f0 + i] = STRENGTH * min(1, (i + 1) / RAMP, (n - i) / RAMP)
    cap = cv2.VideoCapture('fixed.mp4'); N = int(cap.get(7)); W, H = int(cap.get(3)), int(cap.get(4))
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', 'smiled.mp4'], stdin=subprocess.PIPE)
    for i in range(N):
        ok, f = cap.read()
        if level.get(i, 0) > 0: f = bend(f, level[i], T[poses[i] if i < len(poses) else min(T)])
        w.stdin.write(f.tobytes())
    w.stdin.close(); w.wait(); os.replace('smiled.mp4', 'fixed.mp4'); print(len(level), 'pictures with a smile')
