// Exercise the real CTF-RPG API with an in-memory database and no listener.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { pathToFileURL } from 'node:url';

const [root, output, theme] = process.argv.slice(2);
if (!theme) throw Error('Usage: node rehearse.mjs PLATFORM OUTPUT THEME_ZIP');
const load = file => import(pathToFileURL(resolve(root, file)).href);
const [{ createApi }, { createSQLiteAdapter, initializeSchema }, { parseGame }] =
  await Promise.all([load('server/api.mjs'), load('server/sqlite.mjs'), load('lib/config-schema.mjs')]);
const rows = JSON.parse(readFileSync(resolve(output, 'catalog.private.json')));
const origin = 'https://event-rehearsal.test';
for (const variant of ['main', 'with-extras']) {
  const sqlite = new DatabaseSync(':memory:');
  try {
    initializeSchema(sqlite);
    const assets = new Map();
    const options = {
      db: createSQLiteAdapter(sqlite),
      config: parseGame('characters:\n - id: web\n   name: Web\naccounts:\n allowRegistration: true\n users: []'),
      challenges: [],
      assetStore: { get: key => assets.get(key), put: (key, value) => assets.set(key, value) },
      readBaseAsset: path => new Uint8Array(readFileSync(resolve(root, 'public', '.' + path))),
    };
    function client(api) {
      let cookie = '';
      return async (path, body) => {
        const headers = { Origin: origin, Cookie: cookie };
        if (body && !(body instanceof FormData)) {
          headers['Content-Type'] = 'application/json';
          body = JSON.stringify(body);
        }
        const response = await api(new Request(origin + path, { method: body ? 'POST' : 'GET', headers, body }));
        if (response.headers.has('set-cookie')) cookie = response.headers.get('set-cookie').split(';')[0];
        return { status: response.status, data: await response.json() };
      };
    }
    const admin = client(createApi({ ...options, platformAdmin: true }));
    const form = new FormData();
    form.set('file', new File([readFileSync(theme)], 'theme.zip'));
    form.set('content', new File([readFileSync(resolve(output, `ctf-rpg-${variant}.zip`))], 'content.zip'));
    form.set('themeRevision', '0');
    form.set('contentRevision', '0');
    const imported = await admin('/api/admin/packs?kind=theme', form);
    assert.equal(imported.status, 200, JSON.stringify(imported.data));
    assert.equal(imported.data.needsDecision, undefined);
    assert.equal(imported.data.placement.moved.length, 0);
    assert.equal(imported.data.placement.excluded.length, 0);
    const entries = rows.filter(row => variant === 'with-extras' || !row.optional);
    const readback = await admin('/api/admin/challenges');
    assert.equal(readback.data.challenges.length, entries.length);
    const player = client(createApi(options));
    const teammate = client(createApi(options));
    for (const [call, username] of [[player, 'event-pilot'], [teammate, 'event-partner']]) {
      assert.equal((await call('/api/auth', { mode: 'register', username, password: 'test-only-password', hero: 'web' })).status, 200);
    }
    const team = await player('/api/teams', { mode: 'create', name: 'Event pilots', password: 'test-team-password' });
    assert.equal(team.status, 200);
    assert.equal((await teammate('/api/teams', { mode: 'join', id: team.data.team.id, password: 'test-team-password' })).status, 200);
    const locked = entries.find(row => row.dependsOn.length);
    assert.notEqual((await player('/api/game', { id: locked.id, answer: locked.flags[0] })).status, 200);
    for (const [i, entry] of entries.entries()) {
      const send = (call, answer) => call('/api/game', { id: entry.id, answer });
      assert.equal((await send(player, entries[(i + 1) % entries.length].flags[0])).data.correct, false);
      const scored = await send(player, entry.flags[0]);
      assert.equal(scored.data.correct, true, entry.id);
      assert.equal(scored.data.awardedPoints, entry.points, entry.id);
      assert.equal((await send(teammate, entry.flags[0])).data.awardedPoints, 0, entry.id);
    }
    console.log(`Imported and scored all ${entries.length} ${variant} entries with prerequisite and duplicate checks.`);
  } finally {
    sqlite.close();
  }
}
