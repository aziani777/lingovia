// Shared helpers for accounts, minutes and payment. Files starting with "_" are not routes.
// Accounts live in Supabase, subscriptions in Stripe. Without their keys the app runs as before: no accounts, no limits.
export const SB_URL = process.env.SUPABASE_URL || 'https://theucoiqbndpqaqqqnvy.supabase.co';
const SB_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const STRIPE = process.env.STRIPE_SECRET_KEY;
export const accountsOn = () => !!SB_KEY;
export const paymentOn = () => !!STRIPE;

// Minutes included in each offer. free: once, for good. Paid: per billing month.
export const PLANS = {
  free: { minutes: 10 },
  annuel: { minutes: 90, lookup: 'lingovia_annuel', name: 'Lingovia Annuel', cents: 11999, interval: 'year' },
  mensuel: { minutes: 90, lookup: 'lingovia_mensuel', name: 'Lingovia Mensuel', cents: 1499, interval: 'month' },
  intensif: { minutes: 200, lookup: 'lingovia_intensif', name: 'Lingovia Intensif', cents: 2499, interval: 'month' },
  intensif_an: { minutes: 200, lookup: 'lingovia_intensif_annuel', name: 'Lingovia Intensif Annuel', cents: 23999, interval: 'year' },
  essentiel: { minutes: 90, lookup: 'lingovia_essentiel', name: 'Lingovia Essentiel', cents: 1299, interval: 'month' },   // earlier offer, kept for anyone who took it
};
// New subscribers start with a free trial: a few days, and a share of the minutes.
// Extra minutes bought once, on top of any offer. They do not expire and are used only when the month's minutes are gone.
export const PACKS = {
  p5: { cents: 500, minutes: 25 }, p10: { cents: 1000, minutes: 55 }, p20: { cents: 2000, minutes: 120 },
  p50: { cents: 5000, minutes: 320 }, p100: { cents: 10000, minutes: 700 },
};
export const TRIAL = { days: 7, minutes: 30 };
export const TRIAL_SECONDS = 180;   // first call, before any account exists

const sbHeaders = extra => ({ apikey: SB_KEY, Authorization: `Bearer ${SB_KEY}`, 'Content-Type': 'application/json', ...extra });

// Who is calling? Reads the Supabase session token sent by the app.
export async function userOf(req) {
  const m = /^Bearer (.+)$/.exec(req.headers.authorization || '');
  if (!m || !SB_KEY) return null;
  const r = await fetch(`${SB_URL}/auth/v1/user`, { headers: { apikey: SB_KEY, Authorization: `Bearer ${m[1]}` } });
  if (!r.ok) return null;
  const u = await r.json();
  return u && u.id ? { id: u.id, email: u.email } : null;
}

// Tiny PostgREST client (service role: bypasses row level security, so it must never reach the browser)
export async function db(path, { method = 'GET', body, prefer } = {}) {
  const r = await fetch(`${SB_URL}/rest/v1/${path}`, { method, headers: sbHeaders(prefer ? { Prefer: prefer } : {}), body: body ? JSON.stringify(body) : undefined });
  if (!r.ok) throw new Error(`db ${r.status}: ${(await r.text()).slice(0, 200)}`);
  return r.status === 204 ? null : r.json().catch(() => null);
}

export async function stripe(path, params, method = params ? 'POST' : 'GET') {
  const body = params ? new URLSearchParams(params).toString() : undefined;
  const r = await fetch(`https://api.stripe.com/v1/${path}`, { method, headers: { Authorization: `Bearer ${STRIPE}`, 'Content-Type': 'application/x-www-form-urlencoded' }, body });
  const j = await r.json();
  if (!r.ok) throw new Error(`stripe ${r.status}: ${j.error && j.error.message}`);
  return j;
}

