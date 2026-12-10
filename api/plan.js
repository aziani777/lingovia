// Builds a learner's study plan.
//   { do: 'outline', ... }  -> the themes of the plan and the title of each lesson (a few seconds)
//   { do: 'lesson', ... }   -> one lesson in full: situation to play and key phrases, written when the learner opens it
//   { do: 'theme', topic }  -> one extra theme with its lessons, on a subject the learner asked for
// Titles and explanations are written in the learner's own language, phrases in the language they learn.
import Anthropic from '@anthropic-ai/sdk';
import { z } from 'zod';
import { LEVELS, levelGuide } from './_lib.js';
import { zodOutputFormat } from '@anthropic-ai/sdk/helpers/zod';

export const config = { maxDuration: 60 };
const FAST = process.env.LINGOVIA_FAST_MODEL || 'claude-haiku-5-5';
// English names used in the instructions. For other scripts they also ask for a reading in Latin letters (same wording as langs.js).
const LANG = { fr: 'French', en: 'English', de: 'German', es: 'Spanish', it: 'Italian', nl: 'Dutch',
  pt: 'European Portuguese, as spoken in Portugal', br: 'Brazilian Portuguese', pl: 'Polish',
  ru: 'Russian (written in Cyrillic, with a transliteration in Latin letters in brackets after each phrase)',
  ja: 'Japanese (written in Japanese script, with the romaji reading in brackets after each phrase)',
  ko: 'Korean (written in Hangul, with a romanised reading in brackets after each phrase)',
  zh: 'Mandarin Chinese (written in simplified characters, with pinyin in brackets after each phrase)',
  ar: 'Modern Standard Arabic (written in Arabic script, with a transliteration in Latin letters in brackets after each phrase)',
  sv: 'Swedish', no: 'Norwegian (Bokmål)', da: 'Danish', fi: 'Finnish',
  he: "Hebrew (written in Hebrew script without vowel points, with a transliteration in Latin letters in brackets after each phrase)",
  hi: "Hindi (written in Devanagari, with a transliteration in Latin letters in brackets after each phrase)" };
// What is taught at each level and what is taken as known, following the Council of Europe framework (CEFR "can do" descriptors)
// and the usual word lists by level (English Vocabulary Profile, Oxford 3000 and 5000, and their equivalents in other languages).
const STEP = {
  A0: `Vocabulary to teach at A0: the 100 to 150 most frequent words, as single words and fixed chunks. Nothing is known yet.`,
  A1: `Vocabulary to teach at A1: the first 500 to 700 most frequent words (the A1 band of the standard word lists): family, numbers, time, food, home, daily routine, simple descriptions. Already known, never the subject of a lesson: hello, goodbye, thank you, please, yes, no, sorry, my name is.`,
  A2: `Vocabulary to teach at A2: the A2 band of the standard word lists (about 1,000 to 1,500 words): shopping, travel, work, health, hobbies, past events, plans, comparing, simple feelings. Already known, never taught again and never given as a key phrase: greetings, introductions, numbers, days, family words, ordering one thing, "I would like", "where is".`,
  B1: `Vocabulary to teach at B1: the B1 band of the standard word lists (about 2,500 words): experiences, opinions and their reasons, feelings, work and studies, media, problems and solutions, plans and hopes, with phrasal verbs, collocations and connectors (although, however, as soon as, unless, in case). Already known, never taught again and never given as a key phrase: everything from A1 and A2, such as greetings, thank you, please, introductions, ordering, asking a price, asking the way, simple likes and dislikes, single everyday nouns. A phrase such as "Hello", "Thank you", "A coffee, please" or "How much is it?" must never appear in a B1 lesson.`,
  B2: `Vocabulary to teach at B2: the B2 band of the standard word lists (about 4,000 to 5,000 words): abstract and topical subjects, precise verbs, idioms in common use, hedging and nuance, formal and informal variants. Already known, never taught again and never given as a key phrase: everything up to B1, including all practical and survival language and simple opinion phrases such as "I think that" or "in my opinion".`,
  C1: `Vocabulary to teach at C1: the C1 band (8,000 words and more): precise and less frequent words, strong collocations, idioms, register shifts, discourse markers of an educated speaker. Everything up to B2 is known and is never a key phrase.`,
  C2: `Vocabulary to teach at C2: rare and precise words, cultural references, humour, irony, the finest distinctions of style. Everything up to C1 is known and is never a key phrase.` };
