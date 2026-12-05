#!/usr/bin/env python3
"""Checks the translation files of one language: python3 tools/check-i18n.py <code>
i18n/<code>.json (app), i18n/site-<code>.json (site) and i18n/extra-<code>.json (greetings and language names)."""
import json, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent; code = sys.argv[1]; bad = 0
def load(n):
    try: return json.loads((root / 'i18n' / n).read_text())
    except Exception as e: print('cannot read', n, e); return None
app = load(f'{code}.json')
site = load(f'site-{code}.json') if (root / 'i18n' / f'site-{code}.json').exists() else {}   # some interface languages have no landing page yet
extra = {} if code in ('en', 'de', 'es', 'it', 'nl') else load(f'extra-{code}.json')   # the first languages keep their greetings in the app
if app is not None:
    for k in load('fr.json'):
        v = app.get(k)
        if not v or not isinstance(v, str): print('app: missing', k[:60]); bad += 1
        elif sorted(re.findall(r'\$\d', k)) != sorted(re.findall(r'\$\d', v)): print('app: placeholders differ', k[:60]); bad += 1
if site:
    for k in load('site-fr.json'):
        v = site.get(k)
        if not v or not isinstance(v, str): print('site: missing', k[:60]); bad += 1
    if '<em>' not in site.get('H1', ''): print('site: H1 needs <em>…</em>'); bad += 1
if extra:
    g = extra.get('greet', {})
    for k, need in {'first_m': '{h}{n}{a}{l}', 'first_f': '{h}{n}{a}{l}', 'back': '{h}{a}{t}', 'free': '{h}{a}', 'cut': '', 'again': ''}.items():
        v = g.get(k, '')
        if not v or any('{' + c + '}' not in v for c in re.findall(r'\{(\w)\}', need)): print('extra: greet.' + k, 'missing or lacks a placeholder'); bad += 1
    for c in ['fr', 'en', 'de', 'es', 'it', 'nl', 'pt', 'br', 'pl', 'ru', 'ja', 'ko', 'zh', 'ar', 'sv', 'no', 'da', 'fi', 'hi', 'ma', 'he']:
        if not extra.get('names', {}).get(c): print('extra: names.' + c, 'missing'); bad += 1
if None in (app, site, extra): bad += 1
print(code, 'problems:', bad); sys.exit(1 if bad else 0)