export async function profileOf(user) {
  const rows = await db(`profiles?id=eq.${user.id}&select=*`);
  if (rows && rows[0]) return rows[0];
  const made = await db('profiles', { method: 'POST', body: { id: user.id }, prefer: 'return=representation' });
  return made[0];
}

// The learner's current offer, read from Stripe each time (no webhook to keep in sync).
export async function planOf(profile) {
  if (!STRIPE || !profile.stripe_customer) return { plan: 'free', since: null, canTrial: true };
  const subs = await stripe(`subscriptions?customer=${profile.stripe_customer}&status=all&limit=5&expand[]=data.items.data.price`);
  const sub = (subs.data || []).find(s => s.status === 'active' || s.status === 'trialing' || s.status === 'past_due');
  if (!sub) return { plan: 'free', since: null, canTrial: !(subs.data || []).length };
  const item = sub.items.data[0], key = item.price.lookup_key;
  const plan = Object.keys(PLANS).find(p => PLANS[p].lookup === key) || 'mensuel';
  const start = item.current_period_start || sub.current_period_start, end = item.current_period_end || sub.current_period_end;
  // Minutes are counted month by month, also on a yearly offer: find the month we are in since the period began.
  const from = new Date(start * 1000), now = Date.now();
  for (let k = 1; k < 13; k++) { const nx = new Date(start * 1000); nx.setUTCMonth(nx.getUTCMonth() + k); if (nx.getTime() > now) break; from.setTime(nx.getTime()); }
  return { plan, trial: sub.status === 'trialing', since: from.toISOString(), renews: new Date(end * 1000).toISOString(), ending: !!sub.cancel_at_period_end, canTrial: false };
}

// Call lengths come from ElevenLabs, not from the browser: fill in the calls that have ended since last time.
async function settle(userId) {
  const key = process.env.ELEVENLABS_API_KEY;
  const open = await db(`calls?user_id=eq.${userId}&verified=is.false&select=id,conversation_id,started_at,seconds&order=id.desc&limit=10`);
  await Promise.all((open || []).map(async c => {
    try {
      const r = await fetch(`https://api.elevenlabs.io/v1/convai/conversations/${c.conversation_id}`, { headers: { 'xi-api-key': key } });
      if (r.ok) {
        const j = await r.json();
        if (j.status === 'done' || j.status === 'failed') return db(`calls?id=eq.${c.id}`, { method: 'PATCH', body: { seconds: (j.metadata && j.metadata.call_duration_secs) || 0, verified: true } });
      }
      // never found after a day: keep what the app reported and stop asking
      if (Date.now() - new Date(c.started_at).getTime() > 864e5) return db(`calls?id=eq.${c.id}`, { method: 'PATCH', body: { verified: true } });
    } catch {}
  }));
}

// Accounts that always have minutes: the demo account given to the app stores' reviewers, and any other listed in LINGOVIA_GUESTS.
const GUESTS = (process.env.LINGOVIA_GUESTS || 'demo@lingovia.ai').toLowerCase().split(',').map(x => x.trim()).filter(Boolean);

