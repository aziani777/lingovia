import crypto from 'node:crypto';
// Hands out a short-lived token for one realtime voice call with the tutor.
import { accountsOn, userOf, profileOf, usageOf, TRIAL_SECONDS } from './_lib.js';
import { PROMPT, PROMPT_LIVE } from './_prompt.js';

const API = 'https://api.elevenlabs.io';
// Production keeps its own agent. Preview deployments (branches) talk to a staging agent,
// so work in progress on the tutor's instructions never reaches real learners.
const PROD = process.env.ELEVENLABS_AGENT_ID || 'agent_8601m80jeex9ftjbzm5wceybjrje';
const STAGING = process.env.ELEVENLABS_AGENT_ID_STAGING || 'agent_6901m81e19gkfj78wtj2qdr6yyed';
const AGENT = process.env.VERCEL_ENV === 'production' ? PROD : STAGING;

// The model behind the tutor on the second voice engine. ?brain=openai or ?brain=claude in the app picks another one, to compare by ear.
const LIVE = { g4: 'gemini-4-live', g38: 'gemini-3.8-live' };
const BRAINS = { gemini: 'google-ai-studio/gemini-3.5-flash-lite', gemini2: 'google-ai-studio/gemini-2.5-flash-lite', openai: 'openai/gpt-5.4-nano', claude: 'anthropic/claude-haiku-5-5', sonnet: 'anthropic/claude-sonnet-5', haiku45: 'anthropic/claude-haiku-4-5-20251001', mistral: 'mistral/mistral-small-latest', grok: 'xai/grok-4.20-non-reasoning', glm: 'inworld/models/GLM-5.3-Flash', qwen: 'inworld/models/qwen4-35b-a3b', kimi: 'deepinfra/moonshotai/Kimi-K2.6' };

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });
  // a short technical report at the end of a call on the second voice engine (kinds of events and errors, never what was said)
  if (req.body && req.body.log) { console.log('iwlog', JSON.stringify(req.body.log).slice(0, 3000)); return res.status(204).end(); }
  const key = process.env.ELEVENLABS_API_KEY, want = req.body && req.body.engine, engine = want === 'livekit' && process.env.LIVEKIT_URL && process.env.LIVEKIT_API_KEY && process.env.LIVEKIT_API_SECRET ? 'livekit' : want === 'gemini' && process.env.GEMINI_API_KEY ? 'gemini' : want === 'inworld' && process.env.INWORLD_API_KEY ? 'inworld' : 'elevenlabs';
  if (engine === 'elevenlabs' && !key) return res.status(503).json({ error: 'no_key' });
  // With accounts on, a call needs minutes: a signed-in learner with time left, or the very first discovery call.
  let maxSeconds = null;
  if (accountsOn()) {
    try {
      const user = await userOf(req);
      if (user) {
        const u = await usageOf(user, await profileOf(user));
        if (u.leftSeconds < 20) return res.status(402).json({ error: 'quota', plan: u.plan });
        maxSeconds = u.leftSeconds;
      } else if (req.body && req.body.trial) maxSeconds = TRIAL_SECONDS;
      else return res.status(401).json({ error: 'login' });
    } catch (e) { console.error('quota check failed, letting the call through', e); }
  }
  // The fourth engine: our own tutor on LiveKit (listening, end of turn, Claude, the tutor's voice). The browser joins a room made for this call, with a pass signed here; the tutor is sent to that room.
  if (engine === 'livekit') {
    try {
      const b64 = o => Buffer.from(JSON.stringify(o)).toString('base64url'), now = Math.floor(Date.now() / 1000), id = crypto.randomBytes(9).toString('base64url');
      const head = b64({ alg: 'HS256', typ: 'JWT' }), body = b64({ iss: process.env.LIVEKIT_API_KEY, sub: 'learner-' + id, nbf: now - 10, exp: now + Math.min(3600, (maxSeconds || 1800) + 300),
        video: { room: 'call-' + id, roomJoin: true, canPublish: true, canSubscribe: true, canPublishData: true }, roomConfig: { agents: [{ agentName: 'lingovia-tutor' }] } });
      const token = `${head}.${body}.` + crypto.createHmac('sha256', process.env.LIVEKIT_API_SECRET).update(`${head}.${body}`).digest('base64url');
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).json({ engine, url: process.env.LIVEKIT_URL, token, prompt: req.body.brain === 'full' ? PROMPT : PROMPT_LIVE, maxSeconds });   // the short instructions: a quicker and cheaper answer at every turn
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  // The third engine, to compare: Google's live model. The browser connects to it directly with a token that works once and for a short time.
  if (engine === 'gemini') {
    try {
      const at = ms => new Date(Date.now() + ms).toISOString().replace(/\.\d+Z$/, 'Z');
      const t = await fetch('https://generativelanguage.googleapis.com/v1beta/auth_tokens', { method: 'POST', headers: { 'x-goog-api-key': process.env.GEMINI_API_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({ uses: 80, expireTime: at(35 * 60000), newSessionExpireTime: at(32 * 60000) }) });   // the app renews its line many times in a call, to keep the cost down   // two uses: the app connects a second time with plainer settings if the first set is refused
      if (!t.ok) return res.status(502).json({ error: `gemini ${t.status}` });
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).json({ engine, token: (await t.json()).name, model: 'models/' + (LIVE[req.body.brain] || LIVE.g4), prompt: req.body.brain === 'full' ? PROMPT : PROMPT_LIVE, maxSeconds });
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  // The second voice engine (far cheaper per minute): the browser talks to it directly over WebRTC with a short-lived token minted here.
  if (engine === 'inworld') {
    try {
      const H = { Authorization: `Basic ${process.env.INWORLD_API_KEY}`, 'Content-Type': 'application/json' };
      const [t, ice] = await Promise.all([
        fetch('https://api.inworld.ai/v1/sessionTokens/token:generate', { method: 'POST', headers: H, body: '{}' }),
        fetch('https://api.inworld.ai/v1/realtime/ice-servers', { headers: H }).then(r => r.ok ? r.json() : {}).catch(() => ({})),
      ]);
      if (!t.ok) return res.status(502).json({ error: `inworld ${t.status}` });
      res.setHeader('Cache-Control', 'no-store');
      return res.status(200).json({ engine, token: (await t.json()).token, ice: ice.ice_servers || [], url: 'https://api.inworld.ai/v1/realtime/calls',
        model: BRAINS[req.body.brain] || process.env.INWORLD_MODEL || BRAINS.claude, prompt: PROMPT, maxSeconds });
    } catch (e) { return res.status(500).json({ error: e.message }); }
  }
  try {
    const get = async path => {
      const r = await fetch(`${API}${path}?agent_id=${AGENT}`, { headers: { 'xi-api-key': key } });
      if (!r.ok) throw Object.assign(new Error(await r.text()), { status: r.status });
      return r.json();
    };
    const [t, s] = await Promise.allSettled([get('/v1/convai/conversation/token'), get('/v1/convai/conversation/get-signed-url')]);
    if (t.status !== 'fulfilled' && s.status !== 'fulfilled') {
      return res.status(t.reason?.status || 502).json({ error: String(t.reason?.message || 'upstream').slice(0, 300) });
    }
    res.setHeader('Cache-Control', 'no-store');
    return res.status(200).json({ token: t.value?.token || null, signedUrl: s.value?.signed_url || null, maxSeconds });
  } catch (e) {
    return res.status(500).json({ error: e.message });
  }
}
