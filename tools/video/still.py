"""Keeps the tutor's mouth perfectly still whenever he says nothing.
The lip sync redraws the mouth on every picture, and during silences it lets it wander and tremble a little: the lips move with no sound.
Here one closed mouth is worked out for the whole video (the middle value over all the silent pictures, each one first brought back
onto the same head position), and it is put back on every silent picture, following the small movements of his head.
The head movement is measured on the body video itself (nose, cheeks, forehead: not the mouth, not the eyes), so the mouth stays in step with the face.
Around speech the change fades over two pictures.

Usage: python3 tools/video/still.py BODY.mp4   (run where all.mp3, poses.json and synced.mp4 are; writes fixed.mp4, same pictures, no sound, and shut.npy: the closed mouth, used again when shut.npy is already there)"""
import cv2, numpy as np, json, subprocess, sys, os
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from assemble import F, FPS
CY, CX, CH, CW = 170, 140, 220, 260            # the window around his face where everything is done
MY0, MY1, MX0, MX1 = 55, 165, 65, 200          # the lower face inside that window, with a margin: the only part the lip sync changes
QUIET, NEAR, FAR = 120, 1, 3                   # loudness under which he is silent; pictures from speech where the fix starts, and where it is full

def moves(src, poses):
    """For each picture of the body video in use: how his head sits compared with picture F (a small shift and turn)."""
    g = lambda p: cv2.GaussianBlur(cv2.cvtColor(src[p][CY:CY + CH, CX:CX + CW], cv2.COLOR_BGR2GRAY), (0, 0), 1.2)
    mask = np.full((CH, CW), 255, np.uint8); mask[MY0 + 8:MY1, MX0:MX1] = 0; mask[15:70, 60:205] = 0     # not the mouth, not the eyes
    T = {F: np.eye(2, 3, dtype=np.float32)}; crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    for run in (range(F + 1, max(poses) + 1), range(F - 1, min(poses) - 1, -1)):
        for p in run:
            prev = T[p - 1 if p > F else p + 1].copy()
            try: _, w = cv2.findTransformECC(g(F), g(p), prev, cv2.MOTION_EUCLIDEAN, crit, mask, 5)
            except cv2.error: w = prev
            T[p] = w                                                  # a point (x, y) of picture F is at w·(x, y, 1) in picture p
    return T

if __name__ == '__main__':
    cap = cv2.VideoCapture(sys.argv[1]); src = []
    while True:
        ok, f = cap.read()
        if not ok: break
        src.append(f)
    poses = json.load(open('poses.json')); T = moves(src, set(poses))
    print('head shift, in pixels:', {p: [round(float(T[p][0, 2]), 1), round(float(T[p][1, 2]), 1)] for p in sorted(T) if p % 6 == 5})
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'all.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32); step = 16000 // FPS
    cap = cv2.VideoCapture('synced.mp4'); N = int(cap.get(7)); W, H = int(cap.get(3)), int(cap.get(4)); poses = (poses + [F] * N)[:N]
    loud = np.array([np.sqrt((au[i * step:(i + 1) * step] ** 2).mean()) if len(au[i * step:(i + 1) * step]) else 0 for i in range(N)])
    talk = np.where(loud > QUIET)[0]; dist = np.array([np.abs(talk - i).min() for i in range(N)])        # pictures to the nearest spoken one
    back = lambda img, p: cv2.warpAffine(img, T[p], (CW, CH), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)   # onto the head position of F
    forth = lambda img, p: cv2.warpAffine(img, T[p], (CW, CH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)                       # onto the head position of p
    calm = []
    for i in range(N):
        ok, f = cap.read()
        if dist[i] >= 6 and abs(poses[i] - F) <= 14: calm.append(back(f[CY:CY + CH, CX:CX + CW], poses[i]))
    if os.path.exists('shut.npy'): shut = np.load('shut.npy'); print('closed mouth taken from shut.npy')   # the same mouth as an earlier render, for clips redone on their own
    else: shut = np.median(np.array(calm), 0).astype(np.float32); np.save('shut.npy', shut); print(len(calm), 'silent pictures give the closed mouth')
    m = np.zeros((CH, CW), np.float32); m[MY0 + 14:MY1 - 14, MX0 + 14:MX1 - 14] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)       # soft edge
    own = set()                                # pictures whose body comes from a generated video (smile, thumbs-up): the montage picture itself gives the closed mouth there
    try:
        from assemble import SMILES; cuts = json.load(open('cuts.json'))
        if os.path.exists('smiled.flag'): own = {cuts[k][2] + i for k in cuts if k.startswith('g_ok') for i in range(cuts[k][3])}   # the praise lines: smile or thumbs-up, both taken whole from a generated video
    except Exception: pass
    cap = cv2.VideoCapture('synced.mp4'); mont = cv2.VideoCapture('all.mp4')
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', 'fixed.mp4'], stdin=subprocess.PIPE)
    for i in range(N):
        ok, f = cap.read(); ok2, g = mont.read(); a = float(np.clip((dist[i] - NEAR) / (FAR - NEAR), 0, 1))
        if a > 0:
            k = (forth(m, poses[i]) * a)[..., None]; win = f[CY:CY + CH, CX:CX + CW]
            put = g[CY:CY + CH, CX:CX + CW].astype(np.float32) if i in own and ok2 else forth(shut, poses[i])
            f[CY:CY + CH, CX:CX + CW] = (win * (1 - k) + put * k).astype(np.uint8)
        w.stdin.write(f.tobytes())
    w.stdin.close(); w.wait(); print(N, 'pictures,', int((dist >= FAR).sum()), 'with the mouth put back')
