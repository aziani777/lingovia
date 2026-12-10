#!/usr/bin/env python3
"""Lip sync quality test on fal.ai, run from your own computer.

Sends the 20-second sample of Youssef (body video and voice, already online) to LatentSync, waits for the result and saves it in
the folder "essais" next to where you run it. The key is typed when asked: it is not shown, not saved and not sent anywhere but to fal.ai.

Usage: python3 tools/video/fal_test.py
"""
import getpass, json, os, sys, time, urllib.request, urllib.error

VIDEO = 'https://d2ol7oe51mr4n9.cloudfront.net/user_3DZOyKD9n3aAwVrgkz9DWrusdyG/61fcc2be-371b-4fa9-9cdf-9c45ed93b98c.mp4'
AUDIO = 'https://d2ol7oe51mr4n9.cloudfront.net/user_3DZOyKD9n3aAwVrgkz9DWrusdyG/ec176a56-a759-4a16-b071-52200806d543.mp3'
MODELS = {'latentsync': 'fal-ai/latentsync'}


def call(url, key, body=None):
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Key ' + key, 'Content-Type': 'application/json'}, method='POST' if body is not None else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b'{}')
    except urllib.error.HTTPError as e:
        return e.code, {'detail': e.read().decode('utf-8', 'replace')[:300]}


def main():
    # the key is read from the file fal_key.txt of the current folder when it exists (never saved to the repository), asked for otherwise
    key = open('fal_key.txt').read().strip() if os.path.exists('fal_key.txt') else getpass.getpass('Colle ta clé fal.ai puis Entrée (elle ne s\'affiche pas) : ').strip()
    if not key:
        sys.exit('Aucune clé saisie.')
    os.makedirs('essais', exist_ok=True)
    for name, app in MODELS.items():
        print(f'\n{name} : envoi…')
        t0 = time.time()
        code, d = call('https://queue.fal.run/' + app, key, {'video_url': VIDEO, 'audio_url': AUDIO})
        if code == 401:
            sys.exit('fal.ai refuse la clé (401). Vérifie qu\'elle est complète (deux blocs séparés par « : ») et que le compte a du crédit.')
        if code >= 300 or 'status_url' not in d:
            print('  refusé :', code, d.get('detail', d))
            continue
        while True:
            time.sleep(5)
            _, s = call(d['status_url'], key)
            st = s.get('status')
            print('  ', st, f'({int(time.time() - t0)} s)')
            if st == 'COMPLETED':
                break
            if st not in ('IN_QUEUE', 'IN_PROGRESS'):
                print('  échec :', s)
                break
        else:
            continue
        if st != 'COMPLETED':
            continue
        _, out = call(d['response_url'], key)
        url = (out.get('video') or {}).get('url')
        if not url:
            print('  pas de vidéo dans la réponse :', str(out)[:300])
            continue
        path = os.path.join('essais', f'youssef_{name}.mp4')
        urllib.request.urlretrieve(url, path)
        print(f'  terminé en {int(time.time() - t0)} s : {path}')
    print('\nOuvre le dossier « essais » et compare avec la version que tu as validée.')


if __name__ == '__main__':
    main()
