// The same model as src/rounds/model.py. tests/test_rounds.py checks that both give the same numbers.
export const RULES = ['none', 'random', 'distance', 'learned', 'all']
const rng = seed => { let s = Math.imul(seed, 2654435761) >>> 0; const u = () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ (s >>> 15), s | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }; return [u, () => { const a = u(), b = u(); return Math.sqrt(-2 * Math.log(1 - a)) * Math.cos(2 * Math.PI * b) }] }
export function draw(c, seed) {
  const [u, n] = rng(seed), per = Math.floor(c.homes / (c.blocks * c.floors)), fresh = u() < c.new_route, out = []
  for (let i = 0; i < c.homes; i++) out.push({ new: fresh, top: Math.floor(i / per) % c.floors === 0, weak: u() < c.weak_address, step: Math.max(45, c.step_s[0] + c.step_s[1] * n()), skip: u(), lie: u(), how: u(), batch: u(), far: u(), e: n(), f: n(), quick: u(), pick: u(), photo: u(), back: u(), complain: u() })
  return out
}
export const score = (w, o) => w[0] + w[1] * o.dist / 20 + (o.gap < 20 ? w[2] : 0) + (o.weak ? w[3] : 0) + (o.top ? w[4] : 0) + (o.new ? w[5] : 0) + w[6] * Math.max(0, o.behind) / 10
export function play(c, homes, rule = 'none', coef, line) {
  let t = 0; const s = c.skip, how = c.false_how
  return homes.map((h, i) => {
    const behind = (t - i * c.step_s[0]) / 60, z = s.base + s.behind_10min * Math.max(0, behind) / 10 + (h.new ? s.new_route : 0) + (h.weak ? s.weak_address : 0) + (h.top ? s.top_floor : 0), skipped = h.skip < 1 / (1 + Math.exp(-z))
    const o = { weak: h.weak, top: h.top, new: h.new, behind, photo: false, fixed: false, from: c.start + t / 60 }; let kind = 'ok', away = 6 * h.far, gap = h.step
    if (skipped && h.lie < c.false_tap) { if (h.how < how.from_last_door) { kind = 'last'; gap = 4 + 10 * h.quick; away = 12 + 30 * h.far } else if (h.how < how.from_last_door + how.from_gate) { kind = 'gate'; gap = 25 + 40 * h.quick; away = 30 + 40 * h.far } else kind = 'door' } else if (skipped) kind = 'told'; else if (h.batch < c.batch_tap) { gap = 4 + 10 * h.quick; away = 8 + 25 * h.far }
    t += kind === 'ok' || kind === 'door' ? h.step : Math.max(gap, 25)
    o.gap = gap; o.dist = Math.hypot(away + c.gps_error_m * h.e, c.gps_error_m * h.f); o.truth = kind
    const ask = kind !== 'told' && (rule === 'all' || (rule === 'random' && h.pick < line) || (rule === 'distance' && o.dist > line) || (rule === 'learned' && score(coef, o) > line))
    let state = kind === 'ok' ? 'ok' : kind === 'told' ? 'told' : 'wrong'
    if (ask) { o.photo = true; t += c.photo.seconds; if (state === 'wrong' && h.photo < (kind === 'door' ? c.photo.catches_wrong_door : c.photo.catches)) { t += c.return_trip.seconds; o.fixed = h.back < c.return_trip.success; state = o.fixed ? 'ok' : 'told' } }
    o.t = c.start + t / 60; if (state === 'ok' && o.t > c.deadline) state = 'late'; o.state = state; return o
  })
}
export const cut = (m, rule, share) => { if (rule === 'random') return share; const q = rule === 'learned' ? m.score_q : m.dist_q, x = (1 - share) * 200, k = Math.min(199, Math.floor(x)); return q[k] + (q[k + 1] - q[k]) * (x - k) }
export function compare(c, m, share, days) {
  return Object.fromEntries(RULES.map(rule => { const line = rule === 'none' || rule === 'all' ? null : cut(m, rule, share), t = { ok: 0, late: 0, told: 0, wrong: 0, photo: 0, minutes: 0 }; for (const h of days) { const r = play(c, h, rule, m.coef, line); for (const o of r) { t[o.state]++; if (o.photo) t.photo++ } t.minutes += r[r.length - 1].t - c.start } const n = days.length * c.homes / 1000; for (const k in t) t[k] /= k === 'minutes' ? days.length : n; return [rule, t] }))
}
