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
export const TRIAL = { days: 7 };   // a first subscription starts with a free week, with the full minutes of the offer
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

// Purchases made inside the iPhone and Android apps go through the stores, and are read from RevenueCat.
// Store product ids: the subscriptions use the same names as the Stripe lookup keys; packs are lingovia_minutes_<minutes>.
const RC = process.env.REVENUECAT_SECRET_KEY;
export const storeOn = () => !!RC;
export async function rcOf(userId) {
  if (!RC) return null;
  try {
    const r = await fetch(`https://api.revenuecat.com/v1/subscribers/${encodeURIComponent(userId)}`, { headers: { Authorization: `Bearer ${RC}` } });
    if (!r.ok) throw new Error(`revenuecat ${r.status}`);
    return (await r.json()).subscriber || null;
  } catch (e) { console.error('rc', e); return null; }
}
// Minutes are counted month by month, also on a yearly offer: find the month we are in since the period began.
function monthOf(startMs) {
  const from = new Date(startMs), now = Date.now();
  for (let k = 1; k < 13; k++) { const nx = new Date(startMs); nx.setUTCMonth(nx.getUTCMonth() + k); if (nx.getTime() > now) break; from.setTime(nx.getTime()); }
  return from.toISOString();
}
function storePlan(sub) {
  let best = null;
  for (const [id, x] of Object.entries((sub && sub.subscriptions) || {})) {
    const key = id.split(':')[0], plan = Object.keys(PLANS).find(p => PLANS[p].lookup === key), end = Date.parse(x.expires_date);
    if (!plan || !(end > Date.now()) || x.refunded_at) continue;
    if (!best || PLANS[plan].minutes > PLANS[best.plan].minutes) best = { plan, trial: x.period_type === 'trial', since: monthOf(Date.parse(x.purchase_date)), renews: new Date(end).toISOString(), ending: !!x.unsubscribe_detected_at, canTrial: false, store: x.store || 'store' };
  }
  return best;
}
const storeBought = sub => Object.entries((sub && sub.non_subscriptions) || {}).reduce((a, [id, list]) => { const m = /^lingovia_minutes_(\d+)$/.exec(id); return a + (m ? +m[1] * 60 * (list || []).length : 0); }, 0);

// The learner's current offer, read from Stripe (and the stores) each time: no webhook to keep in sync.
export async function planOf(profile, rc) {
  const free = { plan: 'free', since: null, canTrial: true };
  let web = free;
  if (STRIPE && profile.stripe_customer) {
    const subs = await stripe(`subscriptions?customer=${profile.stripe_customer}&status=all&limit=5&expand[]=data.items.data.price`);
    const sub = (subs.data || []).find(s => s.status === 'active' || s.status === 'trialing' || s.status === 'past_due');
    if (!sub) web = { plan: 'free', since: null, canTrial: !(subs.data || []).length };
    else {
      const item = sub.items.data[0], key = item.price.lookup_key;
      const plan = Object.keys(PLANS).find(p => PLANS[p].lookup === key) || 'mensuel';
      const start = item.current_period_start || sub.current_period_start, end = item.current_period_end || sub.current_period_end;
      return { plan, trial: sub.status === 'trialing', since: monthOf(start * 1000), renews: new Date(end * 1000).toISOString(), ending: !!sub.cancel_at_period_end, canTrial: false };
    }
  }
  return storePlan(rc) || web;
}

