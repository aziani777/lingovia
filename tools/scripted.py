#!/usr/bin/env python3
"""Prepares the filmed version of one theme of a written course: the list of the tutor's lines to film, and the script the app follows.

A filmed lesson costs almost nothing to play: the tutor's lines are filmed once, with his voice and his lips, and the app plays them one
after the other, listening to the learner in between. This tool only writes text files; making the sound and the pictures is done after.

Usage: python3 tools/scripted.py fr-en A0 1 youssef OUT_DIR
  writes OUT_DIR/clips.json   every line to film: {id: {"say": what is sent to the voice, "text": what the app shows}}
         OUT_DIR/script.json  what the app follows for the four lessons of the theme
The lines that are the same in every lesson (praise, "your turn"...) have ids starting with "g_": they are filmed once per tutor.
"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
FR = lambda t: f'<lang lang="fr-FR">{t}</lang>'
EN = lambda t: f'<lang lang="en-US">{t}</lang>'      # each part is marked with its language, so the voice speaks both like a native

# the lines shared by all the lessons of a tutor, in the learner's language (French here)
COMMON = {
    'g_go1': 'À toi !', 'g_go2': 'Vas-y !', 'g_go3': 'À ton tour !', 'g_go4': 'Tu peux essayer.',
    'g_ok1': 'Bien joué !', 'g_ok2': 'Parfait !', 'g_ok3': "Super, c'est ça !", 'g_ok4': "Oui, c'est ça !", 'g_ok5': 'Bravo !', 'g_ok6': 'Très bien !',
    'g_retry': "Non, ce n'est pas exactement ça. Essaie encore.", 'g_retry2': 'Pas tout à fait. Écoute bien, et essaie encore.',
    'g_retry3': "Je n'ai pas bien entendu. Tu peux répéter ?", 'g_skip': 'Pas grave, on y reviendra. On continue.',
    'g_qno': "Ce n'est pas tout à fait ça.", 'g_hint': "Regarde l'écran, et lis la réponse.",
    'g_in_words': "Hello ! On commence par les mots. Je dis le mot, et tu le répètes. On y va !",
    'g_in_phrases': 'Hello ! Aujourd\'hui, des phrases. Je dis la phrase, et tu la répètes. On y va !',
    'g_in_quiz': 'Maintenant, un petit quiz. Je le dis en français, et tu me le dis en anglais.',
    'g_in_scene': 'Hello ! Aujourd\'hui, un jeu de rôle. Écoute la situation.',
    'g_in_go': "Réponds-moi en anglais. C'est parti !",
    'g_in_again': 'Très bien ! On rejoue la scène, avec un petit changement.',
    'g_in_challenge': "Hello ! C'est l'heure du défi. Je te donne la phrase en français, et tu me la dis en anglais.",
    'g_out1': 'Bravo, leçon terminée ! À la prochaine !', 'g_out2': 'Très bien travaillé. À très vite !',
}


def slug(s):
    return re.sub(r'[^a-z0-9]+', '_', s.lower()).strip('_')[:28]


def plain(fr, en=''):
    """The French meaning as it is said inside a sentence: its first form, without the final mark. A list of words that the English
    gives as a list too (un, deux, trois / one, two, three) is said whole."""
    if len(fr.split()) <= 3 and ',' in fr and fr.count(',') != en.count(','): return fr.split(',')[0].strip()
    return fr.strip().rstrip('.!? ').strip()


def main(pair, level, n, tutor, out):
    theme = json.loads((root / 'course' / pair / f'{level}.json').read_text(encoding='utf-8'))['themes'][int(n) - 1]
    clips = {k: {'say': EN('Hello!') + ' ' + FR(v[8:]) if v.startswith('Hello ! ') else FR(v), 'text': v} for k, v in COMMON.items()}   # his greeting in the language learnt
    lessons = []

    owner = {}
    def put(k, en, clip):
        """Files a line under its name, which is its English cut short. Two different sentences that start alike each get their own clip."""
        base, i, full = k, 1, re.sub(r'[^a-z0-9]+', '_', en.lower()).strip('_')
        while owner.setdefault(k, full) != full: i += 1; k = f'{base}_{i}'
        clips[k] = clip
        return k

    def teach(x):
        k = 't_' + slug(x['en'])
        if '{name}' in x['en']:                       # the learner's name is never said in a video: "ton prénom" takes its place
            fr, en = x['fr'].replace('{name}', 'ton prénom').rstrip('.!? '), x['en'].replace('{name}', '').replace(' .', '.').strip().rstrip('.!? ')
            return put(k, x['en'], {'say': FR(f"Pour dire {fr}, on dit") + ' ' + EN(en + '.') + ' ' + FR('Puis ton prénom.'), 'text': f"Pour dire « {fr} », on dit {en} … puis ton prénom"})
        return put(k, x['en'], {'say': FR(f"Pour dire {plain(x['fr'], x['en'])}, on dit") + ' ' + EN(x['en'].rstrip('.') + '.'), 'text': f"Pour dire « {plain(x['fr'], x['en'])} », on dit {x['en']}"})

    def ask(x):
        k = 'q_' + slug(x['en'])
        fr = x['fr'].replace('{name}', 'ton prénom').rstrip('.!? ') if '{name}' in x['fr'] else plain(x['fr'], x['en'])
        return put(k, x['en'], {'say': FR(f"Comment on dit {fr} ?"), 'text': f"Comment on dit « {fr} » ?"})

    for l in theme['lessons']:
        row = lambda x: {'en': x['en'], 'fr': x['fr'], **({'fr_f': x['fr_f']} if x.get('fr_f') else {})}
        if l['kind'] in ('words', 'phrases'):
            items = [{**row(x), 'teach': teach(x)} for x in l['items']]
            quiz = l['items'] if l['kind'] == 'phrases' else l['items'][::2]          # the words: one in two comes back in the quiz
            lessons.append({'kind': l['kind'], 'title': l['title'], 'items': items, 'quiz': [{**row(x), 'q': ask(x), 'teach': teach(x)} for x in quiz]})
        elif l['kind'] == 'scene':
            k0 = 's_intro'
            clips[k0] = {'say': FR(l['scenario'].replace('Ton tuteur joue', 'Je joue')), 'text': l['scenario'].replace('Ton tuteur joue', 'Je joue')}
            clips['s_change'] = {'say': FR(l['change']), 'text': l['change']}
            runs = []
            for r, key in ((1, 'dialogue'), (2, 'dialogue2')):
                run = []
                for i, x in enumerate(l[key], 1):
                    k = f's{r}_{i}'
                    clips[k] = {'say': EN(x['tutor']), 'text': x['tutor']}
                    run.append({'clip': k, 'en': x['learner'], 'fr': x['fr'], **({'fr_f': x['fr_f']} if x.get('fr_f') else {})})
                runs.append(run)
            lessons.append({'kind': 'scene', 'title': l['title'], 'intro': k0, 'change': 's_change', 'run1': runs[0], 'run2': runs[1]})
        else:
            lessons.append({'kind': 'challenge', 'title': l['title'], 'items': [{**row(x), 'q': ask(x)} for x in l['items']]})
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'clips.json').write_text(json.dumps(clips, ensure_ascii=False, indent=1), encoding='utf-8')
    script = {'tutor': tutor, 'pair': pair, 'level': level, 'theme': int(n), 'title': theme['title'], 'lang': 'en-US', 'rate': 0.92,
              'say': {k: v['text'] for k, v in clips.items()}, 'lessons': lessons}
    (out / 'script.json').write_text(json.dumps(script, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    own = [k for k in clips if not k.startswith('g_')]
    print(f"{len(clips)} lines to film: {len(clips) - len(own)} shared by all lessons, {len(own)} for this theme")


if __name__ == '__main__':
    main(*sys.argv[1:6])
