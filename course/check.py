"""Checks a level file of the course against course/SPEC.md. Usage: python3 course/check.py course/fr-en/A1.json"""
import json, sys, re

LEN = {'A0': (1, 4), 'A1': (3, 8), 'A2': (5, 11), 'B1': (8, 16), 'B2': (11, 22), 'C1': (13, 28), 'C2': (8, 40)}
GRAMMAR = re.compile(r'\b(verbe|conjug|pluriel|singulier|grammaire|prétérit|subjonctif|conditionnel|verb|tense|grammar|plural)\b', re.I)


def words(s):
    return len(re.findall(r"[A-Za-z0-9'’-]+", s))


def main(path):
    d = json.load(open(path, encoding='utf-8'))
    lv, bad, seen = d['level'], [], {}
    lo, hi = LEN[lv]
    if not 8 <= len(d['themes']) <= 10:
        bad.append(f"{len(d['themes'])} themes instead of 8 to 10")
    for ti, t in enumerate(d['themes']):
        where = f"theme {ti + 1} ({t.get('title')})"
        kinds = [l.get('kind') for l in t.get('lessons', [])]
        if kinds != ['words', 'phrases', 'scene', 'challenge']:
            bad.append(f"{where}: lessons are {kinds}")
            continue
        for l in t['lessons']:
            k, w = l['kind'], f"{where} / {l['kind']}"
            for f in ('title', 'focus'):
                if not l.get(f):
                    bad.append(f"{w}: no {f}")
            if words(l.get('focus', '')) > 9:
                bad.append(f"{w}: focus too long")
            if GRAMMAR.search(json.dumps(l, ensure_ascii=False)):
                bad.append(f"{w}: grammar term")
            rows = (l.get('items') or []) + (l.get('dialogue') or []) + (l.get('dialogue2') or [])
            if re.search(r"\w\((e|ne|se|le|te|ère|rice|euse|es)\)|\w+ / \w+(ère|rice|euse|e)\b", ' '.join(x.get('fr', '') for x in rows)):
                bad.append(f"{w}: write the feminine in 'fr_f', not in brackets or with a slash")
            if re.search(r"\b(Paul|Marie|Pierre|Sophie)\b", ' '.join(x.get('learner', '') + ' ' + x.get('en', '') for x in rows)):
                bad.append(f"{w}: the learner's own name must be written {{name}}")
            if re.search(r"\b(colour|favourite|realise[ds]?|organis\w+|apologise[ds]?|centre|theatre|neighbour\w*|(a|my|the|his|her|our|their|your|small|big|new) flat|holidays?|at the weekend|the bill|trousers|queue\w*|rubbish|car park|petrol|mobile phone|autumn|licence|programme)\b", ' '.join(x.get('learner', '') + ' ' + x.get('tutor', '') + ' ' + x.get('en', '') for x in rows)):
                bad.append(f"{w}: British word or spelling (the course is in American English)")
            if k == 'scene':
                for f in ('scenario', 'change'):
                    if not l.get(f):
                        bad.append(f"{w}: no {f}")
                for dn in ('dialogue', 'dialogue2'):
                    dl = l.get(dn) or []
                    if len(dl) != 4:
                        bad.append(f"{w}: {dn} has {len(dl)} exchanges")
                    for x in dl:
                        if not (x.get('tutor') and x.get('learner') and x.get('fr')):
                            bad.append(f"{w}: incomplete exchange in {dn}")
                        elif not (max(1, lo - 2) <= words(x['learner']) <= hi + 2):
                            bad.append(f"{w}: learner line of {words(x['learner'])} words: {x['learner']}")
                continue
            items = l.get('items') or []
            n = len(items)
            if k == 'words' and not 6 <= n <= 8:
                bad.append(f"{w}: {n} items")
            if k in ('phrases', 'challenge') and n != 5:
                bad.append(f"{w}: {n} items instead of 5")
            for x in items:
                if not (x.get('en') and x.get('fr')):
                    bad.append(f"{w}: incomplete item")
                    continue
                wc = words(x['en'])
                if k == 'words' and wc > (3 if lv == 'A0' else 5 if lv in ('A1', 'A2') else 7):
                    bad.append(f"{w}: block of {wc} words: {x['en']}")
                if k in ('phrases', 'challenge') and not (max(1, lo - 1) <= wc <= hi + 1):
                    bad.append(f"{w}: phrase of {wc} words (level allows {lo} to {hi}): {x['en']}")
                if k == 'challenge' and not x.get('from'):
                    bad.append(f"{w}: no 'from'")
                if k == 'phrases':
                    key = x['en'].lower().strip(' .?!')
                    if key in seen:
                        bad.append(f"{w}: phrase already in {seen[key]}: {x['en']}")
                    seen[key] = where
    print(f"{path}: {'OK' if not bad else str(len(bad)) + ' problem(s)'}")
    for b in bad[:60]:
        print('  -', b)
    return not bad


if __name__ == '__main__':
    sys.exit(0 if all([main(p) for p in sys.argv[1:]]) else 1)
