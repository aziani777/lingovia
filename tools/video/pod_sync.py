"""The lip sync of a theme on a rented RunPod machine instead of fal.ai: same input, same output (synced.mp4 in the work folder).

  theme.py prep    as usual: all.mp4 and all.mp3, put online
  pod_sync.py      rents an RTX 4090, installs LatentSync on it, fetches both files there, runs the lip sync, brings synced.mp4 back
                   into the work folder, then deletes the machine
  theme.py finish  as usual: it finds synced.mp4 already there, so it does not call fal.ai and goes on with still.py and the cuts

The machine is deleted at the end whatever happens (error, Ctrl-C), and it is also set to stop by itself after LIFE minutes.
The RunPod key is not read here: the request goes out with a dummy one and the network proxy puts the real one (set RUNPOD_API_KEY
to run it from your own computer). The files go to the machine by their URLs and the result comes back through the API, in pieces:
no port is opened on the machine.

Usage: python3 tools/video/pod_sync.py WORK VIDEO_URL AUDIO_URL [VERSION [POD_ID]]
       VERSION: 1.5 (default, 256 pixels around the mouth) or 1.6 (512 pixels, about four times slower)
       POD_ID:  a machine already rented: it is used as it is (nothing is installed twice) and it is NOT deleted at the end"""
import base64, datetime, json, os, subprocess, sys, time
API = 'https://api.runpod.io/v2'
GPU, IMAGE, LIFE = 'NVIDIA GeForce RTX 4090', 'runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404', 90
CONFIG = {'1.5': 'stage2.yaml', '1.6': 'stage2_512.yaml'}
PIECE = 720000            # bytes brought back by one call: the API gives back at most 1 MiB of text, and base64 makes it a third longer

def api(method, path, body=None, wait=60):
    a = ['curl', '-sS', '-m', str(wait), '-X', method, API + path, '-H', 'Authorization: Bearer ' + os.environ.get('RUNPOD_API_KEY', 'x'), '-H', 'Content-Type: application/json']
    r = subprocess.run(a + (['-d', json.dumps(body)] if body is not None else []), capture_output=True, text=True)
    try: return json.loads(r.stdout or '{}')
    except Exception: return {'error': (r.stdout + r.stderr)[:300]}

def sh(pod, cmd, wait=25):
    """Runs one shell command on the machine (25 seconds at most: long work is started in the background and watched)."""
    for t in range(5):
        d = api('POST', f'/pods/{pod}/exec', {'command': ['sh', '-c', cmd], 'timeoutSeconds': wait})
        if 'exitCode' in d: return d
        time.sleep(4 * (t + 1))
    raise SystemExit(f'the machine does not answer: {d}')

def long(pod, name, cmd, every=15, limit=3600):
    """Starts a long command in the background on the machine, waits for its end, returns the seconds it took."""
    sh(pod, f'cd /workspace && rm -f {name}.end && nohup sh -c \'date +%s > {name}.start; ( {cmd} ) > {name}.log 2>&1; echo $? > {name}.end\' > /dev/null 2>&1 &')
    t0 = time.time()
    while time.time() - t0 < limit:
        time.sleep(every)
        out = sh(pod, f'cd /workspace && [ -f {name}.end ] && echo $(( $(stat -c %Y {name}.end) - $(cat {name}.start) )) $(cat {name}.end)')['stdout'].split()
        if out:
            if out[1] != '0': raise SystemExit(f'{name} failed:\n' + sh(pod, f'tail -c 1500 /workspace/{name}.log')['stdout'])
            print(f'  {name}: {out[0]} s', flush=True); return int(out[0])
    raise SystemExit(f'{name} is still running after {limit} s')

INSTALL = '''[ -f /workspace/installed ] && exit 0
git clone -q https://github.com/bytedance/LatentSync.git && cd LatentSync
sed -i 's/mediapipe==0.10.11/mediapipe==0.10.21/' requirements.txt
pip install -q uv && uv venv -q -p 3.10 /workspace/venv && . /workspace/venv/bin/activate && uv pip install -q -r requirements.txt
mkdir -p checkpoints/whisper
curl -sSfL -o checkpoints/whisper/tiny.pt https://huggingface.co/ByteDance/LatentSync-1.5/resolve/main/whisper/tiny.pt
curl -sSfL -o checkpoints/latentsync_unet_VERSION.pt https://huggingface.co/ByteDance/LatentSync-VERSION/resolve/main/latentsync_unet.pt
touch /workspace/installed'''
# mediapipe 0.10.11, asked by LatentSync, is no longer published; Python 3.10 because its other pinned packages have no build for 3.12

def main(work, vurl, aurl, version='1.5', pod=None):
    mine = pod is None; took = {}
    if mine:
        stop = (datetime.datetime.utcnow() + datetime.timedelta(minutes=LIFE)).strftime('%Y-%m-%dT%H:%M:%SZ')
        d = api('POST', '/pods', {'name': 'lingovia-latentsync', 'image': IMAGE, 'cloud': 'SECURE', 'gpu': {'id': GPU, 'count': 1}, 'disk': 50, 'stopAt': stop})
        if 'id' not in d: raise SystemExit(f'no machine: {d}')
        pod = d['id']; print(f"machine {pod} rented at {d.get('cost')} $ an hour, stops by itself at {stop}", flush=True)
    t0 = time.time()
    try:
        for _ in range(60):                                   # the machine takes a moment to start
            if 'exitCode' in api('POST', f'/pods/{pod}/exec', {'command': ['true']}): break
            time.sleep(5)
        took['install'] = long(pod, 'install', INSTALL.replace('VERSION', version).replace("'", "'\\''"))
        sh(pod, f"cd /workspace && curl -sSfL -o all.mp4 '{vurl}' && curl -sSfL -o all.mp3 '{aurl}'")
        took['sync'] = long(pod, 'sync', f'cd LatentSync && . /workspace/venv/bin/activate && HF_HUB_ENABLE_HF_TRANSFER=0 python -m scripts.inference --unet_config_path configs/unet/{CONFIG[version]} '
                            f'--inference_ckpt_path checkpoints/latentsync_unet_{version}.pt --inference_steps 20 --guidance_scale 1.5 --video_path /workspace/all.mp4 --audio_path /workspace/all.mp3 '
                            f'--video_out_path /workspace/synced.mp4 --temp_dir /workspace/tmp')
        size, md5 = sh(pod, 'stat -c %s /workspace/synced.mp4; md5sum < /workspace/synced.mp4')['stdout'].split()[:2]
        out = os.path.join(work, 'synced.mp4')
        with open(out + '.part', 'wb') as f:
            for k in range(0, int(size), PIECE):
                f.write(base64.b64decode(sh(pod, f'tail -c +{k + 1} /workspace/synced.mp4 | head -c {PIECE} | base64 -w0')['stdout']))
        if subprocess.run(['md5sum', out + '.part'], capture_output=True, text=True).stdout.split()[0] != md5: raise SystemExit('synced.mp4 came back damaged')
        os.replace(out + '.part', out)
    finally:
        took['machine'] = round(time.time() - t0)
        if mine: api('DELETE', f'/pods/{pod}'); print('machine deleted:', pod not in [p['id'] for p in api('GET', '/pods').get('pods', [])])
        json.dump(took, open(os.path.join(work, 'pod.json'), 'w')); print(took)

if __name__ == '__main__':
    main(*sys.argv[1:])
