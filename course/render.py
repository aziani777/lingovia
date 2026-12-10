"""Writes the course as one readable page, for proofreading. Usage: python3 course/render.py course/fr-en > course/fr-en/COURS.md"""
import json, os, sys

LEVELS = ['A0', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2']
WHAT = {'A0': 'grand débutant : des mots et des phrases de 1 à 4 mots', 'A1': 'débutant : des phrases de 4 à 7 mots, au présent',
        'A2': 'élémentaire : raconter, prévoir, comparer, en 6 à 10 mots', 'B1': 'intermédiaire : raconter, donner son avis, régler un problème',
        'B2': 'avancé : débattre, négocier, nuancer', 'C1': 'autonome : argumenter finement, changer de registre',
        'C2': 'maîtrise : ironie, rhétorique, humour, références'}
NAME = {'words': 'Les briques', 'phrases': 'Les phrases', 'scene': 'La situation', 'challenge': 'Le défi'}


def fr(x):
    """The French meaning, with its feminine form when it differs."""
    return x['fr'] + (f" _(au féminin : {x['fr_f']})_" if x.get('fr_f') else '')


def main(folder):
    out, total = ['# Cours d\'anglais pour francophones', ''], 0
    for lv in LEVELS:
        p = os.path.join(folder, lv + '.json')
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding='utf-8'))
        out += [f'## Niveau {lv}', '', f'_{WHAT[lv]}_', '']
        for ti, t in enumerate(d['themes'], 1):
            out += [f"### {lv} · Thème {ti} : {t.get('emoji', '')} {t['title']}", '']
            for li, l in enumerate(t['lessons'], 1):
                total += 1
                out += [f"**Leçon {li} · {NAME[l['kind']]} : {l['title']}** ({l['focus']})", '']
                if l['kind'] == 'scene':
                    out += [f"Scène : {l['scenario']}", '']
                    for name, key in (('Premier passage', 'dialogue'), ('Second passage : ' + l.get('change', ''), 'dialogue2')):
                        out += [f'_{name}_', '', '| Le tuteur dit | L\'élève répond | En français |', '|---|---|---|']
                        out += [f"| {x['tutor']} | **{x['learner']}** | {fr(x)} |" for x in l.get(key, [])] + ['']
                else:
                    back = l['kind'] == 'challenge'
                    out += ['| Anglais | Français |' + (' Vient de |' if back else ''), '|---|---|' + ('---|' if back else '')]
                    out += [f"| **{x['en']}** | {fr(x)} |" + (f" {'ce thème' if x.get('from') == 'theme' else x.get('from', '')} |" if back else '') for x in l['items']] + ['']
    out.insert(2, f'{total} leçons. Chaque thème suit le même chemin : les briques, les phrases construites avec elles, une situation jouée deux fois, puis un défi qui fait revenir des phrases plus anciennes.\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main(sys.argv[1])
