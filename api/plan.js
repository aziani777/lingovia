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
  hi: "Hindi (written in Devanagari, with a transliteration in Latin letters in brackets after each phrase)",
  ma: "Moroccan Arabic (Darija), the everyday spoken language of Morocco, not Modern Standard Arabic (written in Arabic script, with a transliteration in Latin letters the way Moroccans write it in text messages, using 3, 7 and 9 for the sounds Latin letters lack, in brackets after each phrase)" };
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
- phrases: exactly 4 useful ${target} phrases for this lesson, each with its natural ${native} meaning. They must stay strictly inside the limits of level ${level} given above: its vocabulary, its sentence length and its grammar. At A0 a phrase is 1 to 4 words. At A1, 4 to 7 words in the present tense. Never give a beginner a sentence a higher level would say. When ${target} is not written in Latin letters, the target field is always the phrase in its own script, then one space, then its reading in Latin letters in round brackets, for example "شكرا (shukran)": never Latin letters alone, never the script alone, and never put the reading in the native field. At C1 and C2, choose precise, idiomatic expressions worth learning.`,
        `Theme: ${clip(b.theme, 100)}\nLesson: ${clip(b.title, 120)}\nFocus: ${clip(b.focus, 200)}`, Lesson, 3000);
      out.phrases = out.phrases.slice(0, 5);
      return res.status(200).json(out);
    }
    if (b.do === 'theme') {
      const out = await ask(`You add one theme to a learner's study plan in a language learning app where the learner talks with a tutor on a call.
${who}
The learner asks for a theme on a subject of their choice. Write that theme, feasible within the limits of level ${level} given above, with exactly 4 lessons that build on each other. Fields:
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
Write 8 themes that take this learner through level ${level}, ordered from the most useful for their goal. Each theme is a real-life situation or topic (for example booking a hotel, at the café, a job interview, talking about your weekend), chosen for their goal and interests and feasible within the limits of level ${level} given above. Each lesson must be something a learner of that level can really do: at A0 and A1, naming, greeting, asking for one thing; at B1 and B2, explaining, telling, giving an opinion; at C1 and C2, debating, persuading, handling nuance, register and professional or abstract subjects.
From B1 up, do not include any theme about greetings, introducing yourself or other first-contact basics: that is acquired. From B2 up, do not include survival situations (ordering, asking the way, booking) either: choose opinion, work, society, culture, storytelling, negotiation, humour, register.
For A0, the first three themes must be, in this order: first words (hello, thank you, please, sorry, okay, yes and no, my name is), getting by when you do not understand (I don't understand, can you repeat, can you speak more slowly, how do you say, I need help), and basic needs (where is, I want to eat, I want to drink, I need).
For A0 and A1, build everything from the most frequent words of the language before any rarer vocabulary: to be, to have, to do, to go, to want, can, to know, to say, to see, to give; I, you, he, she, we, they; and, or, but, because, also, very; yes, no, here, there.
Each theme has exactly 4 lessons that build on each other. Fields:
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
