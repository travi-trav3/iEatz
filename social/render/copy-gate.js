// COPY GATE — brand copy rules as code. Run standalone or via diversity-gate.js (which runs it).
// Usage: node copy-gate.js <ledger or render batch>
// Reads every caption field (title, text, firstComment) and every rendered string (head, sub,
// body, seam, cap, method, slides...) through ledger.js. Fails on:
//   1. any em dash (U+2014), or an en dash (U+2013) used as a dash (anywhere but between digits)
//   2. "not X, it's Y" / "not X. It's Y" / "not X, but Y" (and the parallel "not by X, by Y")
//   3. (gone, Nov 2026) the two-beat aphorism cap: fragments are the voice now (F-007)
//   4. sentence-case violations in headlines: a capitalised word after the first that is not a
//      sentence start, the pronoun I, an acronym, or on copy-allowlist.txt
//   5. photoClaim: required on every photo post/slide, and at least one noun from it must
//      appear in the headline or caption (both strings are printed so the fix is obvious)
//   6. any phrase on ../feedback/banned-phrases.txt (operator feedback turned into a hard rule)
//   7. (F-004) `why` and `app` on every post; a thread whose replies never show the app
//   8. (F-005) a headline that opens with an instruction verb: warning
//   9. (F-006) a caption that reads as a recipe (three or more method verbs)
//  10. (F-005, as code from batches created 2026-10-30) a headline over eight words; sendthis exempt
//  11. (F-007) the hook type on every post (ledger `hook`, render `hookType`): problem | promise |
//      surprise, the column of the rationale table
//  12. (F-007) more than five hashtags; "verify for allergens" anywhere but the last line
// The rationale table it prints (why, app, hook, the headline read aloud) is read by a person
// before anything renders; "read aloud" means exactly that.
const fs = require('fs');
const path = require('path');
const { load, strip, headlineOf } = require('./ledger');
const { photosOf } = require('./doc');