// Call lengths come from ElevenLabs, not from the browser: fill in the calls that have ended since last time.
async function settle(userId) {
  const key = process.env.ELEVENLABS_API_KEY;
  const open = await db(`calls?user_id=eq.${userId}&verified=is.false&select=id,conversation_id,started_at,seconds&order=id.desc&limit=10`);
  await Promise.all((open || []).map(async c => {
    try {
      // calls on the second voice engine have no record to check against: the length the app reported stands once the call is over
      if (String(c.conversation_id).startsWith('iw_')) { if (Date.now() - new Date(c.started_at).getTime() > 2 * 3600e3 || c.seconds) return db(`calls?id=eq.${c.id}`, { method: 'PATCH', body: { verified: true } }); return; }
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
  const rc = await rcOf(user.id);
  const p = await planOf(profile, rc);
  const from = p.since ? `&started_at=gte.${encodeURIComponent(p.since)}` : '';
  const rows = await db(`calls?user_id=eq.${user.id}${from}&select=seconds`);
  const used = (rows || []).reduce((a, c) => a + (c.seconds || 0), 0);
  const total = PLANS[p.plan].minutes * 60;          // the free week has the same minutes as the offer itself
  const b = await bonusOf(profile, Math.max(0, used - total), p.since || 'free', storeBought(rc), user);
  // bought minutes already spent in this period count as part of what the period allowed
  return { ...p, usedSeconds: used, totalSeconds: total, bonusSeconds: b.left, leftSeconds: Math.max(0, total + b.spentNow - used) + b.left };
}
// Bought minutes. What was bought is read from Stripe (paid one-off checkouts) and from the stores (extra); what was spent is kept on the Stripe
// customer, so no extra table is needed. over: seconds used beyond the offer in the current period (period: its key).
export async function bonusOf(profile, over, period, extra = 0, user) {
  if (!STRIPE) return { left: 0, spentNow: 0 };
  try {
    let id = profile.stripe_customer;
    if (!id) {
      if (!extra || !user) return { left: 0, spentNow: 0 };
      // minutes bought in a store, by someone who never paid on the site: they still need a place to keep the count
      id = (await stripe('customers', { email: user.email, 'metadata[user_id]': user.id })).id;
      await db(`profiles?id=eq.${user.id}`, { method: 'PATCH', body: { stripe_customer: id } }); profile.stripe_customer = id;
    }
    const [cus, ses] = await Promise.all([stripe(`customers/${id}`), stripe(`checkout/sessions?customer=${id}&status=complete&limit=100`)]);
    const bought = extra + (ses.data || []).filter(s => s.mode === 'payment' && s.payment_status === 'paid' && s.metadata && s.metadata.kind === 'topup').reduce((a, s) => a + (+s.metadata.seconds || 0), 0);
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
  "A0": "Complete beginner, below the first official level: knows nothing yet. Nothing can be assumed. Vocabulary: only greetings, yes and no, please and thank you, their name, and the few words of today's lesson. Sentences: single words and fixed chunks of 2 to 4 words (\"Hello\", \"My name is...\", \"A coffee, please\"). Present tense only, no past, no future, no subordinate clauses, no idioms. One new phrase at a time, repeated often.",
  "A1": "Breakthrough. Can use familiar everyday expressions and very basic phrases for concrete needs; can introduce themself and ask and answer simple questions about personal details (where they live, people they know, things they have), provided you speak slowly and clearly and help. Vocabulary: about 500 very common words. Sentences: 4 to 7 words, one clause, present tense, simple questions and negation, \"I would like\", \"there is\". Past and future only as a few fixed phrases. No idioms, no complex connectors.",
  "A2": "Waystage. Can handle simple, routine exchanges on familiar matters (family, shopping, places, work) and describe in simple terms their background, surroundings and immediate needs. Already knows greetings and introductions: do not teach them again. Vocabulary: about 1,000 to 1,500 common words. Sentences: up to about 10 words, two simple clauses joined by and, but, because. Simple past, near future, modal verbs (can, must, want), comparisons, frequency. Concrete everyday topics only. Very few idioms.",
  "B1": "Threshold, an independent speaker. Can deal with most situations met while travelling, join unprepared in conversation on familiar topics, describe experiences, events, hopes and plans, and briefly give reasons for opinions. Everyday survival language is acquired: never drill greetings, introductions or ordering. Vocabulary: about 2,500 words. Connected sentences: all the main tenses, relative clauses, simple conditional (if), telling a story in order. Common everyday expressions are fine.",
  "B2": "Vantage. Can interact with a degree of fluency and spontaneity that makes regular conversation with native speakers possible without strain for either side; can explain a viewpoint on a topical issue with the advantages and disadvantages of various options, on concrete and abstract subjects. Everything practical is acquired. Vocabulary: about 4,000 to 5,000 words, including abstract ones. Longer, well linked sentences: hypotheticals, passive, reported speech, contrast and concession. Natural speed, common idioms.",
  "C1": "Effective operational proficiency, an advanced and fluent speaker. Expresses ideas fluently and spontaneously without much obvious searching for words; uses the language flexibly and effectively for social, academic and professional purposes; understands implicit meaning; speaks in a clear, well structured and detailed way on complex subjects. Treat them as a fluent colleague, never as a student of the basics. Wide vocabulary (8,000 words and more), precise and idiomatic; complex sentences and shifts of register. What is left to gain: precision, collocations, register, the more natural turn of phrase.",
  "C2": "Mastery, close to an educated native speaker, effectively bilingual. Understands with ease virtually everything heard; expresses themself spontaneously, very fluently and precisely, differentiating finer shades of meaning even in the most complex situations; has a good command of idiomatic expressions and colloquialisms. Talk to them exactly as to a native speaker. What is left to gain: the finest points of nuance, style, humour and cultural reference."
};
export const levelGuide = lv => LEVEL_GUIDE[String(lv || '').slice(0, 2)] || LEVEL_GUIDE.A1;
