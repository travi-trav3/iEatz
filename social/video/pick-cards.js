#!/usr/bin/env node
// Tonight's cards for the night run (social/video/ROUTINE.md, Stage 2).
//   node social/video/pick-cards.js [--file <concept file>] [--ids] [--n 3]
// Kept cards run first, by rank. If Travis kept fewer than n, undecided cards fill up by rank.
// Killed cards and cards marked fix never run. Exit 2: no card file for today. Exit 3: nothing to run.
const fs = require('fs');
const path = require('path');
const args = process.argv.slice(2);
const opt = (k) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const n = Number(opt('--n') || 3);
const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Los_Angeles' }).format(new Date());
const file = opt('--file') || path.join(__dirname, '..', 'concepts', `video-${today}.md`);
if (!fs.existsSync(file)) { console.error(`no concept file for today: ${file}`); process.exit(2); }
const cards = fs.readFileSync(file, 'utf8').split(/^### /m).slice(1).map((block) => {
  const id = (block.match(/^(C\d+)\b/) || [])[1];
  const line = (k) => ((block.match(new RegExp(`^${k}:[ \\t]*(.*)$`, 'mi')) || [])[1] || '').trim();
  const status = line('Status').toLowerCase();
  return { id, hook: line('Hook'), rank: Number(line('Rank')) || 99,
    state: /^keep/.test(status) ? 'keep' : /^(kill|fix)/.test(status) ? 'out' : 'open' };
}).filter((c) => c.id);
const byRank = (a, b) => a.rank - b.rank;
const kept = cards.filter((c) => c.state === 'keep').sort(byRank);
const open = cards.filter((c) => c.state === 'open').sort(byRank);
const run = kept.concat(open).slice(0, n);
if (!run.length) { console.error('no cards to run: every card was killed or needs a fix'); process.exit(3); }
if (args.includes('--ids')) console.log(run.map((c) => c.id).join(' '));
else console.log(JSON.stringify({ file: path.relative(process.cwd(), file), kept: kept.length, filledByDefault: Math.max(0, run.length - kept.length), run }, null, 1));
