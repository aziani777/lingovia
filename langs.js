// Languages Lingovia can teach, and that a learner can have as their own language.
// self: the language's name in itself. en: its English name (used in the tutor's instructions).
// names: its name in each interface language. hello: how the tutor says hello. speech: code for the browser's speech tools.
window.LANGS = {
  fr: { code: 'fr', flag: '🇫🇷', self: 'Français', en: 'French', speech: 'fr-FR', hello: 'Bonjour',
    names: { fr: 'français', en: 'French', de: 'Französisch', es: 'francés', it: 'francese', nl: 'Frans' } },
  en: { code: 'en', flag: '🇬🇧', self: 'English', en: 'English', speech: 'en-GB', hello: 'Hello',
    names: { fr: 'anglais', en: 'English', de: 'Englisch', es: 'inglés', it: 'inglese', nl: 'Engels' } },
  de: { code: 'de', flag: '🇩🇪', self: 'Deutsch', en: 'German', speech: 'de-DE', hello: 'Hallo',
    names: { fr: 'allemand', en: 'German', de: 'Deutsch', es: 'alemán', it: 'tedesco', nl: 'Duits' } },
  es: { code: 'es', flag: '🇪🇸', self: 'Español', en: 'Spanish', speech: 'es-ES', hello: 'Hola',
    names: { fr: 'espagnol', en: 'Spanish', de: 'Spanisch', es: 'español', it: 'spagnolo', nl: 'Spaans' } },
  it: { code: 'it', flag: '🇮🇹', self: 'Italiano', en: 'Italian', speech: 'it-IT', hello: 'Ciao',
    names: { fr: 'italien', en: 'Italian', de: 'Italienisch', es: 'italiano', it: 'italiano', nl: 'Italiaans' } },
  nl: { code: 'nl', flag: '🇳🇱', self: 'Nederlands', en: 'Dutch', speech: 'nl-NL', hello: 'Hallo',
    names: { fr: 'néerlandais', en: 'Dutch', de: 'Niederländisch', es: 'neerlandés', it: 'olandese', nl: 'Nederlands' } },
  // Languages that can be learned but that the interface is not written in yet (ui: false): they are offered as a
  // language to learn only. For other scripts, "en" also tells the tutor to add a reading in Latin letters.
  pt: { code: 'pt', ui: false, flag: '🇵🇹', self: 'Português (Portugal)', en: 'European Portuguese, as spoken in Portugal', speech: 'pt-PT', hello: 'Olá',
    names: { fr: 'portugais (Portugal)', en: 'Portuguese (Portugal)', de: 'Portugiesisch (Portugal)', es: 'portugués (Portugal)', it: 'portoghese (Portogallo)', nl: 'Portugees (Portugal)' } },
  br: { code: 'br', ui: false, flag: '🇧🇷', self: 'Português (Brasil)', en: 'Brazilian Portuguese', speech: 'pt-BR', hello: 'Olá',
    names: { fr: 'portugais (Brésil)', en: 'Portuguese (Brazil)', de: 'Portugiesisch (Brasilien)', es: 'portugués (Brasil)', it: 'portoghese (Brasile)', nl: 'Portugees (Brazilië)' } },
  pl: { code: 'pl', ui: false, flag: '🇵🇱', self: 'Polski', en: 'Polish', speech: 'pl-PL', hello: 'Cześć',
    names: { fr: 'polonais', en: 'Polish', de: 'Polnisch', es: 'polaco', it: 'polacco', nl: 'Pools' } },
  ru: { code: 'ru', ui: false, flag: '🇷🇺', self: 'Русский', en: 'Russian (written in Cyrillic, with a transliteration in Latin letters in brackets after each phrase)', speech: 'ru-RU', hello: 'Привет',
    names: { fr: 'russe', en: 'Russian', de: 'Russisch', es: 'ruso', it: 'russo', nl: 'Russisch' } },
  ja: { code: 'ja', ui: false, flag: '🇯🇵', self: '日本語', en: 'Japanese (written in Japanese script, with the romaji reading in brackets after each phrase)', speech: 'ja-JP', hello: 'こんにちは',
    names: { fr: 'japonais', en: 'Japanese', de: 'Japanisch', es: 'japonés', it: 'giapponese', nl: 'Japans' } },
  ko: { code: 'ko', ui: false, flag: '🇰🇷', self: '한국어', en: 'Korean (written in Hangul, with a romanised reading in brackets after each phrase)', speech: 'ko-KR', hello: '안녕하세요',
    names: { fr: 'coréen', en: 'Korean', de: 'Koreanisch', es: 'coreano', it: 'coreano', nl: 'Koreaans' } },
  zh: { code: 'zh', ui: false, flag: '🇨🇳', self: '中文', en: 'Mandarin Chinese (written in simplified characters, with pinyin in brackets after each phrase)', speech: 'zh-CN', hello: '你好',
    names: { fr: 'chinois', en: 'Chinese', de: 'Chinesisch', es: 'chino', it: 'cinese', nl: 'Chinees' } },
  ar: { code: 'ar', ui: false, flag: '🇦🇪', self: 'العربية', en: 'Modern Standard Arabic (written in Arabic script, with a transliteration in Latin letters in brackets after each phrase)', speech: 'ar-SA', hello: 'مرحبا',
    names: { fr: 'arabe', en: 'Arabic', de: 'Arabisch', es: 'árabe', it: 'arabo', nl: 'Arabisch' } },
};
// Levels a learner can start from, and work towards (European scale, with A0 for people who start from nothing).
window.LEVELS = ['A0', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
// What each level allows: vocabulary, sentence length and grammar. Given to the tutor and to the lesson writer,
// so a beginner never gets advanced sentences. Keep in step with LEVEL_GUIDE in api/_lib.js.
window.LEVEL_GUIDE = {
  "A0": "Complete beginner: knows nothing yet. Vocabulary: only greetings, yes/no, please/thank you, their name, and the few words of today's lesson. Sentences: single words and fixed chunks of 2 to 4 words (\"Hello\", \"My name is...\", \"A coffee, please\"). Present tense only, no past, no future, no subordinate clauses, no idioms. One new phrase at a time, repeated often.",
  "A1": "Beginner. Vocabulary: about 500 very common words (family, food, numbers, time, places, everyday objects). Sentences: 4 to 7 words, one clause, present tense, simple questions and negation, \"I would like\", \"there is\". Past and future only as a few fixed phrases. No idioms, no complex connectors.",
  "A2": "Elementary. Vocabulary: about 1,000 to 1,500 common words. Sentences: up to about 10 words, two simple clauses joined by and, but, because. Simple past, near future, modal verbs (can, must, want), comparisons, frequency. Concrete everyday topics only. Very few idioms.",
  "B1": "Intermediate. Vocabulary: about 2,500 words. Connected sentences: all the main tenses, relative clauses, simple conditional (if), giving an opinion with a reason, telling a story in order. Familiar topics, work, travel, plans. Common everyday expressions are fine.",
  "B2": "Upper intermediate. Vocabulary: about 4,000 to 5,000 words, including abstract ones. Longer, well linked sentences: hypotheticals, passive, reported speech, contrast and concession. Arguing for and against, nuance, natural speed, common idioms.",
  "C1": "Advanced. Wide vocabulary (8,000 words and more), precise and idiomatic. Complex sentences, shifts of register, implicit meaning, professional and academic subjects, abstract discussion. Corrections focus on precision: collocations, register, small unnatural turns.",
  "C2": "Mastery, close to an educated native speaker. Any subject, at natural speed, with humour, cultural references, rare idioms, rhetorical style. Corrections only on the finest points: nuance, style, the most natural choice among correct ones."
};
