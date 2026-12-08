// Everything about the learner's account, in one route (the free Vercel plan limits the number of routes):
//   GET  /api/account                 who am I, which offer, minutes left, saved progress
//   PUT  /api/account                 save progress                      { state }
//   POST /api/account?do=call         a call started or ended            { conversationId, seconds? }
//   POST /api/account?do=checkout     start a subscription               { plan } -> { url }
//   POST /api/account?do=portal       manage or cancel the subscription  -> { url }
//   POST /api/account?do=delete       delete the account and everything stored about it
import { accountsOn, paymentOn, storeOn, userOf, profileOf, usageOf, db, stripe, PLANS, TRIAL, SB_URL, PACKS } from './_lib.js';

export default async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  if (!accountsOn()) return res.status(503).json({ error: 'accounts_off' });
  try {
    const user = await userOf(req);
    if (!user) return res.status(401).json({ error: 'login' });
    const profile = await profileOf(user), act = req.query.do;
    const origin = `https://${req.headers['x-forwarded-host'] || req.headers.host}`;

    if (req.method === 'GET') {
      const u = await usageOf(user, profile);
      return res.status(200).json({ id: user.id, email: user.email, ...u, payment: paymentOn(), storePay: storeOn(), state: profile.state || null, stateAt: profile.updated_at });
    }
    if (req.method === 'PUT') {
      const state = req.body && req.body.state;
      if (!state || typeof state !== 'object' || JSON.stringify(state).length > 400000) return res.status(400).json({ error: 'bad_state' });
      await db(`profiles?id=eq.${user.id}`, { method: 'PATCH', body: { state, updated_at: new Date().toISOString() } });
      return res.status(200).json({ ok: true });
    }
    if (req.method !== 'POST') return res.status(405).json({ error: 'Method not allowed' });

    if (act === 'call') {
      const id = String((req.body && req.body.conversationId) || '');
      if (!/^(conv|iw)_[A-Za-z0-9]{6,80}$/.test(id)) return res.status(400).json({ error: 'bad_call' });   // iw_: a call on the second voice engine
      const secs = Math.max(0, Math.min(7200, Math.round(+req.body.seconds || 0)));
      const have = await db(`calls?conversation_id=eq.${id}&select=id,user_id,verified`);
      if (!have.length) await db('calls', { method: 'POST', body: { user_id: user.id, conversation_id: id, seconds: secs } });
      else if (have[0].user_id === user.id && !have[0].verified && secs) await db(`calls?id=eq.${have[0].id}`, { method: 'PATCH', body: { seconds: secs } });
      return res.status(200).json({ ok: true });
    }
    if (act === 'delete') {
      // stop any subscription first, so nobody keeps paying for an account that no longer exists
      if (paymentOn() && profile.stripe_customer) {
        const subs = await stripe(`subscriptions?customer=${profile.stripe_customer}&status=all&limit=10`);
        for (const sub of subs.data || []) if (!['canceled', 'incomplete_expired'].includes(sub.status)) await stripe(`subscriptions/${sub.id}`, undefined, 'DELETE');
      }
      // removing the user also removes their profile and call records (the tables reference it with "on delete cascade")
      const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
      const r = await fetch(`${SB_URL}/auth/v1/admin/users/${user.id}`, { method: 'DELETE', headers: { apikey: key, Authorization: `Bearer ${key}` } });
      if (!r.ok) throw new Error(`delete ${r.status}: ${(await r.text()).slice(0, 200)}`);
      return res.status(200).json({ ok: true });
    }
    if (!paymentOn()) return res.status(503).json({ error: 'payment_off' });

    let customer = profile.stripe_customer;
    if (!customer) {
      customer = (await stripe('customers', { email: user.email, 'metadata[user_id]': user.id })).id;
      await db(`profiles?id=eq.${user.id}`, { method: 'PATCH', body: { stripe_customer: customer } });
    }
    if (act === 'checkout') {
      const plan = PLANS[req.body && req.body.plan];
      if (!plan || !plan.lookup) return res.status(400).json({ error: 'bad_plan' });
      // The offer is created in Stripe the first time someone picks it, so there is nothing to set up by hand there.
      const prices = await stripe(`prices?lookup_keys[]=${plan.lookup}&active=true`);
      const price = prices.data[0] || await stripe('prices', { currency: 'eur', unit_amount: String(plan.cents), 'recurring[interval]': plan.interval || 'month', lookup_key: plan.lookup, 'product_data[name]': plan.name });
      // first subscription for this customer: it starts with the free trial
      const before = await stripe(`subscriptions?customer=${customer}&status=all&limit=1`);
      const trial = (before.data || []).length ? {} : { 'subscription_data[trial_period_days]': String(TRIAL.days) };
      const s = await stripe('checkout/sessions', { mode: 'subscription', customer, ...trial, 'line_items[0][price]': price.id, 'line_items[0][quantity]': '1',
        success_url: `${origin}/app?paid=1`, cancel_url: `${origin}/app?paid=0`, locale: 'fr', allow_promotion_codes: 'true' });
      return res.status(200).json({ url: s.url });
    }
    if (act === 'topup') {
      const pack = PACKS[req.body && req.body.pack];
      if (!pack) return res.status(400).json({ error: 'bad_pack' });
      // a one-off payment: the minutes are read back from Stripe (see bonusOf), so there is nothing to record here
      const s = await stripe('checkout/sessions', { mode: 'payment', customer, 'line_items[0][quantity]': '1',
        'line_items[0][price_data][currency]': 'eur', 'line_items[0][price_data][unit_amount]': String(pack.cents),
        'line_items[0][price_data][product_data][name]': `Lingovia · ${pack.minutes} minutes`,
        'metadata[kind]': 'topup', 'metadata[seconds]': String(pack.minutes * 60), 'metadata[user_id]': user.id,
        success_url: `${origin}/app?paid=2`, cancel_url: `${origin}/app?paid=0`, locale: 'fr' });
      return res.status(200).json({ url: s.url });
    }
    if (act === 'portal') {
      const s = await stripe('billing_portal/sessions', { customer, return_url: `${origin}/app`, locale: 'fr' });
      return res.status(200).json({ url: s.url });
    }
    return res.status(400).json({ error: 'unknown' });
  } catch (e) {
    console.error('account', e);
    return res.status(500).json({ error: String(e.message || e).slice(0, 200) });
  }
}