// The four lessons of a theme and what each one gives the learner to say
const KIND = {
  words: 'this is the BUILDING BLOCKS lesson of the theme: 6 to 8 short items that belong together and that the phrases of the theme will be built from, never full sentences. At A0, single words and fixed chunks of 1 to 3 words ("mother", "father", "thank you"). From A1, mostly ready-to-use pieces of 2 to 4 words rather than bare nouns ("a coffee", "I would like", "with milk", "for two people"), chosen so that two of them put together already make a phrase. From B1 up, the precise collocations and expressions of the subject. The rules on sentence length given below do not apply to this lesson.',
  phrases: 'this is the PHRASES lesson: exactly 5 useful phrases and questions for the theme, built with the pieces of the theme. Order them from the shortest to the longest, each one adding a piece to an earlier one. Two or three of them share the same frame with one element changed ("I would like a coffee", "I would like a table for two"), so that the learner absorbs how the sentence is made by using it, with nothing explained.',
  scene: 'this is the SITUATION lesson: exactly 4 lines the learner needs to get through the scene, in the order they would say them. Make the scenario concrete: who the tutor plays, where, and what the learner must obtain. End the scenario with the one small change to make when the scene is played a second time (another item, a small problem, another person).',
  challenge: 'this is the CHALLENGE lesson, the review of the theme: exactly 5 phrases, taken from or built with what was seen in the earlier lessons of this theme, with nothing new except how the pieces are combined. When phrases from earlier themes are given, one or two of the five bring those back, joined to the present theme, so that what was learned weeks ago is said again.' };
const clip = (s, n) => String(s ?? '').replace(/\s+/g, ' ').trim().slice(0, n);

const Outline = z.object({ themes: z.array(z.object({ emoji: z.string(), title: z.string(), lessons: z.array(z.object({ title: z.string(), focus: z.string() })) })) });
const Theme = z.object({ emoji: z.string(), title: z.string(), lessons: z.array(z.object({ title: z.string(), focus: z.string() })) });
const Lesson = z.object({ scenario: z.string(), intro: z.string(), phrases: z.array(z.object({ target: z.string(), native: z.string() })) });

