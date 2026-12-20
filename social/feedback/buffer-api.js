#!/usr/bin/env node
// Direct line to Buffer's own GraphQL API (https://api.buffer.com), for what the Buffer connector
// cannot do: read Travis's notes on posts (the connector's token has no notes:read scope and
// returns an empty list), and write to Buffer without a permission prompt per call.
// Auth: a personal API key saved on the cloud environment for host api.buffer.com. The network
// proxy adds the Authorization header, so nothing here holds or prints a key.
//
//   node buffer-api.js notes <postId> [<postId> ...]     notes on each post, as JSON lines
//   node buffer-api.js notes --ledger <ledger.json> ...  notes for every bufferId in the ledgers
//   node buffer-api.js edit <file.json>                  editPost with the input in the file
//                                                        ({ id, text?, assets?, metadata?, tagIds? };
//                                                        never send mode or dueAt unless rescheduling)
//   node buffer-api.js create <file.json>                createPost: { channelId, text, assets (uploaded asset ids, never urls), metadata?, dueAt?, tagIds? };
//                                                        saved as a draft at dueAt unless the file sets saveToDraft false
//   node buffer-api.js audio <search words> | --trending   Instagram's music library for our channel, as JSON lines
//   node buffer-api.js reply <postId> <text>             add a note to a post's thread
//   node buffer-api.js dump <sinceISO> <outDir>          window-1.json, queue-1.json and ideas.json in the
//                                                        shape feedback.js reads (`fb new --json <outDir>/*.json`)
//   node buffer-api.js raw <file.json>                   any { query, variables } body
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

function gql(query, variables) {
  const f = path.join(os.tmpdir(), `buffer-api-${process.pid}-${Date.now()}.json`);
  fs.writeFileSync(f, JSON.stringify({ query, variables: variables || {} }));
  try {
    const out = execFileSync('curl', ['-s', '-m', '45', '-X', 'POST', 'https://api.buffer.com', '-H', 'Content-Type: application/json', '--data', '@' + f], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024 });
    const j = JSON.parse(out);
    if (j.errors) throw new Error('Buffer API: ' + JSON.stringify(j.errors).slice(0, 600));
    return j.data;
  } finally { fs.unlinkSync(f); }
}
const sleep = (ms) => Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, ms);

const NOTES = `query N($id: PostId!, $after: String) { collaborationNotes(input: { subject: { postId: $id } }, first: 50, after: $after) {
  edges { node { id text authorId author { id name } createdAt updatedAt } } pageInfo { hasNextPage endCursor } } }`;
function notesOf(id) {
  const all = []; let after = null;
  do { const d = gql(NOTES, { id, after }).collaborationNotes; all.push(...d.edges.map(e => e.node)); after = d.pageInfo.hasNextPage ? d.pageInfo.endCursor : null; } while (after);
  return all;
}
const EDIT = `mutation E($input: EditPostInput!) { editPost(input: $input) { __typename
  ... on PostActionSuccess { post { id status text dueAt } }
  ... on InvalidInputError { message } ... on NotFoundError { message } ... on UnauthorizedError { message }
  ... on UnexpectedError { message } ... on RestProxyError { message } ... on LimitReachedError { message } } }`;
const CREATE = `mutation N($input: CreatePostInput!) { createPost(input: $input) { __typename
  ... on PostActionSuccess { post { id status text dueAt } }
  ... on InvalidInputError { message } ... on NotFoundError { message } ... on UnauthorizedError { message }
  ... on UnexpectedError { message } ... on RestProxyError { message } ... on LimitReachedError { message } } }`;
const NOTE = `mutation C($input: CreateCollaborationNoteInput!) { createCollaborationNote(input: $input) { __typename } }`;

