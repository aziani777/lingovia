// Speaks one short phrase with the tutor's voice. Used for phrase cards and revisions.
const API = 'https://api.elevenlabs.io';
const VOICE = process.env.ELEVENLABS_VOICE_ID || 'OlBRrVAItyi00MuGMbna';
// Tutor voices this endpoint may speak with (see avatars.js). Anything else falls back to the default.
const VOICES = new Set(['OlBRrVAItyi00MuGMbna', '94W4cf0CMSgymY1uoRiX', 'F6nGuJbivpy6qJE45XFS', 'vzp1VWf0thhcmt2UXGOY', '4ClinlRko5CbUgYm5jsb',
  'g7B5PNoscIXomLNUmHAb', '9kBSa5emtWArU7U0792v', 'AUNrRkV0usLe4yD7tEOW',
  'lvQdCgwZfBuOzxyV5pxu', 'lcMyyd2HUfFzxdCaC4Ta', 'NE7AIW5DoJ7lUosXV2KR', 'gD1IexrzCvsXPHUuT0s3', 'QITiGyM4owEZrBEf0QV8',
  'JGnWZj684pcXmK2SxYIv', 'RGymW84CSmfVugnA5tvA', 'NOWYzprzTwfZQqU76pBX', 'Jbte7ht1CqapnZvc4KpK', '0ptCJp0xgdabdcpVtCB5',
  '8jHHF8rMqMlg8if2mOUe', 'tOuLUAIdXShmWH7PEUrU', 'XTa3iQyMA6f1qrI4F6kZ', '6FXyooAOTqUK8m2HWm32', '6fZce9LFNG3iEITDfqZZ',
  'S87WJpstXs0Ge2ukRiXJ', '1eHrpOW5l98cxiSRjbzJ', 'uC9VI5XrTxXRNlCzGSKR', 'NkpT2jezTenCDRKHkWiX', 'GDzHdQOi6jjf8zaXhCYD',
  'hq1SDzCP9HutY7Ea9PAW', 'YjESejviApN7SHrbfnA2', '8PfKHL4nZToWC3pbz9U9', 'O2KReOFLpoR65nz6C9Se', 's2LjOZIlsH2Yu4p6MtAK',
  'EUojVLG1QfxaqqH4ce6s', '62qGOOI927DEYwOVyfbC', 'RILOU7YmBhvwJGDGjNmP', 'p2Wol3C7j3rHbfOrbL18', '9oWKy782oltLmeuOUdq7',
  'V4hbKpM9VBIJ9lKaWBjM', 'MTAejQCmgXMzsj4Dgq5O', 'woJb39z6DzSDNXoKKEnJ', '6qkrzTbAj75WW5U8X5mB', '0ArNnoIAWKlT4WweaVMY',
  'G3EZ8O36A0x9lmeOtr0f', 'ZjAPD4f11zlnEnZpKDgo', 'YxbjaPemDJV2xlfvkiIG', 'ML7jGRDg4E9hIl5qEm1Z', 'CYR0HqHoZAUmoZsLWPob',
  '1wzJ0Fr9SDexsF2IsKU4', 'aTTiK3YzK3dXETpuDE2h', 'Nh2zY9kknu6z4pZy6FhD', 'DTGwzA4YLrWB1FAT6Uas', 'NdHRjGnnDKGnnm2c19le',
  'GnDrTQvdzZ7wqAKfLzVQ', 'mr1ubFaLs5xVrh1EqWtc', 'g1G73EpCIdK4HUyDiLYF', 'urE3OJfJRxJuk9kAMN0Y', '5XgfKMHL4qnyg2mabE5t',
  'UFDAUkGzdLAEJlINT3Fx', 'oUCSlKjkoFDoKamPHpAV', 'fEtpdogpDkBrq53KdupV', '0lp4RIz96WD1RUtvEu3Q', 'oae6GCCzwoEbfc5FHdEu',
  'TZ3pgF19H1pelFonL8Zq', 'w3aQQZqtgGo2o2fsmvQ2', 'A26KfvFuSKaMzhhYkSlQ', 'rnJZLKxtlBZt77uIED10', 'GYIFzZqrrlcE48raxPZg',
  'rQOBu7YxCDxGiFdTm28w', '8FuuqoKHuM48hIEwni5e', '5ON5Fnz24cnOozEQfGAm', 'zYD0xJl1ponKr8TwFBmJ', '75JSsQU5gqeYrT6IVFDv',
  'MEuFCMd6dNJqQaLoEa8r', 'MaM4vxmqWxP0xmLoyjXl', 'nuuc5IxOF8nXjwigOQWK', 'PBHwEnXdzx0yfhIO2UCH', 'AZzja2JCoYeMe9vDQBll',   // Hebrew
  'ycdKCM2Fj0Us7dTwCGoM', 'uNsWM1StCcpydKYOjKyu', 'gIfqD5jrnhkFu8ENVbXC', 'YSabzCJMvEHDduIDMdwV', 'gHu9GtaHOXcSqFTK06ux', 'C5sH6vPhsC46AKaQmXXJ', '4Ct5uMEndw4cJ7q0Jx0l', 'pSuPcYPRhKrCEH0xQhRU', '6YKajEZO7fjiakslxwff', '2Yg0KQ858zsEJOsoPmT2', 'jUjRbhZWoMK4aDciW36V', 'ugVysa6SU3kBjf7zmeSV', '4xkUqaR9MYOJHoaC1Nak', 'BRY5wALXFkJsxVM6sEOH', '4RklGmuxoAskAbGXplXN', '8X97zFR9k9pK2xyFI7Nr', 'xoV6iGVuOGYHLWjXhVC7', 'OfGMGmhShO8iL9jCkXy8', 'ISDDl0xPNLMD73L5PQj4', 'Nx71NdDPCA3mcaxfmnWj', 'JLMqv5lKEDYQ41t8jcST', 'dlbXHgJnwobU5JdZ8F5M', '7qBNUtXRGP0jPi0H4r8k', 'hIvt4L9VXpeewKZtybZ7', 'SrEXuatZsaPiMUKtNYnc', 'vUmLiNBm6MDcy1NUHaVr', '5K3IO0HfV3wfSKco8b31', 'ESapivUCtGNuYKDCwzcI', 'xZp4zaaBzoWhWxxrcAij', 'PmGnwGtnBs40iau7JfoF']);

