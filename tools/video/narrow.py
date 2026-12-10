"""Draws the tutor's mouth a little narrower on a filmed lesson, after the lip sync (which opens it across the whole width of the smile).
Each picture is squeezed sideways around the mouth, fully at its centre and not at all at the edge of the zone: nothing is cut out or moved
to another picture, so the mouth stays exactly where the face is.

Usage: python3 tools/video/narrow.py cuts.json synced.mp4 out.mp4 [0.86]"""
import cv2, numpy as np, json, sys, subprocess, importlib.util, os
_a = sys.argv; sys.argv = ['x']
spec = importlib.util.spec_from_file_location('track', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'track.py')); tr = importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
spec = importlib.util.spec_from_file_location('assemble', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assemble.py')); asm = importlib.util.module_from_spec(spec); spec.loader.exec_module(asm)
sys.argv = _a
if __name__ == '__main__':
    cuts = json.load(open(sys.argv[1])); vid = tr.frames(sys.argv[2]); k = float(sys.argv[4]) if len(sys.argv) > 4 else 0.86
    idx = []
    for name, (t, L) in cuts.items():
        n = round(L * asm.FPS); idx += [asm.body(min(q, n - 1 - q)) for q in range(n)]
    w = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{tr.W}x{tr.H}', '-r', str(asm.FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', sys.argv[3]], stdin=subprocess.PIPE)
    for i, f in enumerate(vid): w.stdin.write(tr.narrow(f, idx[min(i, len(idx) - 1)], k).tobytes())
    w.stdin.close(); w.wait(); print('frames', len(vid), 'mapped', len(idx), 'mouth width', k)
