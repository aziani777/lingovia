"""Films one theme of the written course with a tutor, from the text to the clips the app plays.

  prep    writes the lines (tools/scripted.py), gives them the tutor's voice (Inworld), puts them on his body video (assemble.py)
          -> all.mp4 and all.mp3, to be put online for the lip sync
  finish  sends both to the lip sync (fal.ai LatentSync), keeps the mouth still in silences (still.py), cuts the clips into
          assets/lessons/<tutor>/<pair>/<LEVEL>-<n>/ with the theme's script.json

The lines shared by all lessons (g_*) are filmed once per tutor and are not redone here. shut.npy, the tutor's closed mouth from an
earlier render, must be in the work folder, so that every theme has the same mouth.

Usage: python3 tools/video/theme.py prep   PAIR LEVEL N TUTOR WORK      (N = shared: the lines common to all lessons, and the resting loop)
       python3 tools/video/theme.py finish PAIR LEVEL N TUTOR WORK VIDEO_URL AUDIO_URL"""
import json, base64, subprocess, sys, os, time, pathlib
root = pathlib.Path(__file__).resolve().parent.parent.parent
VOICE = {'youssef': 'swift-mint-5103__youssef_fr_clone_lingovia'}   # a clone of his French voice: the same timbre in every language
GEST = root / 'tools' / 'video' / 'gestures'
run = lambda *a, **k: subprocess.run(a, check=True, **k)

def tts(text, out, tutor):
    body = json.dumps({'text': text, 'voiceId': VOICE[tutor], 'modelId': 'inworld-tts-2', 'audioConfig': {'audioEncoding': 'MP3', 'speakingRate': 0.99}})
    for t in range(4):
        r = subprocess.run(['curl', '-s', '-m', '60', 'https://api.inworld.ai/tts/v1/voice', '-H', 'Authorization: Basic x', '-H', 'Content-Type: application/json', '-d', body], capture_output=True)
        try: a = json.loads(r.stdout).get('audioContent')
        except Exception: a = None
        if a: open(out, 'wb').write(base64.b64decode(a)); return
        time.sleep(3 * (t + 1))
    raise SystemExit(f'no voice for {out}: {r.stdout[:200]}')

def prep(pair, level, n, tutor, work):
    os.makedirs(work, exist_ok=True); os.chdir(work)
    run('python3', str(root / 'tools' / 'scripted.py'), pair, level, '1' if n == 'shared' else n, tutor, '.')
    clips = json.load(open('clips.json')); keys = [k for k in clips if k.startswith('g_') == (n == 'shared')]   # 'shared': the lines common to all lessons
    for k in keys:
        if not os.path.exists(k + '.mp3'): tts(clips[k]['say'], k + '.mp3', tutor)
    run('python3', str(root / 'tools' / 'video' / 'assemble.py'), str(root / 'assets' / 'avatars' / tutor / 'live.mp4'), ','.join(['idle'] + keys + ['tail']),
        str(GEST / f'{tutor}_thumb.mp4'), str(GEST / f'{tutor}_smile.mp4'))

def finish(pair, level, n, tutor, work, vurl, aurl):
    os.chdir(work)
    if not os.path.exists('synced.mp4'):
        job = json.loads(subprocess.run(['curl', '-s', '-X', 'POST', 'https://queue.fal.run/fal-ai/latentsync', '-H', 'Authorization: Key x', '-H', 'Content-Type: application/json',
                                         '-d', json.dumps({'video_url': vurl, 'audio_url': aurl})], capture_output=True, text=True).stdout)
        json.dump(job, open('job.json', 'w'))
        for _ in range(240):
            st = json.loads(subprocess.run(['curl', '-s', '-H', 'Authorization: Key x', job['status_url']], capture_output=True, text=True).stdout).get('status')
            if st == 'COMPLETED': break
            time.sleep(10)
        res = json.loads(subprocess.run(['curl', '-s', '-H', 'Authorization: Key x', job['response_url']], capture_output=True, text=True).stdout)
        json.dump(res, open('result.json', 'w')); run('curl', '-s', '-o', 'synced.mp4', res['video']['url'])
    body = str(root / 'assets' / 'avatars' / tutor / 'live.mp4')
    run('python3', str(root / 'tools' / 'video' / 'still.py'), body)
    cuts = json.load(open('cuts.json')); out = root / 'assets' / 'lessons' / tutor / (pair.split('-')[0] if n == 'shared' else f'{pair}/{level}-{n}'); out.mkdir(parents=True, exist_ok=True)
    enc = ['-c:v', 'libx264', '-crf', '23', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
    for k, (t, L, f0, m) in cuts.items():
        if k in ('idle', 'tail'): continue
        run('ffmpeg', '-v', 'error', '-y', '-i', 'fixed.mp4', '-i', 'synced.mp4', '-filter_complex',
            f'[0:v]trim=start_frame={f0}:end_frame={f0 + m},setpts=PTS-STARTPTS[v];[1:a]atrim=start={t}:end={t + L},asetpts=PTS-STARTPTS[a]',
            '-map', '[v]', '-map', '[a]', '-c:a', 'aac', '-b:a', '96k', *enc, str(out / f'{k}.mp4'))
    if n == 'shared': run('ffmpeg', '-v', 'error', '-y', '-i', 'fixed.mp4', '-vf', f"trim=start_frame=0:end_frame={cuts['idle'][3]},setpts=PTS-STARTPTS", '-an', *enc, str(out.parent / 'idle.mp4'))   # the resting loop
    else: run('cp', 'script.json', str(out / 'script.json'))
    print(len(cuts) - 2, 'clips in', out)

if __name__ == '__main__':
    {'prep': prep, 'finish': finish}[sys.argv[1]](*sys.argv[2:])
