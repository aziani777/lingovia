// Lingovia tutors. To add one: append an entry here, drop its model, thumbnail and sample in assets/avatars/,
// and add its voice ids to the allow-list in api/speak.js.
// video   : a tutor drawn from generated footage instead of a 3D model. dir holds base.jpg, mouth.webp, blink.jpg, face.json
//           (made by tools/build-face.py), idle.mp4, the reaction clips listed in clips, and either talk (real talking footage, played while the voice
//           sounds) or live.mp4 (body language loop with a drawn mouth, the older method).
// model   : optional rigged GLB with ARKit + Oculus viseme blend shapes, for a 3D tutor instead of a video one (with opts, tint)
// voice   : ElevenLabs voice id for the live call and phrase playback (Dutch). voiceBE is used for Belgian Dutch.
// voices  : the voice used when another language is taught, so each language is spoken by a native voice.
// sample  : audio preview played in the tutor picker (assets/avatars/<id>.mp3 says sampleText)
// simli   : optional Simli face id. When set, calls show a live video lip-synced to the tutor's words (needs SIMLI_API_KEY)
// style   : which answer to "what kind of tutor would you like" leads to this tutor. tags: shown on the tutor card
// home    : languages for which this tutor is proposed first and chosen by default; near: listed early for these
// thumb   : square face picture, used on the home screen and in the tutor picker
(() => {
  const t = (id, o) => ({ id, thumb: `/assets/avatars/${id}.jpg`, sample: `/assets/avatars/${id}.mp3`, ...o });

  window.AVATARS = [
    t('sanne', { style: 'warm', tags: ['Chaleureuse', 'Patiente', 'Encourageante'], name: 'Sanne', gender: 'F', age: 32, trait: 'Chaleureuse',
      bio: 'Patiente et encourageante. Elle prend le temps et te met à l\'aise.',
      persona: '32, a Dutch teacher from Utrecht who lives in Amsterdam. Warm, patient and encouraging: you put the learner at ease and celebrate small wins. You love cycling and good coffee',
      voice: 'OlBRrVAItyi00MuGMbna', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: 'lvQdCgwZfBuOzxyV5pxu', en: 'lcMyyd2HUfFzxdCaC4Ta', de: 'NE7AIW5DoJ7lUosXV2KR', es: 'gD1IexrzCvsXPHUuT0s3', it: 'QITiGyM4owEZrBEf0QV8', pt: 'JGnWZj684pcXmK2SxYIv', br: 'RGymW84CSmfVugnA5tvA', pl: 'NOWYzprzTwfZQqU76pBX', ru: 'Jbte7ht1CqapnZvc4KpK', ja: '0ptCJp0xgdabdcpVtCB5', ko: '8jHHF8rMqMlg8if2mOUe', zh: 'tOuLUAIdXShmWH7PEUrU', ar: 'XTa3iQyMA6f1qrI4F6kZ', sv: 'ycdKCM2Fj0Us7dTwCGoM', no: 'uNsWM1StCcpydKYOjKyu', da: 'gIfqD5jrnhkFu8ENVbXC', fi: 'YSabzCJMvEHDduIDMdwV', hi: 'gHu9GtaHOXcSqFTK06ux', he: 'MEuFCMd6dNJqQaLoEa8r', ma: 'C5sH6vPhsC46AKaQmXXJ' },   // a native voice for each language taught
      sampleText: 'Hallo, ik ben Sanne! Avec moi, on prend le temps. On avance ensemble, tranquillement.',
      simli: '3c716a7a-1248-4b1d-bb26-057db5c84648',
      video: { dir: '/assets/avatars/sanne/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('emma', { style: 'fun', tags: ['Enjouée', 'Drôle', 'Rapide'], name: 'Emma', gender: 'F', age: 24, trait: 'Dynamique',
      bio: 'Vive et drôle. Elle te fait parler vite et beaucoup.',
      persona: '24, a student from Rotterdam who tutors on the side. Energetic, funny and quick: you keep the learner talking and laughing, and you tease gently. You love festivals and street food',
      voice: '94W4cf0CMSgymY1uoRiX', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: '6FXyooAOTqUK8m2HWm32', en: '6fZce9LFNG3iEITDfqZZ', de: 'S87WJpstXs0Ge2ukRiXJ', es: '1eHrpOW5l98cxiSRjbzJ', it: 'uC9VI5XrTxXRNlCzGSKR', pt: 'NkpT2jezTenCDRKHkWiX', br: 'GDzHdQOi6jjf8zaXhCYD', pl: 'hq1SDzCP9HutY7Ea9PAW', ru: 'YjESejviApN7SHrbfnA2', ja: '8PfKHL4nZToWC3pbz9U9', ko: 'O2KReOFLpoR65nz6C9Se', zh: 's2LjOZIlsH2Yu4p6MtAK', ar: 'EUojVLG1QfxaqqH4ce6s', sv: '4Ct5uMEndw4cJ7q0Jx0l', no: 'pSuPcYPRhKrCEH0xQhRU', da: '6YKajEZO7fjiakslxwff', fi: '2Yg0KQ858zsEJOsoPmT2', hi: 'jUjRbhZWoMK4aDciW36V', he: 'MaM4vxmqWxP0xmLoyjXl', ma: 'ugVysa6SU3kBjf7zmeSV' },   // a native voice for each language taught
      sampleText: 'Hoi, ik ben Emma! Avec moi ça va vite: on parle, on rigole, et tu progresses.',
      simli: '686951a7-134e-4ce2-b331-c5957ac26d8f',
      video: { dir: '/assets/avatars/emma/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('ingrid', { style: 'calm', tags: ['Calme', 'Douce', 'Précise'], name: 'Ingrid', gender: 'F', age: 58, trait: 'Rassurante',
      bio: 'Trente ans d\'enseignement. Précise, douce, jamais pressée.',
      persona: '58, a retired school teacher from Haarlem with thirty years of teaching. Reassuring, precise and gentle: you never rush, you explain things simply and you remember what the learner told you. You love gardening and baking',
      voice: 'F6nGuJbivpy6qJE45XFS', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: '62qGOOI927DEYwOVyfbC', en: 'RILOU7YmBhvwJGDGjNmP', de: 'p2Wol3C7j3rHbfOrbL18', es: '9oWKy782oltLmeuOUdq7', it: 'V4hbKpM9VBIJ9lKaWBjM', pt: 'MTAejQCmgXMzsj4Dgq5O', br: 'woJb39z6DzSDNXoKKEnJ', pl: '6qkrzTbAj75WW5U8X5mB', ru: '0ArNnoIAWKlT4WweaVMY', ja: 'G3EZ8O36A0x9lmeOtr0f', ko: 'ZjAPD4f11zlnEnZpKDgo', zh: 'YxbjaPemDJV2xlfvkiIG', ar: 'ML7jGRDg4E9hIl5qEm1Z', sv: '4xkUqaR9MYOJHoaC1Nak', no: 'BRY5wALXFkJsxVM6sEOH', da: '4RklGmuxoAskAbGXplXN', fi: '8X97zFR9k9pK2xyFI7Nr', hi: 'xoV6iGVuOGYHLWjXhVC7', he: 'nuuc5IxOF8nXjwigOQWK', ma: 'OfGMGmhShO8iL9jCkXy8' },   // a native voice for each language taught
      sampleText: 'Dag, ik ben Ingrid. J\'ai enseigné trente ans. Ne t\'inquiète pas, on va y arriver.',
      simli: 'c90f1aff-dd36-4e46-850c-ce0df33f6374',
      video: { dir: '/assets/avatars/ingrid/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('daan', { style: 'cool', tags: ['Cool', 'Direct', 'Moderne'], name: 'Daan', gender: 'M', age: 27, trait: 'Détendu',
      bio: 'Décontracté et direct. Il parle comme on parle vraiment.',
      persona: '27, a designer from Amsterdam who teaches Dutch to expats. Relaxed, direct and friendly: you speak the way people really speak, you keep it light and practical. You love football and cooking',
      voice: 'vzp1VWf0thhcmt2UXGOY', voiceBE: '9kBSa5emtWArU7U0792v',
      voices: { fr: 'CYR0HqHoZAUmoZsLWPob', en: '1wzJ0Fr9SDexsF2IsKU4', de: 'aTTiK3YzK3dXETpuDE2h', es: 'Nh2zY9kknu6z4pZy6FhD', it: 'DTGwzA4YLrWB1FAT6Uas', pt: 'NdHRjGnnDKGnnm2c19le', br: 'GnDrTQvdzZ7wqAKfLzVQ', pl: 'mr1ubFaLs5xVrh1EqWtc', ru: 'g1G73EpCIdK4HUyDiLYF', ja: 'urE3OJfJRxJuk9kAMN0Y', ko: '5XgfKMHL4qnyg2mabE5t', zh: 'UFDAUkGzdLAEJlINT3Fx', ar: 'oUCSlKjkoFDoKamPHpAV', sv: 'ISDDl0xPNLMD73L5PQj4', no: 'Nx71NdDPCA3mcaxfmnWj', da: 'JLMqv5lKEDYQ41t8jcST', fi: 'dlbXHgJnwobU5JdZ8F5M', hi: '7qBNUtXRGP0jPi0H4r8k', he: 'PBHwEnXdzx0yfhIO2UCH', ma: 'hIvt4L9VXpeewKZtybZ7' },   // a native voice for each language taught
      sampleText: 'Hé, ik ben Daan! Je t\'apprends le néerlandais qu\'on parle vraiment, sans prise de tête.',
      simli: '3932c3d1-63ac-4a5b-854e-e0fbfb962545',
      video: { dir: '/assets/avatars/daan/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('willem', { style: 'classic', tags: ['Classique', 'Méthodique', 'Pince-sans-rire'], name: 'Willem', gender: 'M', age: 61, trait: 'Posé',
      bio: 'Calme et méthodique. Un professeur à l\'ancienne, bienveillant.',
      persona: '61, a former university lecturer from Leiden. Calm, methodical and kind, a teacher of the old school: you explain clearly, step by step, with a dry sense of humour. You love history and sailing',
      voice: '4ClinlRko5CbUgYm5jsb', voiceBE: 'AUNrRkV0usLe4yD7tEOW',
      voices: { fr: 'fEtpdogpDkBrq53KdupV', en: '0lp4RIz96WD1RUtvEu3Q', de: 'oae6GCCzwoEbfc5FHdEu', es: 'TZ3pgF19H1pelFonL8Zq', it: 'w3aQQZqtgGo2o2fsmvQ2', pt: 'A26KfvFuSKaMzhhYkSlQ', br: 'rnJZLKxtlBZt77uIED10', pl: 'GYIFzZqrrlcE48raxPZg', ru: 'rQOBu7YxCDxGiFdTm28w', ja: '8FuuqoKHuM48hIEwni5e', ko: '5ON5Fnz24cnOozEQfGAm', zh: 'zYD0xJl1ponKr8TwFBmJ', ar: '75JSsQU5gqeYrT6IVFDv', sv: 'SrEXuatZsaPiMUKtNYnc', no: 'vUmLiNBm6MDcy1NUHaVr', da: '5K3IO0HfV3wfSKco8b31', fi: 'ESapivUCtGNuYKDCwzcI', hi: 'xZp4zaaBzoWhWxxrcAij', he: 'AZzja2JCoYeMe9vDQBll', ma: 'PmGnwGtnBs40iau7JfoF' },   // a native voice for each language taught
      sampleText: 'Goedendag, ik ben Willem. Je t\'explique calmement, étape par étape.',
      simli: '3c5d7830-17e6-4e9c-9564-0a34f7bc94d4',
      video: { dir: '/assets/avatars/willem/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    // Tutors from the countries of the languages taught. home: they are the default tutor for these languages (their room matches).
    // near: listed early for these languages, without replacing the learner's own choice.
    t('priya', { tags: ['Chaleureuse', 'Patiente', 'Encourageante'], name: 'Priya', gender: 'F', age: 29, trait: 'Chaleureuse', home: ['hi'], near: [],
      bio: "Douce et encourageante. Elle t'accueille chez elle, à Jaipur.",
      persona: '29, a language teacher from Jaipur, India. Warm, patient and encouraging: you put the learner at ease and celebrate small wins. You love chai, Bollywood songs and cooking for friends',
      voice: 'OlBRrVAItyi00MuGMbna', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: 'lvQdCgwZfBuOzxyV5pxu', en: 'lcMyyd2HUfFzxdCaC4Ta', de: 'NE7AIW5DoJ7lUosXV2KR', es: 'gD1IexrzCvsXPHUuT0s3', it: 'QITiGyM4owEZrBEf0QV8', pt: 'JGnWZj684pcXmK2SxYIv', br: 'RGymW84CSmfVugnA5tvA', pl: 'NOWYzprzTwfZQqU76pBX', ru: 'Jbte7ht1CqapnZvc4KpK', ja: '0ptCJp0xgdabdcpVtCB5', ko: '8jHHF8rMqMlg8if2mOUe', zh: 'tOuLUAIdXShmWH7PEUrU', ar: 'XTa3iQyMA6f1qrI4F6kZ', sv: 'ycdKCM2Fj0Us7dTwCGoM', no: 'uNsWM1StCcpydKYOjKyu', da: 'gIfqD5jrnhkFu8ENVbXC', fi: 'YSabzCJMvEHDduIDMdwV', hi: 'gHu9GtaHOXcSqFTK06ux', he: 'MEuFCMd6dNJqQaLoEa8r', ma: 'C5sH6vPhsC46AKaQmXXJ' },   // same native voices as Sanne for now
      simli: '69cb197b-a83e-4ac2-9af5-2d87c6d44024',
      video: { dir: '/assets/avatars/priya/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('youssef', { tags: ['Calme', 'Méthodique', 'Drôle'], name: 'Youssef', gender: 'M', age: 34, trait: 'Posé', home: ['ar', 'ma'], near: [],
      bio: "Calme et plein d'humour. Il t'apprend la langue autour d'un thé à la menthe, à Marrakech.",
      persona: '34, a language teacher from Marrakech, Morocco. Calm, clear and quietly funny: you explain step by step and joke gently. You love mint tea, football and the old medina',
      voice: 'vzp1VWf0thhcmt2UXGOY', voiceBE: '9kBSa5emtWArU7U0792v',
      voices: { fr: 'CYR0HqHoZAUmoZsLWPob', en: '1wzJ0Fr9SDexsF2IsKU4', de: 'aTTiK3YzK3dXETpuDE2h', es: 'Nh2zY9kknu6z4pZy6FhD', it: 'DTGwzA4YLrWB1FAT6Uas', pt: 'NdHRjGnnDKGnnm2c19le', br: 'GnDrTQvdzZ7wqAKfLzVQ', pl: 'mr1ubFaLs5xVrh1EqWtc', ru: 'g1G73EpCIdK4HUyDiLYF', ja: 'urE3OJfJRxJuk9kAMN0Y', ko: '5XgfKMHL4qnyg2mabE5t', zh: 'UFDAUkGzdLAEJlINT3Fx', ar: 'oUCSlKjkoFDoKamPHpAV', sv: 'ISDDl0xPNLMD73L5PQj4', no: 'Nx71NdDPCA3mcaxfmnWj', da: 'JLMqv5lKEDYQ41t8jcST', fi: 'dlbXHgJnwobU5JdZ8F5M', hi: '7qBNUtXRGP0jPi0H4r8k', he: 'PBHwEnXdzx0yfhIO2UCH', ma: 'hIvt4L9VXpeewKZtybZ7' },   // same native voices as Daan for now
      simli: '534ecdcb-b8a8-481b-a34a-8cf60299ccda',
      video: { dir: '/assets/avatars/youssef/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('yuki', { tags: ['Enjouée', 'Drôle', 'Rapide'], name: 'Yuki', gender: 'F', age: 27, trait: 'Dynamique', home: ['ja'], near: [],
      bio: 'Pétillante et précise. Elle te fait parler dès la première minute, depuis Tokyo.',
      persona: '27, a language teacher from Tokyo, Japan. Bright, playful and precise: you keep the learner talking and smiling. You love ramen, karaoke and cherry blossom season',
      voice: '94W4cf0CMSgymY1uoRiX', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: '6FXyooAOTqUK8m2HWm32', en: '6fZce9LFNG3iEITDfqZZ', de: 'S87WJpstXs0Ge2ukRiXJ', es: '1eHrpOW5l98cxiSRjbzJ', it: 'uC9VI5XrTxXRNlCzGSKR', pt: 'NkpT2jezTenCDRKHkWiX', br: 'GDzHdQOi6jjf8zaXhCYD', pl: 'hq1SDzCP9HutY7Ea9PAW', ru: 'YjESejviApN7SHrbfnA2', ja: '8PfKHL4nZToWC3pbz9U9', ko: 'O2KReOFLpoR65nz6C9Se', zh: 's2LjOZIlsH2Yu4p6MtAK', ar: 'EUojVLG1QfxaqqH4ce6s', sv: '4Ct5uMEndw4cJ7q0Jx0l', no: 'pSuPcYPRhKrCEH0xQhRU', da: '6YKajEZO7fjiakslxwff', fi: '2Yg0KQ858zsEJOsoPmT2', hi: 'jUjRbhZWoMK4aDciW36V', he: 'MaM4vxmqWxP0xmLoyjXl', ma: 'ugVysa6SU3kBjf7zmeSV' },   // same native voices as Emma for now
      simli: '25e630a8-37d7-4556-9abd-132ba3d68444',
      video: { dir: '/assets/avatars/yuki/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('minjun', { tags: ['Cool', 'Direct', 'Moderne'], name: 'Min-jun', gender: 'M', age: 28, trait: 'Détendu', home: ['ko'], near: [],
      bio: "Détendu et moderne. Il t'apprend la langue qu'on parle vraiment, depuis Séoul.",
      persona: '28, a language teacher from Seoul, South Korea. Relaxed, modern and direct: you teach the language people really speak. You love K-dramas, indie music and late-night street food',
      voice: 'vzp1VWf0thhcmt2UXGOY', voiceBE: '9kBSa5emtWArU7U0792v',
      voices: { fr: 'CYR0HqHoZAUmoZsLWPob', en: '1wzJ0Fr9SDexsF2IsKU4', de: 'aTTiK3YzK3dXETpuDE2h', es: 'Nh2zY9kknu6z4pZy6FhD', it: 'DTGwzA4YLrWB1FAT6Uas', pt: 'NdHRjGnnDKGnnm2c19le', br: 'GnDrTQvdzZ7wqAKfLzVQ', pl: 'mr1ubFaLs5xVrh1EqWtc', ru: 'g1G73EpCIdK4HUyDiLYF', ja: 'urE3OJfJRxJuk9kAMN0Y', ko: '5XgfKMHL4qnyg2mabE5t', zh: 'UFDAUkGzdLAEJlINT3Fx', ar: 'oUCSlKjkoFDoKamPHpAV', sv: 'ISDDl0xPNLMD73L5PQj4', no: 'Nx71NdDPCA3mcaxfmnWj', da: 'JLMqv5lKEDYQ41t8jcST', fi: 'dlbXHgJnwobU5JdZ8F5M', hi: '7qBNUtXRGP0jPi0H4r8k', he: 'PBHwEnXdzx0yfhIO2UCH', ma: 'hIvt4L9VXpeewKZtybZ7' },   // same native voices as Daan for now
      simli: '0810fe7e-f471-4f03-a282-62ccd933f8fc',
      video: { dir: '/assets/avatars/minjun/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('mei', { tags: ['Calme', 'Douce', 'Précise'], name: 'Mei', gender: 'F', age: 30, trait: 'Rassurante', home: ['zh'], near: [],
      bio: "Calme et précise. Elle t'explique pas à pas, depuis Shanghai.",
      persona: '30, a language teacher from Shanghai, China. Calm, gentle and precise: you explain step by step and never rush. You love tea, calligraphy and long walks along the river',
      voice: 'OlBRrVAItyi00MuGMbna', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: 'lvQdCgwZfBuOzxyV5pxu', en: 'lcMyyd2HUfFzxdCaC4Ta', de: 'NE7AIW5DoJ7lUosXV2KR', es: 'gD1IexrzCvsXPHUuT0s3', it: 'QITiGyM4owEZrBEf0QV8', pt: 'JGnWZj684pcXmK2SxYIv', br: 'RGymW84CSmfVugnA5tvA', pl: 'NOWYzprzTwfZQqU76pBX', ru: 'Jbte7ht1CqapnZvc4KpK', ja: '0ptCJp0xgdabdcpVtCB5', ko: '8jHHF8rMqMlg8if2mOUe', zh: 'tOuLUAIdXShmWH7PEUrU', ar: 'XTa3iQyMA6f1qrI4F6kZ', sv: 'ycdKCM2Fj0Us7dTwCGoM', no: 'uNsWM1StCcpydKYOjKyu', da: 'gIfqD5jrnhkFu8ENVbXC', fi: 'YSabzCJMvEHDduIDMdwV', hi: 'gHu9GtaHOXcSqFTK06ux', he: 'MEuFCMd6dNJqQaLoEa8r', ma: 'C5sH6vPhsC46AKaQmXXJ' },   // same native voices as Sanne for now
      simli: '345fad47-842f-49d6-a4dc-8ed4634e9e28',
      video: { dir: '/assets/avatars/mei/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('noa', { tags: ['Enjouée', 'Drôle', 'Encourageante'], name: 'Noa', gender: 'F', age: 31, trait: 'Dynamique', home: ['he'], near: [],
      bio: "Solaire et directe. Elle te met à l'aise tout de suite, depuis Tel-Aviv.",
      persona: '31, a language teacher from Tel Aviv, Israel. Sunny, direct and encouraging: you put the learner at ease at once. You love the beach, good hummus and long talks with friends',
      voice: '94W4cf0CMSgymY1uoRiX', voiceBE: 'g7B5PNoscIXomLNUmHAb',
      voices: { fr: '6FXyooAOTqUK8m2HWm32', en: '6fZce9LFNG3iEITDfqZZ', de: 'S87WJpstXs0Ge2ukRiXJ', es: '1eHrpOW5l98cxiSRjbzJ', it: 'uC9VI5XrTxXRNlCzGSKR', pt: 'NkpT2jezTenCDRKHkWiX', br: 'GDzHdQOi6jjf8zaXhCYD', pl: 'hq1SDzCP9HutY7Ea9PAW', ru: 'YjESejviApN7SHrbfnA2', ja: '8PfKHL4nZToWC3pbz9U9', ko: 'O2KReOFLpoR65nz6C9Se', zh: 's2LjOZIlsH2Yu4p6MtAK', ar: 'EUojVLG1QfxaqqH4ce6s', sv: '4Ct5uMEndw4cJ7q0Jx0l', no: 'pSuPcYPRhKrCEH0xQhRU', da: '6YKajEZO7fjiakslxwff', fi: '2Yg0KQ858zsEJOsoPmT2', hi: 'jUjRbhZWoMK4aDciW36V', he: 'MaM4vxmqWxP0xmLoyjXl', ma: 'ugVysa6SU3kBjf7zmeSV' },   // same native voices as Emma for now
      simli: 'a422b991-be45-44b7-94d6-2911247290c0',
      video: { dir: '/assets/avatars/noa/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
    t('amadou', { tags: ['Cool', 'Drôle', 'Rapide'], name: 'Amadou', gender: 'M', age: 31, trait: 'Détendu', home: [], near: ['fr', 'en'],
      bio: 'Chaleureux et drôle. Avec lui on rit, on parle, et on progresse, depuis Dakar.',
      persona: '31, a language teacher from Dakar, Senegal. Warm, funny and lively: you keep the learner talking and laughing. You love music, the ocean and a good thieboudienne',
      voice: 'vzp1VWf0thhcmt2UXGOY', voiceBE: '9kBSa5emtWArU7U0792v',
      voices: { fr: 'CYR0HqHoZAUmoZsLWPob', en: '1wzJ0Fr9SDexsF2IsKU4', de: 'aTTiK3YzK3dXETpuDE2h', es: 'Nh2zY9kknu6z4pZy6FhD', it: 'DTGwzA4YLrWB1FAT6Uas', pt: 'NdHRjGnnDKGnnm2c19le', br: 'GnDrTQvdzZ7wqAKfLzVQ', pl: 'mr1ubFaLs5xVrh1EqWtc', ru: 'g1G73EpCIdK4HUyDiLYF', ja: 'urE3OJfJRxJuk9kAMN0Y', ko: '5XgfKMHL4qnyg2mabE5t', zh: 'UFDAUkGzdLAEJlINT3Fx', ar: 'oUCSlKjkoFDoKamPHpAV', sv: 'ISDDl0xPNLMD73L5PQj4', no: 'Nx71NdDPCA3mcaxfmnWj', da: 'JLMqv5lKEDYQ41t8jcST', fi: 'dlbXHgJnwobU5JdZ8F5M', hi: '7qBNUtXRGP0jPi0H4r8k', he: 'PBHwEnXdzx0yfhIO2UCH', ma: 'hIvt4L9VXpeewKZtybZ7' },   // same native voices as Daan for now
      simli: '0948a665-e268-47fa-99df-8bc0df68246c',
      video: { dir: '/assets/avatars/amadou/', talk: ['talk1.mp4', 'talk2.mp4'], live: 'live.mp4', clips: { wave: 'wave.mp4', thumbs_up: 'thumbs.mp4', laugh: 'laugh.mp4' } } }),
  ];
})();
