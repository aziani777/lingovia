"""The lip sync of a prepared theme by fal.ai LatentSync, without putting the files online: they travel inside the request.

  theme.py prep       as usual: all.mp4, all.mp3 and cuts.json in the work folder
  fal_sync.py submit  sends them to fal;  fal_sync.py wait  waits, then saves synced.mp4 in the work folder
  theme.py finish     as usual: it finds synced.mp4 there, so it does not call fal itself (give it any two words for the URLs)

fal takes 195 seconds at most and works by groups of 16 pictures, dropping what is left over: a longer theme is sent in two halves, cut
between two lines, each padded with still pictures so that nothing of it is dropped; the halves are then put back end to end with the
sound of all.mp3. The key is not read here: the request leaves with a dummy one and the network proxy puts the real one (set FAL_KEY
to run it from your own computer).

Usage: python3 tools/video/fal_sync.py WORK submit|wait"""
import base64, json, subprocess, sys, time, os
KEY = 'Authorization: Key ' + os.environ.get('FAL_KEY', 'x')
w = sys.argv[1]; P = lambda f: os.path.join(w, f); FPS, MAXS = 25, 185
run = lambda *a: subprocess.run(a, check=True)
frames = lambda f: int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', P(f)], capture_output=True, text=True).stdout.strip())
def parts():
    N = frames('all.mp4')
    if N / FPS <= MAXS: return N, [(0, N)]
    starts = sorted(v[2] for v in json.load(open(P('cuts.json'))).values()); K = min(starts, key=lambda f: abs(f - N / 2))
    assert K / FPS <= MAXS and (N - K) / FPS <= MAXS, 'three parts would be needed'
    return N, [(0, K), (K, N)]
if sys.argv[2] == 'submit':
    b = lambda p, m: f'data:{m};base64,' + base64.b64encode(open(P(p), 'rb').read()).decode()
    N, ps = parts(); jobs = []
    for i, (a, z) in enumerate(ps):
        v, s = 'all.mp4', 'all.mp3'
        if len(ps) > 1:
            pad = (-(z - a)) % 16 + 16; v, s = f'p{i}.mp4', f'p{i}.mp3'
            run('ffmpeg', '-v', 'error', '-y', '-i', P('all.mp4'), '-vf', f'trim=start_frame={a}:end_frame={z},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={pad}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', '-an', P(v))
            run('ffmpeg', '-v', 'error', '-y', '-i', P('all.mp3'), '-af', f'atrim=start={a / FPS}:end={z / FPS},asetpts=PTS-STARTPTS,apad=whole_dur={(z - a + pad) / FPS}', '-c:a', 'libmp3lame', '-q:a', '2', P(s))
            assert frames(v) == z - a + pad
        json.dump({'video_url': b(v, 'video/mp4'), 'audio_url': b(s, 'audio/mpeg')}, open(P('body.json'), 'w'))
        r = subprocess.run(['curl', '-sS', '-m', '300', '-X', 'POST', 'https://queue.fal.run/fal-ai/latentsync', '-H', KEY, '-H', 'Content-Type: application/json', '--data-binary', '@' + P('body.json'), '-w', '\nHTTP %{http_code}'], capture_output=True, text=True)
        os.remove(P('body.json')); jobs.append(json.loads(r.stdout.rsplit('\nHTTP', 1)[0])); assert 'status_url' in jobs[-1], r.stdout[-300:]
    json.dump({'frames': N, 'parts': ps, 'jobs': jobs}, open(P('job.json'), 'w')); print('sent in', len(ps), 'part(s):', [round((z - a) / FPS, 1) for a, z in ps], 's')
else:
    J = json.load(open(P('job.json'))); g = lambda u: json.loads(subprocess.run(['curl', '-sS', '-m', '60', '-H', KEY, u], capture_output=True, text=True).stdout or '{}'); got = []; secs = 0
    for i, (job, (a, z)) in enumerate(zip(J['jobs'], J['parts'])):
        if 'done' in job: res = job['done']                    # a part already lip-synced, whose result was kept
        else:
            for _ in range(360):
                if g(job['status_url']).get('status') == 'COMPLETED': break
                time.sleep(10)
            res = g(job['response_url']); json.dump(res, open(P(f'result{i}.json'), 'w'))
        if 'video' not in res: sys.exit(f'fal gave no video for part {i}: {json.dumps(res)[:300]}')
        if 'done' not in job: secs += (g(job['status_url']).get('metrics') or {}).get('inference_time', 0)
        out = 'synced.mp4' if len(J['parts']) == 1 else f's{i}.mp4'; got.append(out)
        for t in range(5):                                     # the download fails now and then: tried again
            subprocess.run(['curl', '-sS', '-f', '-m', '300', '-o', P(out), res['video']['url']])
            if os.path.exists(P(out)) and os.path.getsize(P(out)) > 100000: break
            time.sleep(10 * (t + 1))
        else: sys.exit(f'part {i} could not be downloaded')
        if len(J['parts']) > 1 and frames(out) < z - a: sys.exit(f'part {i} came back too short: {frames(out)} pictures for {z - a}')
    if len(got) > 1:
        K, N = J['parts'][0][1], J['frames']
        run('ffmpeg', '-v', 'error', '-y', '-i', P(got[0]), '-i', P(got[1]), '-i', P('all.mp3'), '-filter_complex', f'[0:v]trim=end_frame={K},setpts=PTS-STARTPTS[a];[1:v]trim=end_frame={N - K},setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1[v]',
            '-map', '[v]', '-map', '2:a', '-r', str(FPS), '-c:v', 'libx264', '-crf', '10', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', P('synced.mp4'))
        assert frames('synced.mp4') == N
    print('synced', frames('synced.mp4'), 'pictures, fal worked', round(secs), 's')
