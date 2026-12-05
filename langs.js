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
  // Languages that can only be learned for now: the interface is not written in them (ui: false stays).
  sv: { code: 'sv', ui: false, flag: '🇸🇪', self: "Svenska", en: "Swedish", speech: 'sv-SE', hello: "Hej",
    names: { fr: "suédois", en: "Swedish", de: "Schwedisch", es: "sueco", it: "svedese", nl: "Zweeds" } },
  no: { code: 'no', ui: false, flag: '🇳🇴', self: "Norsk", en: "Norwegian (Bokmål)", speech: 'nb-NO', hello: "Hei",
    names: { fr: "norvégien", en: "Norwegian", de: "Norwegisch", es: "noruego", it: "norvegese", nl: "Noors" } },
  da: { code: 'da', ui: false, flag: '🇩🇰', self: "Dansk", en: "Danish", speech: 'da-DK', hello: "Hej",
    names: { fr: "danois", en: "Danish", de: "Dänisch", es: "danés", it: "danese", nl: "Deens" } },
  fi: { code: 'fi', ui: false, flag: '🇫🇮', self: "Suomi", en: "Finnish", speech: 'fi-FI', hello: "Hei",
    names: { fr: "finnois", en: "Finnish", de: "Finnisch", es: "finés", it: "finlandese", nl: "Fins" } },
  hi: { code: 'hi', ui: false, flag: '🇮🇳', self: "हिन्दी", en: "Hindi (written in Devanagari, with a transliteration in Latin letters in brackets after each phrase)", speech: 'hi-IN', hello: "नमस्ते",
    names: { fr: "hindi", en: "Hindi", de: "Hindi", es: "hindi", it: "hindi", nl: "Hindi" } },
  he: { code: 'he', ui: false, flag: '🇮🇱', self: "עברית", en: "Hebrew (written in Hebrew script, with a transliteration in Latin letters in brackets after each phrase)", speech: 'he-IL', hello: "שלום",
    names: { fr: "hébreu", en: "Hebrew", de: "Hebräisch", es: "hebreo", it: "ebraico", nl: "Hebreeuws" } },
  ma: { code: 'ma', ui: false, flag: '🇲🇦', self: "الدارجة المغربية", en: "Moroccan Arabic (Darija), the everyday spoken language of Morocco, not Modern Standard Arabic (written in Arabic script, with a transliteration in Latin letters the way Moroccans write it in text messages, using 3, 7 and 9 for the sounds Latin letters lack, in brackets after each phrase)", speech: 'ar-MA', hello: "السلام",
    names: { fr: "darija marocain (bêta)", en: "Moroccan Arabic (Darija, beta)", de: "Marokkanisches Arabisch (Darija, Beta)", es: "árabe marroquí (dariya, beta)", it: "arabo marocchino (darija, beta)", nl: "Marokkaans Arabisch (Darija, bèta)" } },
};
// Levels a learner can start from, and work towards (European scale, with A0 for people who start from nothing).
window.LEVELS = ['A0', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
// What each level allows: vocabulary, sentence length and grammar. Given to the tutor and to the lesson writer,
// so a beginner never gets advanced sentences. Keep in step with LEVEL_GUIDE in api/_lib.js.
window.LEVEL_GUIDE = {
  "A0": "Complete beginner, below the first official level: knows nothing yet. Nothing can be assumed. Vocabulary: only greetings, yes and no, please and thank you, their name, and the few words of today's lesson. Sentences: single words and fixed chunks of 2 to 4 words (\"Hello\", \"My name is...\", \"A coffee, please\"). Present tense only, no past, no future, no subordinate clauses, no idioms. One new phrase at a time, repeated often.",
  "A1": "Breakthrough. Can use familiar everyday expressions and very basic phrases for concrete needs; can introduce themself and ask and answer simple questions about personal details (where they live, people they know, things they have), provided you speak slowly and clearly and help. Vocabulary: about 500 very common words. Sentences: 4 to 7 words, one clause, present tense, simple questions and negation, \"I would like\", \"there is\". Past and future only as a few fixed phrases. No idioms, no complex connectors.",
  "A2": "Waystage. Can handle simple, routine exchanges on familiar matters (family, shopping, places, work) and describe in simple terms their background, surroundings and immediate needs. Already knows greetings and introductions: do not teach them again. Vocabulary: about 1,000 to 1,500 common words. Sentences: up to about 10 words, two simple clauses joined by and, but, because. Simple past, near future, modal verbs (can, must, want), comparisons, frequency. Concrete everyday topics only. Very few idioms.",
  "B1": "Threshold, an independent speaker. Can deal with most situations met while travelling, join unprepared in conversation on familiar topics, describe experiences, events, hopes and plans, and briefly give reasons for opinions. Everyday survival language is acquired: never drill greetings, introductions or ordering. Vocabulary: about 2,500 words. Connected sentences: all the main tenses, relative clauses, simple conditional (if), telling a story in order. Common everyday expressions are fine.",
  "B2": "Vantage. Can interact with a degree of fluency and spontaneity that makes regular conversation with native speakers possible without strain for either side; can explain a viewpoint on a topical issue with the advantages and disadvantages of various options, on concrete and abstract subjects. Everything practical is acquired. Vocabulary: about 4,000 to 5,000 words, including abstract ones. Longer, well linked sentences: hypotheticals, passive, reported speech, contrast and concession. Natural speed, common idioms.",
  "C1": "Effective operational proficiency, an advanced and fluent speaker. Expresses ideas fluently and spontaneously without much obvious searching for words; uses the language flexibly and effectively for social, academic and professional purposes; understands implicit meaning; speaks in a clear, well structured and detailed way on complex subjects. Treat them as a fluent colleague, never as a student of the basics. Wide vocabulary (8,000 words and more), precise and idiomatic; complex sentences and shifts of register. What is left to gain: precision, collocations, register, the more natural turn of phrase.",
  "C2": "Mastery, close to an educated native speaker, effectively bilingual. Understands with ease virtually everything heard; expresses themself spontaneously, very fluently and precisely, differentiating finer shades of meaning even in the most complex situations; has a good command of idiomatic expressions and colloquialisms. Talk to them exactly as to a native speaker. What is left to gain: the finest points of nuance, style, humour and cultural reference."
};
