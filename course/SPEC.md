# Course specification (French speakers learning English)

One JSON file per level: `course/fr-en/<LEVEL>.json`. The course teaches by speaking: whole phrases, built step by step,
never grammar rules. No grammar terms anywhere (no "verb", "tense", "conjugation", "plural", "past", "conditional").

## Shape of a level file

```json
{ "level": "A1",
  "themes": [
    { "emoji": "☕", "title": "Au café",
      "lessons": [
        { "kind": "words",     "title": "...", "focus": "...", "items": [ { "en": "a coffee", "fr": "un café" } ] },
        { "kind": "phrases",   "title": "...", "focus": "...", "items": [ { "en": "...", "fr": "..." } ] },
        { "kind": "scene",     "title": "...", "focus": "...", "scenario": "...", "change": "...",
          "dialogue":  [ { "tutor": "Hello! What would you like?", "learner": "A coffee, please.", "fr": "Un café, s'il vous plaît." } ],
          "dialogue2": [ { "tutor": "...", "learner": "...", "fr": "..." } ] },
        { "kind": "challenge", "title": "...", "focus": "...", "items": [ { "en": "...", "fr": "...", "from": "theme" } ] }
      ] } ] }
```

- 8 to 10 themes per level, in the order given to you. Exactly 4 lessons per theme, in this order: words, phrases, scene, challenge.
- `title`, `focus`, `scenario`, `change`, `fr`: in French, informal "tu". `title` 3 to 6 words, concrete ("Commander un café", never "Leçon 1"). `focus` at most 8 words. No English in titles or focus.
- `en`, `tutor`, `learner`: natural spoken English (neutral international English, contractions as people really speak).
- `fr` is the natural French meaning of the English, what a French person would actually say, not a word for word translation.

## The four lessons of a theme

1. **words** (the building blocks): 6 to 8 items that belong together and that the phrases of the theme are built from. Never full sentences.
   At A0: single words and fixed chunks of 1 to 3 words. From A1: mostly ready-to-use pieces of 2 to 4 words rather than bare nouns
   ("a coffee", "I would like", "with milk", "for two people"), chosen so that two of them put together already make a phrase.
   From B1: the precise collocations and expressions of the subject.
2. **phrases**: exactly 5 phrases or questions built from the blocks of lesson 1. Ordered from the shortest to the longest, each adding a piece
   to an earlier one (build-up). Two or three of them share the same frame with one element changed ("I would like a coffee" /
   "I would like a table for two"), so the learner absorbs how the sentence is made by using it.
3. **scene**: a real situation. `scenario`: who the tutor plays, where, and what the learner must obtain (two sentences).
   `dialogue`: exactly 4 exchanges in order; each has the tutor's line and the line the learner must say (with its French meaning). The learner's
   lines reuse the phrases of lessons 1 and 2. `change`: the one small change for the second run (another item, a small problem, another person).
   `dialogue2`: the same scene played again with that change: exactly 4 exchanges, learner lines slightly different from the first run but still
   built from what was taught.
4. **challenge**: exactly 5 phrases. Three are from this theme, recombined (`"from": "theme"`). Two bring back phrases from earlier themes of the
   same level, joined to the present theme (`"from": "<title of the earlier theme>"`). In the first theme of a level, the two brought back come
   from the previous level's typical content (`"from": "niveau précédent"`); at A0 theme 1, all five are `"from": "theme"`.

## Length and difficulty, to respect strictly

| Level | Learner phrase length | What the learner does |
|---|---|---|
| A0 | 1 to 4 words | names, greets, asks for one thing |
| A1 | 4 to 7 words: the present, then first steps in the past (was, were, went, did) and "going to" | simple questions and answers about daily life, time, numbers and prices |
| A2 | 6 to 10 words | tells what happened, makes plans, compares |
| B1 | 9 to 15 words | tells a story, gives an opinion with a reason, solves a problem |
| B2 | 12 to 20 words, with a reason, a contrast or a condition | debates, negotiates, nuances |
| C1 | 15 to 25 words, with subordinate clauses and precise connectors | argues finely, changes register, persuades |
| C2 | what an educated native speaker would say: idiomatic, exact, with its register | irony, rhetoric, humour, cultural reference |

The word lists follow the usual bands (English Vocabulary Profile, Oxford 3000/5000): A0 the 100 to 150 most frequent words; A1 the first 500 to 700;
A2 about 1,000 to 1,500; B1 about 2,500 with phrasal verbs, collocations and connectors; B2 4,000 to 5,000 with idioms and hedging; C1 8,000 and more;
C2 rare and precise words.

Never give a level a phrase a lower level already knows: every phrase must contain at least one word, expression or structure that is new at that level.
From B1 up: no greetings, introductions, ordering, asking a price or the way. From B2 up: no survival situations at all.
The tutor's lines in a scene stay understandable for the level (at A0 and A1 very short and simple; from B2 natural speed and richness).
Difficulty rises inside a level too: theme 8 is harder than theme 1.

## Quality bar

- Everything must sound like something people really say. No textbook sentences ("The pen is on the table").
- No repeated phrase across themes of the level, except in challenges where it is the point.
- The file must be valid JSON, UTF-8, and nothing else (no comments, no markdown fences).

## Official syllabus

The course follows the British Council / EAQUALS Core Inventory for General English (functions, grammar, discourse markers and topics
from A1 to C1). Lingovia's A0 and A1 together cover the official A1. `python3 course/official.py course/fr-en` lists the points of the
inventory that the learner never says, level by level: a level is complete when nothing is MISSING. The points are taught through
phrases the learner says, never as rules, and never named.

## House rules (decided with the product owner)

1. **American English.** Words and spelling are American: "the check", "apartment", "on the weekend", "vacation", "movie", "soccer",
   "elevator", "line" (not queue), "realize", "color", "favorite", "center". The accent itself comes from the tutor, not from the text.
2. **"Tu" and "vous".** Everything the tutor says to the learner in French (titles, focus, scenario, change) uses "tu". The French meaning
   of a line the learner says to a stranger or in a formal setting (a waiter, a doctor, a recruiter, a supplier, a client, an audience)
   uses "vous", as a French person would. Lines said to friends, family and close colleagues use "tu".
3. **Feminine.** The English is the same for everyone. When the French meaning differs for a woman, the masculine goes in `fr` and the
   feminine in an extra field `fr_f` next to it ("fr": "Je suis allé à Londres.", "fr_f": "Je suis allée à Londres."). Never write
   "allé(e)" or "infirmier / infirmière". Leave `fr_f` out when both are identical.
4. **The learner's name.** The learner's own first name is never written out: use `{name}` in the English and in the French
   ("My name is {name}.", "Je m'appelle {name}."). Tutor lines never say the learner's name (they are filmed once for everybody).
   Other people in a scene keep ordinary names.