// Kokoro has one voice per language: the French one is a woman, the others are picked to be clear and steady
const KOKORO = { fr: 'ff_siwis', en: 'bm_george', es: 'em_alex', it: 'im_nicola', pt: 'pm_alex', hi: 'hm_omega', ja: 'jm_kumo', zh: 'zm_yunxi' };

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });
  // { kokoro, text, lang }: one sentence spoken by Kokoro (open source voice, hosted at DeepInfra), for the test of another voice in calls
  if (req.body?.kokoro) {
    const dk = process.env.DEEPINFRA_API_KEY; if (!dk) return res.status(503).json({ error: 'no_key' });
    const text = String(req.body.text || '').replace(/\s+/g, ' ').trim().slice(0, 600); if (!text) return res.status(400).json({ error: 'no_text' });
    const voice = KOKORO[String(req.body.lang || '').slice(0, 2)] || KOKORO.en, speed = Math.max(0.7, Math.min(1.3, +req.body.speed || 1));
    try {
      const r = await fetch('https://api.deepinfra.com/v1/openai/audio/speech', { method: 'POST', headers: { Authorization: 'Bearer ' + dk, 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: 'hexgrad/Kokoro-82M', input: text, voice, response_format: 'mp3', speed }) });
      if (!r.ok) return res.status(502).json({ error: `kokoro ${r.status}`, detail: (await r.text()).slice(0, 200) });
      res.setHeader('Content-Type', r.headers.get('content-type') || 'audio/mpeg'); res.setHeader('Cache-Control', 'no-store');
      return res.status(200).send(Buffer.from(await r.arrayBuffer()));
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  // { gtts, text, voice, lite }: one go of speech by Google's Gemini speech models, to compare: a single voice that speaks every language
  if (req.body?.gtts) {
    const gk = process.env.GEMINI_API_KEY; if (!gk) return res.status(503).json({ error: 'no_key' });
    const text = String(req.body.text || '').replace(/[<>]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 900); if (!text) return res.status(400).json({ error: 'no_text' });
    const voiceName = /^[A-Za-z]{3,24}$/.test(req.body.voice || '') ? req.body.voice : 'Puck', model = req.body.lite ? 'gemini-3.8-flash-lite-tts' : 'gemini-3.8-flash-tts';
    try {
      const r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, { method: 'POST', headers: { 'x-goog-api-key': gk, 'Content-Type': 'application/json' },
        body: JSON.stringify({ contents: [{ parts: [{ text }] }], generationConfig: { responseModalities: ['AUDIO'], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName } } } } }) });
      if (!r.ok) return res.status(502).json({ error: `gemini ${r.status}`, detail: (await r.text()).slice(0, 300) });
      const part = ((((await r.json()).candidates || [])[0] || {}).content || {}).parts?.find(x => x.inlineData), pcm = Buffer.from(part?.inlineData?.data || '', 'base64');
      if (!pcm.length) return res.status(502).json({ error: 'gemini empty' });
      const rate = +(/rate=(\d+)/.exec(part.inlineData.mimeType || '') || [])[1] || 24000, h = Buffer.alloc(44);   // raw sound comes back: a WAV header is put in front so that the browser can play it
      h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(rate, 24); h.writeUInt32LE(rate * 2, 28); h.writeUInt16LE(2, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
      res.setHeader('Content-Type', 'audio/wav'); res.setHeader('Cache-Control', 'no-store');
      return res.status(200).send(pcm.subarray(0, 4).toString('latin1') === 'RIFF' ? pcm : Buffer.concat([h, pcm]));   // already a WAV file: sent as it is
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  // { iwtts, text, voice, nat }: one sentence with the tutor's Inworld voice. nat is the learner's language when the sentence is in it, so that it is said like a native.
  if (req.body?.iwtts) {
    const ik = process.env.INWORLD_TTS_KEY || process.env.INWORLD_API_KEY;   // a key allowed to make speech alone, when the main one is for live calls only if (!ik) return res.status(503).json({ error: 'no_key' });
    const nat = /^[a-z]{2}-[A-Z]{2}$/.test(req.body.nat || '') ? req.body.nat : '', tidy = x => String(x || '').replace(/[<>]/g, ' ').replace(/\s+/g, ' ').trim();
    // parts: the sentences of one go, each marked as being in the learner's language or not, so that the whole is said by one voice
    const parts = Array.isArray(req.body.parts) ? req.body.parts.slice(0, 6).map(x => ({ t: tidy(x && x.t), n: !!(x && x.n) })).filter(x => x.t) : [{ t: tidy(req.body.text), n: !!nat }];
    const raw = parts.map(x => x.n && nat ? `<lang lang="${nat}">${x.t}</lang>` : x.t).join(' ').slice(0, 900); if (!raw) return res.status(400).json({ error: 'no_text' });
    const voiceId = /^[\w-]{3,80}$/.test(req.body.voice || '') ? req.body.voice : '';
    if (!voiceId) return res.status(400).json({ error: 'no_voice' });
    try {
      const r = await fetch('https://api.inworld.ai/tts/v1/voice', { method: 'POST', headers: { Authorization: `Basic ${ik}`, 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: raw, voiceId, modelId: 'inworld-tts-2', audioConfig: { audioEncoding: 'MP3', speakingRate: Math.max(0.7, Math.min(1.3, +req.body.speed || 1)) }, ...(req.body.lips ? { lipsyncConfig: {} } : {}) }) });
      if (!r.ok) return res.status(502).json({ error: `inworld ${r.status}`, detail: (await r.text()).slice(0, 200) });
      const d = await r.json(); res.setHeader('Cache-Control', 'no-store');
      // lips: the mouth shapes of the sentence and their times come back with the sound, so that a drawn mouth can follow them exactly
      if (req.body.lips) { const la = (d.timestampInfo || {}).lipsyncAlignment || {}; return res.status(200).json({ audio: d.audioContent || '', vis: { v: la.visemes || [], s: la.visemeStartTimeSeconds || [], e: la.visemeEndTimeSeconds || [] } }); }
      res.setHeader('Content-Type', 'audio/mpeg');
      return res.status(200).send(Buffer.from(d.audioContent || '', 'base64'));
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  const key = process.env.ELEVENLABS_API_KEY;
  if (!key) return res.status(503).json({ error: 'no_key' });
  // { listen }: a few seconds of the learner's voice, returned as text (the word of the day, in the apps, where the browser cannot recognise speech itself)
  if (req.body?.listen) {
    try {
      const buf = Buffer.from(String(req.body.listen), 'base64');
      if (!buf.length || buf.length > 700000) return res.status(400).json({ error: 'bad_audio' });
      const mime = /^audio\/[\w.+-]+/.test(req.body.mime || '') ? String(req.body.mime).split(';')[0] : 'audio/mp4';
      const form = new FormData();
      form.append('model_id', 'scribe_v1'); form.append('file', new Blob([buf], { type: mime }), 'word.' + (mime.includes('webm') ? 'webm' : 'm4a'));
      if (/^[a-z]{2}$/.test(req.body.lang || '')) form.append('language_code', req.body.lang);
      const r = await fetch(`${API}/v1/speech-to-text`, { method: 'POST', headers: { 'xi-api-key': key }, body: form });
      if (!r.ok) return res.status(502).json({ error: `stt ${r.status}` });
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).json({ text: String((await r.json()).text || '').slice(0, 200) });
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  const text = String(req.body?.text ?? '').trim().slice(0, req.body?.live ? 600 : 400);
  if (!text) return res.status(400).json({ error: 'Empty text' });
  const speed = Math.min(1.2, Math.max(0.7, Number(req.body?.speed) || 1));
  try {
    const voice = VOICES.has(req.body?.voice) ? req.body.voice : VOICE;
    const r = await fetch(`${API}/v1/text-to-speech/${voice}?output_format=mp3_44100_64`, {
      method: 'POST',
      headers: { 'xi-api-key': key, 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, model_id: 'eleven_flash_v2_5', voice_settings: { speed }, ...(req.body?.live && /^[a-z]{2}$/.test(req.body.lang || '') ? { language_code: req.body.lang } : {}) }),   // in a call, each sentence is said in its own language
    });
    if (!r.ok) return res.status(r.status).json({ error: (await r.text()).slice(0, 300) });
    res.setHeader('Content-Type', 'audio/mpeg');
    res.setHeader('Cache-Control', req.body?.live ? 'no-store' : 'public, max-age=86400');
    return res.status(200).send(Buffer.from(await r.arrayBuffer()));
  } catch (e) {
    return res.status(500).json({ error: e.message });
  }
}
