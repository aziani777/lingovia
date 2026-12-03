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
// Levels a learner can start from, and work towards.
window.LEVELS = ['A0', 'A1', 'A2', 'B1', 'B2'];