const [cmd, ...args] = process.argv.slice(2);
if (cmd === 'notes') {
  let ids = [];
  if (args[0] === '--ledger') {
    for (const f of args.slice(1)) for (const r of JSON.parse(fs.readFileSync(f, 'utf8')).posts) if (r.bufferId) ids.push({ id: r.bufferId, ledgerId: r.id, dueAt: r.dueAt, channel: r.channel });
  } else ids = args.map(id => ({ id }));
  for (const p of ids) { const notes = notesOf(p.id); if (notes.length || args[0] !== '--ledger') console.log(JSON.stringify({ ...p, notes })); sleep(300); }
} else if (cmd === 'edit') {
  const input = JSON.parse(fs.readFileSync(args[0], 'utf8'));
  if (!input.id) throw new Error('edit: the input needs the post id');
  const r = gql(EDIT, { input }).editPost;
  console.log(JSON.stringify(r));
  if (r.__typename !== 'PostActionSuccess') process.exit(2);
} else if (cmd === 'create') {
  // A new post, as a draft unless the file says otherwise (F-010: new creative lands as a draft).
  const input = { mode: 'customScheduled', schedulingType: 'automatic', needsApproval: false, saveToDraft: true, ...JSON.parse(fs.readFileSync(args[0], 'utf8')) };
  if (!input.channelId || !input.assets) throw new Error('create: the input needs channelId and assets');
  // Buffer's API takes uploaded assets by id only (checked Dec 20 2026: ImageAssetInput and VideoAssetInput
  // have id and metadata, no url). Upload first with the Buffer connector's upload_asset, then pass the id.
  if (/"url"\s*:/.test(JSON.stringify(input.assets))) throw new Error('create: assets take an uploaded asset id, not a url. Upload the file with the Buffer connector (upload_asset) and pass { id }. See social/CONTROL_CENTER.md section 5.');
  const r = gql(CREATE, { input }).createPost;
  console.log(JSON.stringify(r));
  if (r.__typename !== 'PostActionSuccess') process.exit(2);
} else if (cmd === 'audio') {
  // Instagram's music library as Buffer sees it for our channel: search by text, or --trending.
  // A result's id, title, displayArtist, duration and type go into metadata.instagram.audio on a reel.
  const IG = '6a14b495c687a22dd4267bfc', F = '{ __typename ... on SearchInstagramAudioSuccess { audio { id title displayArtist duration type previewUrl } } ... on ChannelRefreshRequired { message } }';
  const trending = args[0] === '--trending';
  const r = trending
    ? gql(`query T($i: TrendingInstagramAudioInput!) { trendingInstagramAudio(input: $i) ${F} }`, { i: { audioType: 'music', channelId: IG } }).trendingInstagramAudio
    : gql(`query S($i: SearchInstagramAudioInput!) { searchInstagramAudio(input: $i) ${F} }`, { i: { audioType: 'music', channelId: IG, query: args.join(' ') } }).searchInstagramAudio;
  if (!r.audio) { console.log(JSON.stringify(r)); process.exit(2); }
  for (const a of r.audio) console.log(JSON.stringify(a));
} else if (cmd === 'reply') {
  console.log(JSON.stringify(gql(NOTE, { input: { subject: { postId: args[0] }, text: args.slice(1).join(' ') } })));
} else if (cmd === 'dump') {
  // The posts query has no usable notes field (the old `notes` selection always came back empty),
  // so list the posts, then read each post's note thread, and write the merged result in the
  // shape the old Window query had: node.notes[] with type "userGenerated".
  const [since, outDir] = args; if (!since || !outDir) throw new Error('dump <sinceISO> <outDir>');
  fs.mkdirSync(outDir, { recursive: true });
  const ORG = '6a138b7d82bb2ed009fed356', CH = ['6a14b495c687a22dd4267bfc', '6a7a4b64b2d9d577435279f6'];
  const page = (q, extra) => { const edges = []; let after = null;
    do { const d = gql(q, { org: ORG, since, after, ch: CH, ...extra }).posts; edges.push(...d.edges); after = d.pageInfo.hasNextPage ? d.pageInfo.endCursor : null; } while (after);
    return edges; };
  const W = `query W($org: OrganizationId!, $since: DateTime!, $after: String, $ch: [ChannelId!]) { posts(first: 100, after: $after, input: { organizationId: $org,
    filter: { channelIds: $ch, createdAt: { start: $since } }, sort: [{ field: createdAt, direction: desc }] }) { edges { node { id status channelId } } pageInfo { hasNextPage endCursor } } }`;
  const Q = `query Q($org: OrganizationId!, $since: DateTime!, $after: String, $ch: [ChannelId!]) { posts(first: 100, after: $after, input: { organizationId: $org,
    filter: { channelIds: $ch, createdAt: { start: $since }, status: [scheduled, draft, needs_approval, error] }, sort: [{ field: dueAt, direction: asc }] }) {
    edges { node { id status channelId dueAt updatedAt text assets { source } } } pageInfo { hasNextPage endCursor } } }`;
  const I = `query I($org: OrganizationId!) { ideas(first: 100, input: { organizationId: $org }) { edges { node { id groupId createdAt updatedAt content { title text } } } pageInfo { hasNextPage endCursor } } }`;
  const win = page(W);
  let withNotes = 0;
  for (const e of win) { e.node.notes = notesOf(e.node.id).map(n => ({ id: n.id, type: 'userGenerated', text: n.text, createdAt: n.createdAt, updatedAt: n.updatedAt, author: { name: n.author && n.author.name } })); if (e.node.notes.length) withNotes++; sleep(250); }
  fs.writeFileSync(path.join(outDir, 'window-1.json'), JSON.stringify({ data: { posts: { edges: win, pageInfo: { hasNextPage: false, endCursor: null } } } }));
  fs.writeFileSync(path.join(outDir, 'queue-1.json'), JSON.stringify({ data: { posts: { edges: page(Q), pageInfo: { hasNextPage: false, endCursor: null } } } }));
  fs.writeFileSync(path.join(outDir, 'ideas.json'), JSON.stringify({ data: gql(I, { org: ORG }) }));
  console.log(`${win.length} posts in the window, ${withNotes} with notes; dumps in ${outDir}`);
} else if (cmd === 'raw') {
  const b = JSON.parse(fs.readFileSync(args[0], 'utf8')); console.log(JSON.stringify(gql(b.query, b.variables)));
} else { console.error('usage: node buffer-api.js notes|edit|create|audio|reply|dump|raw ...'); process.exit(1); }