export default async function handler(req, res) {
  if (req.method !== 'POST' && req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  if (!process.env.ANTHROPIC_API_KEY) return res.status(503).json({ error: 'no_key' });
  const b = (req.method === 'GET' ? req.query : req.body) || {}, native = (LANG[b.native] || '').replace(/\s*\(.*\)$/, ''), target = LANG[b.target], level = LEVELS.includes(b.level) ? b.level : 'A0';   // the reading in Latin letters is asked for the language being learned only
  if (!native || !target || native === target) return res.status(400).json({ error: 'bad_languages' });
  const who = `The learner speaks ${native} and is learning ${target}${b.variant === 'be' && b.target === 'nl' ? ' as spoken in Belgium (Flemish)' : ''}, current level ${level}.
What level ${level} means, to respect strictly: ${levelGuide(level)}
${STEP[level]}
Goal: ${clip(b.goal, 120) || 'everyday conversation'}. Skills they want: ${clip(b.skills, 300) || 'speaking'}. Interests: ${clip(b.interests, 300) || 'not given'}.
When you address the learner in ${native}, use the informal form where the language has one ("tu" in French, "du" in German, "tú" in Spanish, "tu" in Italian, "je" in Dutch, "você" in Brazilian Portuguese), and the friendly polite form in Japanese and Korean.`;
  const client = new Anthropic();
  const ask = async (system, user, schema, max) => {
    // Some languages take far more room than others (Arabic, Japanese, Russian, readings in brackets): leave plenty of
    // space, and if the answer is still cut short, ask once more with twice as much rather than fail.
    for (let n = 0, room = max; ; n++, room *= 2) {
      const r = await client.messages.create({ model: FAST, max_tokens: room, system, messages: [{ role: 'user', content: user }], output_config: { format: zodOutputFormat(schema) } });
      try { if (r.stop_reason === 'max_tokens') throw new Error('cut short'); return schema.parse(JSON.parse(r.content.find(c => c.type === 'text')?.text || '{}')); }
      catch (e) { if (n >= 1) throw e; }
    }
  };
  try {
    if (b.do === 'lesson') {
      const out = await ask(`You write one spoken lesson for a language learning app where the learner talks with a tutor on a call.
${who}
Fields:
- scenario: in English, two sentences telling the tutor which real-life scene to play with the learner and which role the tutor takes. Up to A2 it is a simple everyday exchange. At B1 and B2 it is a conversation where the learner tells, explains or defends an opinion. At C1 and C2 it is a demanding discussion between equals: a debate, a negotiation, a professional or cultural subject with a real point of tension, never a service exchange and never introductions.
- intro: in ${native}, one short sentence telling the learner what they will be able to do after this lesson.
- phrases: ${KIND[b.kind] || KIND.phrases} Each comes with its natural ${native} meaning. They must stay strictly inside the limits of level ${level} given above: its vocabulary, its sentence length and its grammar. At A0 a phrase is 1 to 4 words. At A1, 4 to 7 words in the present tense. At A2, 6 to 10 words. At B1, a full sentence of 9 to 15 words. At B2, 12 to 20 words, with a reason, a contrast or a condition. At C1, 15 to 25 words, with subordinate clauses and precise connectors. At C2, whatever an educated native speaker would really say: idiomatic, exact, with its register. The learner learns by speaking whole phrases: no grammar terms anywhere, in any field. Never give a beginner a sentence a higher level would say, and never give a learner a phrase a lower level already knows: every phrase must contain at least one word, expression or structure that is new at level ${level}, following the vocabulary to teach and the already known list given above. If the lesson title or focus is too easy for level ${level}, keep its situation but raise the language to level ${level}. When ${target} is not written in Latin letters, the target field is always the phrase in its own script, then one space, then its reading in Latin letters in round brackets, for example "شكرا (shukran)": never Latin letters alone, never the script alone, and never put the reading in the native field. At C1 and C2, choose precise, idiomatic expressions worth learning.`,
        `Theme: ${clip(b.theme, 100)}\nLesson: ${clip(b.title, 120)}\nFocus: ${clip(b.focus, 200)}` + (clip(b.known, 900) ? `\nSeen in the earlier lessons of this theme: ${clip(b.known, 900)}` : '') + (clip(b.past, 600) ? `\nPhrases from earlier themes, to bring back: ${clip(b.past, 600)}` : ''), Lesson, 3000);
      out.phrases = out.phrases.slice(0, b.kind === 'words' ? 8 : 5);
      return res.status(200).json(out);
    }
    if (b.do === 'theme') {
      const out = await ask(`You add one theme to a learner's study plan in a language learning app where the learner talks with a tutor on a call.
${who}
The learner asks for a theme on a subject of their choice. Write that theme, feasible within the limits of level ${level} given above, with exactly 4 lessons, always in this order: 1. the building blocks of the theme (its key words and short pieces); 2. the phrases and questions built with them, step by step; 3. a real situation to play, twice; 4. a challenge that brings the whole theme back. Fields:
- emoji: one emoji for the theme.
- title: the theme, in ${native}, 2 to 4 words.
- lessons[].title: in ${native}, 3 to 6 words, concrete.
- lessons[].focus: in ${native}, one short phrase on what is practised.
If the subject is not something to practise in conversation, choose the closest everyday situation.`, `Subject asked for: ${clip(b.topic, 160) || 'everyday conversation'}`, Theme, 2500);
      out.lessons = out.lessons.slice(0, 5);
      return res.status(200).json(out);
    }
    const out = await ask(`You design a personal study plan for a language learning app where the learner talks with a tutor on a call.
${who}
Write 8 themes that take this learner through level ${level}, ordered from the most useful for their goal. Each theme is a real-life situation or topic (for example booking a hotel, at the café, a job interview, talking about your weekend), chosen for their goal and interests and feasible within the limits of level ${level} given above. Each lesson must teach something new for that level and never something a lower level already knows (see the already known list above). Each lesson must be something a learner of that level can really do: at A0 and A1, naming, greeting, asking for one thing; at B1 and B2, explaining, telling, giving an opinion; at C1 and C2, debating, persuading, handling nuance, register and professional or abstract subjects.
From B1 up, do not include any theme about greetings, introducing yourself or other first-contact basics: that is acquired. From B2 up, do not include survival situations (ordering, asking the way, booking) either: choose opinion, work, society, culture, storytelling, negotiation, humour, register.
For A0, the first three themes must be, in this order: first words (hello, thank you, please, sorry, okay, yes and no, my name is), getting by when you do not understand (I don't understand, can you repeat, can you speak more slowly, how do you say, I need help), and basic needs (where is, I want to eat, I want to drink, I need).
For A0 and A1, build everything from the most frequent words of the language before any rarer vocabulary: to be, to have, to do, to go, to want, can, to know, to say, to see, to give; I, you, he, she, we, they; and, or, but, because, also, very; yes, no, here, there.
Each theme has exactly 4 lessons, always in this order: 1. the building blocks of the theme (its key words and short pieces); 2. the phrases and questions built with them, step by step; 3. a real situation to play, twice; 4. a challenge that brings the whole theme back, with a few phrases from earlier themes. Fields:
- emoji: one emoji for the theme.
- title: the theme, in ${native}, 2 to 4 words.
- lessons[].title: in ${native}, 3 to 6 words, concrete ("Commander un café", not "Leçon 1").
- lessons[].focus: in ${native}, one short phrase on what is practised, 8 words at most.
Titles and focus are written in ${native} only: no ${target} words and no readings in brackets in the plan.`,
      clip(b.avoid, 600) ? `Themes already done, do not repeat them: ${clip(b.avoid, 600)}` : 'Write the plan.', Outline, 8000);
    out.themes = out.themes.slice(0, 10).map(t => ({ ...t, lessons: t.lessons.slice(0, 5) }));
    if (!out.themes.length) return res.status(502).json({ error: 'empty_plan' });
    return res.status(200).json(out);
  } catch (e) {
    if (e instanceof Anthropic.RateLimitError) return res.status(429).json({ error: 'rate_limited' });
    console.error('plan', e);
    return res.status(e.status || 500).json({ error: String(e.message || e).slice(0, 200) });
  }
}
