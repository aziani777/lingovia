#!/usr/bin/env python3
"""Builds the landing page in each language from index.html (French) and i18n/site-<lang>.json.
  python3 tools/build-site.py --extract    writes i18n/site-fr.json, the list of texts to translate
  python3 tools/build-site.py              writes en.html, de.html, es.html, it.html, nl.html
A text is a piece of visible text between two tags, or one of the page's descriptions. The headline is kept whole
(key "H1") because its emphasised words move around from one language to another."""
import json, pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / 'index.html').read_text()
# the company name links to its site: the sentence is translated whole, the link is put back in each page
AZ = re.search(r'<a href="https://azdigital-agency.com/"[^>]*>(AZ Digital Ltd)</a>', src)
src = src.replace(AZ.group(0), AZ.group(1))
LANGS = ['en', 'de', 'es', 'it', 'nl', 'pt', 'br', 'pl', 'ru', 'ja', 'ko', 'zh', 'ar']
FILE = {'br': 'pt-br'}   # page name when it differs from the language code
HTML = {'pt': 'pt-PT', 'br': 'pt-BR', 'zh': 'zh-Hans'}
SKIP = re.compile(r'^(Lingo|via|Sanne|FR|EN|DE|ES|IT|NL|LIVE|Français|English|Deutsch|Español|Italiano|Nederlands|Português \(Portugal\)|Português \(Brasil\)|Polski|Русский|日本語|한국어|中文|العربية|App Store|Google Play|Premium|Ik|heb|ben|gegaan|Parle · 2:14|©|Lingovia|\d[\d,.: €]*|0 €|[^\w]*)$')
H1 = re.search(r'<h1>(.*?)</h1>', src, re.S).group(1)
T0 = json.loads(re.search(r'/\*T\*/(.*?)/\*T\*/', src, re.S).group(1))
ATTR = re.compile(r'(<meta (?:name="description"|property="og:title"|property="og:description") content=")([^"]*)(")')

def parts(html):
    """Yields (is_text, chunk) for the page body, leaving scripts and styles alone."""
    for chunk in re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<h1>.*?</h1>|<[^>]+>)', html, flags=re.S):
        yield (not chunk.startswith('<')), chunk

def texts():
    out = ['H1']
    for is_text, c in parts(src):
        t = re.sub(r'\s+', ' ', c).strip()
        if is_text and t and not SKIP.match(t) and t not in out: out.append(t)
    out += [m.group(2) for m in ATTR.finditer(src) if m.group(2) not in out]
    t = re.search(r'<title>(.*?)</title>', src).group(1)
    if t not in out: out.append(t)
    out += [x for x in [T0['listen'], T0['pause'], *T0['said'], *T0['lines']] if x not in out]
    return out

if '--extract' in sys.argv:
    keys = texts()
    (root / 'i18n/site-fr.json').write_text(json.dumps({k: (H1 if k == 'H1' else k) for k in keys}, ensure_ascii=False, indent=0))
    print(len(keys), 'texts'); sys.exit(0)

bad = 0
for lang in LANGS:
    f = root / f'i18n/site-{lang}.json'
    if not f.exists(): print('missing', f.name); bad += 1; continue
    d = json.loads(f.read_text())
    def tr(t):
        global bad
        if t in d and d[t]: return d[t]
        print(lang, 'no translation for:', t[:70]); bad += 1; return t
    out = []
    for is_text, c in parts(src):
        if c.startswith('<h1>'): out.append('<h1>' + tr('H1') + '</h1>'); continue
        t = re.sub(r'\s+', ' ', c).strip()
        if is_text and t and not SKIP.match(t):
            lead, trail = c[:len(c) - len(c.lstrip())], c[len(c.rstrip()):]
            out.append(lead + tr(t) + trail)
        else: out.append(c)
    page = ''.join(out)
    page = ATTR.sub(lambda m: m.group(1) + tr(m.group(2)).replace('"', '&quot;') + m.group(3), page)
    T = {'lang': lang, 'listen': tr(T0['listen']), 'pause': tr(T0['pause']), 'said': [tr(x) for x in T0['said']], 'lines': [tr(x) for x in T0['lines']]}
    page = re.sub(r'/\*T\*/.*?/\*T\*/', lambda m: '/*T*/' + json.dumps(T, ensure_ascii=False) + '/*T*/', page, flags=re.S)
    page = page.replace('<html lang="fr">', f'<html lang="{HTML.get(lang, lang)}"' + (' dir="rtl">' if lang == 'ar' else '>'))
    page = page.replace('href="/app"', f'href="/app?lang={lang}"').replace('href="/app?login"', f'href="/app?lang={lang}&login"')
    page = page.replace('/assets/shots/fr-', '/assets/shots/en-')
    # legal and help pages: English keeps the plain names, the other languages have their own translated pages
    sfx = '' if lang == 'en' else '-' + FILE.get(lang, lang)
    for a, e in [('mentions-legales', 'legal'), ('confidentialite', 'privacy'), ('conditions', 'terms'), ('assistance', 'support'), ('supprimer-mon-compte', 'delete-account')]: page = page.replace(f'href="/{a}"', f'href="/{e}{sfx}"')
    head, foot = page.split('<div class="fbot">')
    page = head + '<div class="fbot">' + foot.replace(AZ.group(1), AZ.group(0).replace('.com/', '.com/en/'), 1)
    # people who already use the app are sent to it from the French page only; the others are plain pages
    (root / f'{FILE.get(lang, lang)}.html').write_text(page)
print('pages:', len(LANGS), '| problems:', bad)
sys.exit(1 if bad else 0)
