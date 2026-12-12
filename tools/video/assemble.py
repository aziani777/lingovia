"""Puts the tutor's recorded lines one after the other on his body video, ready for the lip sync.
Every clip starts and ends on the very same picture (frame F of the body video): the body is played forward along a calm stretch
(eyes open, no nod), then back, and so on. The clips called "idle" and "tail" have no sound: the resting loop and a spare second at the end.

Usage: python3 tools/video/assemble.py BODY.mp4 clip1,clip2,...   (run where clip1.mp3, clip2.mp3... are; writes all.mp4, all.mp3, cuts.json, poses.json: the body picture under each picture)"""
import cv2, numpy as np, subprocess, math, json, sys
F, SPAN, PAD, FPS = 89, 14, 0.42, 25          # the calm stretch of the body video (first frame, length: past 14 pictures his mouth opens by itself), the silence added to each line
# 25 pictures a second: it is what the lip sync gives back, so no picture is made up or dropped on the way and every cut falls on a real picture
BLINK = [88, 87, 86, 85, 85, 86, 87, 88]      # one quick natural blink of the body video; the picture after it is F again
TOP = 128                                     # the picture where his hands are open towards the learner
SWAY = list(range(F, F + SPAN + 1)) + list(range(F + SPAN - 1, F, -1))        # forward along the calm stretch and back: 28 pictures, the next one is F
GO = 101                                      # the picture where his hands start to move: the gesture starts with his words, not after them
RISE = sorted({min(TOP, round(GO + q * 1.5)) for q in range(19)})             # the hands come up half as fast again as he did it
WAVE = RISE + [TOP + 1, TOP + 2, TOP + 3, TOP + 3, TOP + 2, TOP + 1] + list(range(TOP, GO, -1))   # hands up, a short hold, hands down: about two seconds
def sway(n):                                  # n pictures (an even number, 28 at most) that leave F and come back to it
    k = n // 2; return list(range(F, F + k + 1)) + list(range(F + k - 1, F, -1)) if k else []
def path(k, n):
    """The pictures of the body video shown during a clip of n pictures: it starts on F and the picture after its last one is F.
    He blinks at uneven moments, as people do."""
    if k == 'tail': return [F] * n
    if k == 'idle': return SWAY + BLINK + SWAY + SWAY
    out, turn = [], sum(map(ord, k)) % 3
    while n - len(out) >= len(SWAY) + (len(BLINK) if turn % 3 == 1 else 0):
        out += SWAY + (BLINK if turn % 3 == 1 else []); turn += 1
    rest = n - len(out)
    if rest >= len(BLINK) + 8 and turn % 3 == 1: out += BLINK; rest -= len(BLINK)
    return out + sway(rest)
def hands(k, n):
    """For the lines that hand over to the learner: the pictures his hands are taken from (they open towards the learner and come down).
    In the body video his head tips back and he speaks during that gesture, so only the body below the chin is taken: the head stays the calm one."""
    return (WAVE + [F] * n)[:n] if k.startswith('g_go') else None
def below(n_rows, n_cols):                    # how much of each point comes from the gesture: nothing on the head, everything under the neck
    m = np.ones((n_rows, n_cols), np.float32); m[60:346, 150:390] = np.clip((np.arange(60, 346) - 318) / 28, 0, 1)[:, None]
    return cv2.GaussianBlur(m, (0, 0), 3)[..., None]
def length(k, d):                             # pictures of a clip whose sound lasts d seconds
    if k == 'idle': return 3 * len(SWAY) + len(BLINK)      # the resting loop: he blinks about a second in, then every four seconds
    if k == 'tail': return 2 * FPS                        # the lip sync may drop the last half second: nothing useful is put there
    n = 2 * math.ceil((d + PAD) * FPS / 2)
    return max(n, len(WAVE)) if k.startswith('g_go') else n
if __name__ == '__main__':
    cap = cv2.VideoCapture(sys.argv[1]); src = []
    while True:
        ok, f = cap.read()
        if not ok: break
        src.append(f)
    H, W = src[0].shape[:2]; run = lambda *a: subprocess.run(a, check=True, capture_output=True)
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', 'all.mp4'], stdin=subprocess.PIPE)
    low = below(H, W)
    t, cuts, al, poses = 0, {}, open('a.txt', 'w'), []
    for k in sys.argv[2].split(','):
        d = 0 if k in ('idle', 'tail') else float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', k + '.mp3'], capture_output=True, text=True).stdout)
        n = length(k, d); L = n / FPS; way = path(k, n); assert len(way) == n, (k, n, len(way))
        hand = hands(k, n)
        for i, q in enumerate(way): w.stdin.write((src[q] if not hand or hand[i] == q else (src[q] * (1 - low) + src[hand[i]] * low).astype(np.uint8)).tobytes())
        poses += way
        if k in ('idle', 'tail'): run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(L), f'a_{k}.wav')
        else: run('ffmpeg', '-v', 'error', '-y', '-i', k + '.mp3', '-af', f'adelay=120,apad,atrim=0:{L}', '-ar', '44100', '-ac', '1', f'a_{k}.wav')
        al.write(f"file 'a_{k}.wav'\n"); cuts[k] = [round(t, 4), round(L, 4), round(t * FPS), n]; t += L   # start and length in seconds, then in pictures
    w.stdin.close(); w.wait(); al.close()
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'a.txt', '-b:a', '160k', 'all.mp3')
    json.dump(cuts, open('cuts.json', 'w')); json.dump(poses, open('poses.json', 'w')); print(round(t, 2), 's', len(cuts), 'clips')
