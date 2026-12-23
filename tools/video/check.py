"""Checks the filmed themes of a level before they go online: every clip of the script is there, has the length planned, starts and ends
on the closed mouth of the lessons already filmed, and his mouth is still in silences. Run from the root of the repository.

Usage: python3 tools/video/check.py PAIR LEVEL TUTOR WORKROOT [THEMES]     (WORKROOT/LEVEL_N: the work folder of theme N; THEMES: 1,2,5; all by default)"""
import cv2, numpy as np, json, os, subprocess, sys, glob
PAIR, L, TUTOR, S = sys.argv[1:5]; S = S.rstrip('/') + '/'; R = f'assets/lessons/{TUTOR}/'; bad = 0
count = len(json.load(open(f'course/{PAIR}/{L}.json'))['themes'])
ref = cv2.VideoCapture(R + PAIR.split('-')[0] + '/g_go1.mp4').read()[1].astype(np.float32)        # a line shared by all lessons: its first picture is the closed mouth
m = lambda a: float(np.abs(a.astype(np.float32) - ref)[225:335, 205:340].mean())
for n in (range(1, count + 1) if len(sys.argv) < 6 else [int(x) for x in sys.argv[5].split(',')]):
    W = f'{S}{L}_{n}/'; D = f'{R}{PAIR}/{L}-{n}/'; s = json.load(open(D + 'script.json')); c = json.load(open(W + 'cuts.json'))
    keys = {x[f] for l in s['lessons'] for g in ('items', 'quiz', 'run1', 'run2') for x in l.get(g, []) for f in ('teach', 'q', 'clip') if f in x} | {l[f] for l in s['lessons'] for f in ('intro', 'change') if f in l}
    miss = [k for k in keys if not os.path.exists(D + k + '.mp4')]; wrong = []; rest = []
    for k, (t, ln, f0, fr) in c.items():
        if k in ('idle', 'tail'): continue
        cap = cv2.VideoCapture(D + k + '.mp4'); fs = []
        while True:
            ok, f = cap.read()
            if not ok: break
            fs.append(f)
        if len(fs) != fr: wrong.append((k, len(fs), fr))
        if fs: rest.append(max(m(fs[0]), m(fs[-1])))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', W + 'all.mp3', '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32); cap = cv2.VideoCapture(W + 'fixed.mp4'); prev = None; mv = []
    while True:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(f[225:335, 205:340], cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None: mv.append(np.abs(g - prev).mean())
        prev = g
    mv = np.array(mv); N = len(mv) + 1; loud = np.array([np.sqrt((au[i * 640:(i + 1) * 640] ** 2).mean()) if len(au[i * 640:(i + 1) * 640]) else 0 for i in range(N)]); talk = np.where(loud > 300)[0]; dist = np.array([np.abs(talk - i).min() for i in range(N)])
    sil, sp = float(mv[dist[1:] >= 12].mean()), float(mv[dist[1:] == 0].mean()); dur = N / 25
    ok = not miss and not wrong and max(rest) < 4.6 and sil < 0.3 and sp > 0.8 and N >= c['tail'][2]
    bad += not ok
    print(f"{L}-{n} {'OK ' if ok else 'BAD'} {s['title'][:28]:28} clips {len(c) - 2} | {dur:5.1f} s | missing {miss} | wrong length {wrong} | rest mouth max {max(rest):.1f} | silence {sil:.2f} speech {sp:.2f}")
print('LEVEL', L, 'ALL OK' if not bad else f'{bad} BAD')