const ALLOW = fs.readFileSync(path.join(__dirname, 'copy-allowlist.txt'), 'utf8')
  .split('\n').map(l => l.replace(/#.*/, '').trim()).filter(Boolean).sort((a, b) => b.length - a.length);

// One phrase or /regex/ per line; "# F-003" comments name the feedback rule it came from.
const BANNED = (() => {
  const f = path.join(__dirname, '../feedback/banned-phrases.txt');
  if (!fs.existsSync(f)) return [];
  return fs.readFileSync(f, 'utf8').split('\n').map(l => l.replace(/\s+#.*$|^#.*$/, '').trim()).filter(Boolean).map(l => {
    const m = l.match(/^\/(.+)\/([a-z]*)$/);
    return { label: l, re: m ? new RegExp(m[1], m[2].includes('i') ? m[2] : m[2] + 'i') : new RegExp(`\\b${l.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`, 'i') };
  });
})();

const NOT_X = /\bnot\b[^.]{3,60}[,.]\s*(it's|its|it is|but)\b/i;
const NOT_X_PARALLEL = /\bnot\s+(by|for|to|about|from|with)\b[^.,]{2,40},\s*\1\b/i;
const EN_DASH_AS_DASH = /(?<!\d)–|–(?!\d)/;

const STOP = new Set(('the and with of a an on in at by for from to into onto over under beside next near above below behind '
  + 'its their her his our your some few full half open fresh white red green black dark bright real small large big little '
  + 'wooden glass plastic two three four five one sliced chopped holding stirring cooking chopping slicing topped stacked '
  + 'packaged missing listing sitting standing person people woman women man men hand hands someone table shot view '
  + 'close closeup overhead top side left right front back up out off down very lots lot of plus other another each '
  + 'showing shows photo image frame background foreground').split(/\s+/));
const words = (s) => strip(s).toLowerCase().replace(/[’']/g, "'").match(/[a-z][a-z']*/g) || [];
const stem = (w) => w.replace(/'s$/, '').replace(/(ies)$/, 'y').replace(/(ves)$/, 'f').replace(/(oes|ches|shes|xes)$/, (m) => m.slice(0, -2)).replace(/([^s])s$/, '$1');
const nouns = (s) => [...new Set(words(s).filter(w => w.length >= 3 && !STOP.has(w)).map(stem))];

function sentenceCase(html) {
  let t = strip(html).replace(/[’]/g, "'");
  for (const a of ALLOW) t = t.split(a).join(a.toLowerCase());
  const bad = [];
  const tokens = t.split(/\s+/).filter(Boolean);
  for (let i = 1; i < tokens.length; i++) {
    const w = tokens[i].replace(/^[("'‘“]+/, '');
    if (!/^[A-Z]/.test(w)) continue;
    const prev = tokens[i - 1];
    if (/[.!?:]["')’”]*$/.test(prev)) continue;          // new sentence (or after a colon label)
    if (/^I('|$|[.,!?])/.test(w)) continue;                          // the pronoun I
    if (/^[A-Z0-9]{2,6}[.,!?]?$/.test(w)) continue;                  // acronym
    bad.push(w.replace(/[.,!?;:]+$/, ''));
  }
  return bad;
}

const APP_CAPABILITY = /receipt|add(s|ed|ing)? (what|the|it|them|those|everything)|tell(s)? ieatz|name (them|it|what)|writes?|wrote|recipe|calories|protein|macros|instacart|cookbook|hand(s|ed)? (it|them|the rest|off)|counts? the/i;

function check(loaded) {
  const fails = [];
  const warns = [];
  const byChannel = {};
  for (const p of loaded.posts) (byChannel[p.channel] = byChannel[p.channel] || []).push(p);
  for (const p of loaded.posts) {
    // 1-2: dashes and not-X on every string
    for (const { field, text } of p.copy) {
      const s = String(text).replace(/[’]/g, "'");
      if (s.includes('—')) fails.push(`${p.id}: em dash in ${field}: "${strip(s).slice(0, 90)}"`);
      else if (EN_DASH_AS_DASH.test(s)) fails.push(`${p.id}: en dash used as a dash in ${field}: "${strip(s).slice(0, 90)}"`);
      const nx = strip(s).match(NOT_X) || strip(s).match(NOT_X_PARALLEL);
      if (nx) fails.push(`${p.id}: "not X, Y" construction in ${field}: "...${nx[0]}..."`);
      // photoClaim describes the picture ("a photo of two eggs"), it is not a claim to the audience
      if (!/photoClaim$/.test(field)) for (const b of BANNED) {
        const hit = strip(s).match(b.re);
        if (hit) fails.push(`${p.id}: banned phrase "${hit[0]}" in ${field} (feedback/banned-phrases.txt: ${b.label})`);
      }
    }
    // 4: sentence case in headlines (post head/seam and every slide head)
    const r = p.render || {};
    const heads = [];
    if (r.head) heads.push(['head', r.head]); if (r.seam) heads.push(['seam', r.seam]);
    (r.slides || []).forEach((s, i) => { if (s.head) heads.push([`slides[${i}].head`, s.head]); if (s.seam) heads.push([`slides[${i}].seam`, s.seam]); });
    for (const [field, h] of heads) {
      const bad = sentenceCase(h);
      if (bad.length) fails.push(`${p.id}: sentence case in ${field}: "${strip(h)}" capitalises ${bad.map(b => `"${b}"`).join(', ')} (not a sentence start or on copy-allowlist.txt)`);
    }
    // 5b (F-022, Nov 19 2026): a pen mark, circle or arrow has a referent. Every punchline/sharpie
    //     unit that carries a label needs a markClaim saying, literally, what sits inside the mark
    //     ("a bunch of bananas"), and the label has to be true of that thing. The banana pin: a circle
    //     round bananas labelled "the whole dinner" passed every gate because no gate asked.
    for (const u of (r.slides ? r.slides.map((s, i) => ({ id: `${p.id} slide ${i + 1}`, r: s })) : [{ id: p.id, r }])) {
      const x = u.r || {};
      const labels = [].concat(x.label ? [x.label.text] : [], (x.marks || []).map(m => m.label).filter(Boolean), (x.cards || []).map(c => c.label).filter(Boolean));
      if (!labels.length) continue;
      if (!x.markClaim) { fails.push(`${u.id}: a marker label (${labels.map(l => `"${l}"`).join(', ')}) with no markClaim (say literally what the mark surrounds; F-022)`); continue; }
      const mc = nouns(x.markClaim), pc = nouns(x.photoClaim || '');
      if (!mc.some(n => pc.includes(n))) fails.push(`${u.id}: markClaim "${x.markClaim}" names nothing that is in photoClaim (F-022)`);
    }
    // 5: photoClaim required and grounded in the copy, per photo-bearing unit (post or slide)
    const units = r.slides ? r.slides.map((s, i) => ({ id: `${p.id} slide ${i + 1}`, r: s, head: headlineOf(s) })) : [{ id: p.id, r, head: headlineOf(r) }];
    for (const u of units) {
      if (!photosOf(u.r).length) continue;
      const claim = u.r.photoClaim || (!r.slides ? p.photoClaim : null);
      if (!claim) { fails.push(`${u.id}: photo post without photoClaim (say what the photo literally shows)`); continue; }
      const copy = `${u.head} ${p.text}`;
      const have = new Set(words(copy).map(stem));
      const claimNouns = nouns(claim);
      if (!claimNouns.some(n => have.has(n)))
        fails.push(`${u.id}: photoClaim shares no noun with the headline or caption\n     photoClaim: "${claim}"\n     headline:   "${strip(u.head)}"\n     caption:    "${strip(p.text).slice(0, 160)}"`);
    }
  }
  // 7 (F-004, Oct 22 2026): every post states its rationale before it can be scheduled.
  //    `why`: the insight or joke in one line (what makes this worth a stranger's second).
  //    `app`: where a real capability enters: receipt import, add what you have, a recipe with
  //    calories and protein, the Instacart hand-off, the cookbook. A post with no `app` line is a
  //    sketch about food, not a post about iEatz. A text thread is a product moment, not a bit:
  //    the reply side has to show what iEatz did. Batches created before Oct 22 2026 are exempt.
  const created = (loaded.batch && loaded.batch.createdAt) || '';
  if (created >= '2026-10-22') for (const p of loaded.posts) {
    const r = p.render; if (!r) continue;
    if (!r.why || String(r.why).trim().length < 12) fails.push(`${p.id}: no "why" (the insight or joke in one line; F-004)`);
    if (!r.app || !APP_CAPABILITY.test(String(r.app)))
      fails.push(`${p.id}: "app" missing or names no real capability (receipt import, add what you have, recipe with calories and protein, Instacart hand-off, cookbook; F-004)`);
    const threads = r.template === 'thread' ? [r] : (r.slides || []).filter(s => s.template === 'thread');
    for (const t of threads) {
      const me = (t.msgs || []).filter(m => m.who === 'me').map(m => m.text || '').join(' ');
      if (!/ieatz|recipe|instacart|cookbook|wrote|writes|protein|calories/i.test(me))
        fails.push(`${p.id}: thread is a sketch: no reply bubble shows what iEatz did (F-004)`);
    }
  }
  // 8 (F-005, Oct 26 2026): a headline that opens with an instruction verb is our jargon, not a
  //    hook ("Add the board, get the recipe"). Warning, not failure: the reviewer reads it.
  for (const p of loaded.posts) {
    const h = strip(p.headline || '');
    if (/^(add|tell|name|type|snap|put|enter|open)\b/i.test(h)) warns.push(`${p.id}: headline opens with an instruction ("${h}"): state the problem, the promise or the surprise instead (F-005)`);
  }
  // 9 (F-006, Oct 30 2026): a caption sells the app, never the recipe. Three or more cooking-method
  //    verbs in a caption or pin description read as a method; fail from Oct 30 2026, warn before.
  const METHOD = /\b(roast|toast|blitz|toss|saut[eé]|simmer|scramble|whisk|stir|fold|spread|sear|chop|dice|mince|drizzle|season|preheat|bake|fry|boil|blend|slice)\b/gi;
  for (const p of loaded.posts) {
    const hits = (strip(p.text || '').match(METHOD) || []).map(w => w.toLowerCase());
    if (hits.length >= 3) {
      const msg = `${p.id}: caption reads as a recipe (${[...new Set(hits)].join(', ')}): name the pain and the dish, never the method (F-006)`;
      if (created >= '2026-10-30') fails.push(msg); else warns.push(msg);
    }
  }
  // 10 (F-005 as code, Nov 2026): eight words or fewer. A problem, a promise with a number or a
  //    surprise fits in eight; past that it is a sentence, and a stranger at speed reads none of
  //    it. Fails on batches created from 2026-10-30 (the reboot), warns before. The sendthis hook is its own
  //    format (up to 16 words by the brief) and is exempt.
  const wordsIn = (h) => (h.match(/[A-Za-z0-9$][\w'$.:%-]*/g) || []).length;
  for (const p of loaded.posts) {
    const r = p.render || {}; if (r.template === 'sendthis') continue;
    const h = strip(p.headline || '');
    const n = wordsIn(h);
    if (n > 8) {
      const msg = `${p.id}: headline is ${n} words ("${h}"): eight or fewer, a problem, a promise with a number or a surprise (F-005)`;
      if (created >= '2026-10-30') fails.push(msg); else warns.push(msg);
    }
  }
  // 11 (F-007, Nov 2026): every post names its hook type, the column Travis reads in the
  //    rationale table: problem (a pain they have), promise (a payoff with a number), surprise
  //    (a line that makes them look twice). Required on batches created from 2026-10-30.
  const HOOKS = new Set(['problem', 'promise', 'surprise']);
  if (created >= '2026-10-30') for (const p of loaded.posts) {
    if (!p.render) continue;
    if (!HOOKS.has(p.hook)) fails.push(`${p.id}: hook type missing or not one of problem | promise | surprise (render "hookType" or ledger "hook"; F-007)`);
  }
  // 12 (F-007, Nov 2026): the caption is a text message, not a brand post. Five hashtags at most,
  //    all ones people search; the allergen line goes last, never in the first three lines.
  for (const p of loaded.posts) {
    const text = String(p.text || '');
    const tags = (text.match(/(^|\s)#[\w]+/g) || []).length;
    if (tags > 5) {
      const msg = `${p.id}: ${tags} hashtags in the caption (five at most, all ones people search; F-007)`;
      if (created >= '2026-10-30') fails.push(msg); else warns.push(msg);
    }
    const lines = text.split('\n').filter(l => l.trim());
    if (/verify for allergens/i.test(text) && !/verify for allergens/i.test(lines[lines.length - 1] || '')) {
      const msg = `${p.id}: "verify for allergens" is not the last line of the caption (it goes last, never in the opening; F-007)`;
      if (created >= '2026-10-30') fails.push(msg); else warns.push(msg);
    }
  }
  check.warns = warns;
  return fails;
}

if (require.main === module) {
  const file = process.argv[2];
  if (!file) { console.error('usage: node copy-gate.js <ledger or render batch>'); process.exit(1); }
  const loaded = load(file);
  const fails = check(loaded);
  const n = loaded.posts.length, strings = loaded.posts.reduce((a, p) => a + p.copy.length, 0);
  console.log(`${loaded.source}: ${n} posts, ${strings} strings checked`);
  // The rationale table is for the human review: read it before the renders.
  const withWhy = loaded.posts.filter(p => p.render && (p.render.why || p.render.app || p.hook));
  if (withWhy.length) { console.log('\nRationale (why / app / hook / headline read aloud):'); for (const p of withWhy) console.log(`  ${p.id}\n    why:   ${p.render.why || '(none)'}\n    app:   ${p.render.app || '(none)'}\n    hook:  ${p.hook || '(none)'}\n    aloud: "${strip(p.headline || '')}"`); }
  if (check.warns && check.warns.length) { console.log('\nCopy warnings:'); check.warns.forEach(w => console.log(' - ' + w)); }
  if (fails.length) { console.error('\nCOPY GATE FAILED:'); fails.forEach(f => console.error(' - ' + f)); process.exit(1); }
  console.log('\nCopy gate PASSED.');
}

module.exports = { check, sentenceCase, nouns };