export async function usageOf(user, profile) {
  if (GUESTS.includes(String(user.email || '').toLowerCase())) return { plan: 'intensif', guest: true, usedSeconds: 0, totalSeconds: 12000, leftSeconds: 12000 };
  await settle(user.id);
  const p = await planOf(profile);
  const from = p.since ? `&started_at=gte.${encodeURIComponent(p.since)}` : '';
  const rows = await db(`calls?user_id=eq.${user.id}${from}&select=seconds`);
  const used = (rows || []).reduce((a, c) => a + (c.seconds || 0), 0);
  const total = (p.trial ? TRIAL.minutes : PLANS[p.plan].minutes) * 60;
  const b = await bonusOf(profile, Math.max(0, used - total), p.since || 'free');
  // bought minutes already spent in this period count as part of what the period allowed
  return { ...p, usedSeconds: used, totalSeconds: total, bonusSeconds: b.left, leftSeconds: Math.max(0, total + b.spentNow - used) + b.left };
}
// Bought minutes. What was bought is read from Stripe (paid one-off checkouts); what was spent is kept on the Stripe
// customer, so no extra table is needed. over: seconds used beyond the offer in the current period (period: its key).
export async function bonusOf(profile, over, period) {
  if (!STRIPE || !profile.stripe_customer) return { left: 0, spentNow: 0 };
  try {
    const id = profile.stripe_customer;
    const [cus, ses] = await Promise.all([stripe(`customers/${id}`), stripe(`checkout/sessions?customer=${id}&status=complete&limit=100`)]);
    const bought = (ses.data || []).filter(s => s.mode === 'payment' && s.payment_status === 'paid' && s.metadata && s.metadata.kind === 'topup').reduce((a, s) => a + (+s.metadata.seconds || 0), 0);
    const m = cus.metadata || {}; let spent = +m.bonus_used || 0, now = m.bonus_period === period ? +m.bonus_period_used || 0 : 0;
    const charge = Math.min(Math.max(0, over - now), Math.max(0, bought - spent));
    if (charge > 0 || (bought && m.bonus_period !== period)) { spent += charge; now += charge;
      await stripe(`customers/${id}`, { 'metadata[bonus_used]': String(spent), 'metadata[bonus_period]': String(period), 'metadata[bonus_period_used]': String(now) }); }
    return { left: Math.max(0, bought - spent), spentNow: now };
  } catch (e) { console.error('bonus', e); return { left: 0, spentNow: 0 }; }
}

// What each level allows: vocabulary, sentence length and grammar. Same text as window.LEVEL_GUIDE in langs.js.
export const LEVELS = ['A0', 'A1', 'A2', 'B1', 'B2', 'C1', 'C2'];
export const LEVEL_GUIDE = {
  "A0": "Complete beginner: knows nothing yet. Vocabulary: only greetings, yes/no, please/thank you, their name, and the few words of today's lesson. Sentences: single words and fixed chunks of 2 to 4 words (\"Hello\", \"My name is...\", \"A coffee, please\"). Present tense only, no past, no future, no subordinate clauses, no idioms. One new phrase at a time, repeated often.",
  "A1": "Beginner. Vocabulary: about 500 very common words (family, food, numbers, time, places, everyday objects). Sentences: 4 to 7 words, one clause, present tense, simple questions and negation, \"I would like\", \"there is\". Past and future only as a few fixed phrases. No idioms, no complex connectors.",
  "A2": "Elementary. Vocabulary: about 1,000 to 1,500 common words. Sentences: up to about 10 words, two simple clauses joined by and, but, because. Simple past, near future, modal verbs (can, must, want), comparisons, frequency. Concrete everyday topics only. Very few idioms.",
  "B1": "Intermediate. Vocabulary: about 2,500 words. Connected sentences: all the main tenses, relative clauses, simple conditional (if), giving an opinion with a reason, telling a story in order. Familiar topics, work, travel, plans. Common everyday expressions are fine.",
  "B2": "Upper intermediate. Vocabulary: about 4,000 to 5,000 words, including abstract ones. Longer, well linked sentences: hypotheticals, passive, reported speech, contrast and concession. Arguing for and against, nuance, natural speed, common idioms.",
  "C1": "Advanced. Wide vocabulary (8,000 words and more), precise and idiomatic. Complex sentences, shifts of register, implicit meaning, professional and academic subjects, abstract discussion. Corrections focus on precision: collocations, register, small unnatural turns.",
  "C2": "Mastery, close to an educated native speaker. Any subject, at natural speed, with humour, cultural references, rare idioms, rhetorical style. Corrections only on the finest points: nuance, style, the most natural choice among correct ones."
};
export const levelGuide = lv => LEVEL_GUIDE[String(lv || '').slice(0, 2)] || LEVEL_GUIDE.A1;
