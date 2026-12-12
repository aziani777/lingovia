"""Puts the tutor's recorded lines one after the other on his body video, ready for the lip sync.
Every clip starts and ends on the very same picture (frame F of the body video): the body is played forward along a calm stretch
(eyes open, no nod), then back, and so on. The clips called "idle", "blink" and "tail" have no sound: the resting loop, one blink for it, and a spare second at the end.

Usage: python3 tools/video/assemble.py BODY.mp4 clip1,clip2,...   (run where clip1.mp3, clip2.mp3... are; writes all.mp4, all.mp3, cuts.json)"""
import cv2, subprocess, math, json, sys
F, SPAN, PAD, FPS = 89, 14, 0.42, 25          # the calm stretch of the body video (first frame, length: past 14 pictures his mouth opens by itself), the silence added to each line
# 25 pictures a second: it is what the lip sync gives back, so no picture is made up or dropped on the way and every cut falls on a real picture
BLINK = [88, 87, 86, 85, 85, 86, 87, 88, 89]  # one quick natural blink of the body video, for the resting loop
def body(d):
    p = d % (2 * SPAN); return F + (p if p <= SPAN else 2 * SPAN - p)
if __name__ == '__main__':
    cap = cv2.VideoCapture(sys.argv[1]); src = []
    while True:
        ok, f = cap.read()
        if not ok: break
        src.append(f)
    H, W = src[0].shape[:2]; run = lambda *a: subprocess.run(a, check=True, capture_output=True)
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', 'all.mp4'], stdin=subprocess.PIPE)
    t, cuts, al = 0, {}, open('a.txt', 'w')
    for k in sys.argv[2].split(','):
        if k == 'idle': n = 2 * SPAN
        elif k == 'blink': n = len(BLINK)
        elif k == 'tail': n = 2 * FPS          # the lip sync may drop the last half second: nothing useful is put there
        else:
            d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', k + '.mp3'], capture_output=True, text=True).stdout)
            n = 2 * math.ceil((d + PAD) * FPS / 2)
        L = n / FPS
        for q in range(n): w.stdin.write(src[BLINK[q] if k == 'blink' else F if k == 'tail' else body(min(q, n - 1 - q))].tobytes())
        if k in ('idle', 'blink', 'tail'): run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', str(L), f'a_{k}.wav')
        else: run('ffmpeg', '-v', 'error', '-y', '-i', k + '.mp3', '-af', f'adelay=120,apad,atrim=0:{L}', '-ar', '44100', '-ac', '1', f'a_{k}.wav')
        al.write(f"file 'a_{k}.wav'\n"); cuts[k] = [round(t, 4), round(L, 4), round(t * FPS), n]; t += L   # start and length in seconds, then in pictures
    w.stdin.close(); w.wait(); al.close()
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'a.txt', '-b:a', '160k', 'all.mp3')
    json.dump(cuts, open('cuts.json', 'w')); print(round(t, 2), 's', len(cuts), 'clips')
