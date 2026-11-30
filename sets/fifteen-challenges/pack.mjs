// Validate with the supplied CTF-RPG checkout and export two content variants.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const [platformArg, outputArg, depsArg = platformArg] = process.argv.slice(2);
if (!platformArg || !outputArg) throw Error('Usage: node pack.mjs PLATFORM OUTPUT [PLATFORM_WITH_NODE_MODULES]');
const platform = resolve(platformArg);
const output = resolve(outputArg);
const require = createRequire(resolve(depsArg, 'package.json'));
const { zipSync, strToU8 } = require('fflate');
const { stringify } = require('yaml');
const load = file => import(pathToFileURL(resolve(platform, 'lib', file)).href);
const [{ parseChallenges }, { parseTheme }, { validateProgressionDependencies },
  { createWorld }, { challengeLocationAvailable }] = await Promise.all([
  load('config-schema.mjs'), load('theme-schema.mjs'), load('challenge-dependencies.mjs'),
  load('world-data.mjs'), load('challenge-placement.mjs'),
]);
const theme = parseTheme(JSON.parse(readFileSync(resolve(platform, 'themes/doom-holiday/theme.json'))));
const maps = theme.world.maps.map(map => map.id);
const world = createWorld(theme.world);
const catalog = JSON.parse(readFileSync(resolve(output, 'catalog.private.json')));
if (catalog.length !== 20 || catalog.filter(row => row.optional).length !== 5 ||
    catalog.filter(row => !row.optional && !row.dependsOn.length).length !== 3 ||
    catalog.some(row => row.optional && row.dependsOn.length) ||
    new Set(catalog.map(row => row.id)).size !== 20 ||
    new Set(catalog.flatMap(row => row.flags)).size !== 20) {
  throw Error('Expected 15 main entries, three main starts, and five independent extras with unique flags and IDs.');
}
for (const [name, entries] of [
  ['main', catalog.filter(row => !row.optional)], ['with-extras', catalog],
]) {
  const input = entries.map(({ optional, ...row }) => row);
  const parsed = parseChallenges(JSON.stringify({ challenges: input }), maps, false);
  if (parsed.length !== input.length || parsed.some(row => !row.caseSensitive || row.flags.length !== 1)) {
    throw Error('CTF-RPG changed the expected count or flag contract.');
  }
  validateProgressionDependencies(parsed, theme.world.entities);
  for (const entry of parsed) {
    const { id, map, location } = entry;
    if (!challengeLocationAvailable(world, parsed, map, location.x, location.y, id, entry)) {
      throw Error(`Invalid or occupied location: ${id}`);
    }
    const start = world.mapInfo(map).spawn;
    const queue = [start];
    const seen = new Set([`${start.x},${start.y}`]);
    let reachable = false;
    for (const { x, y } of queue) {
      if (Math.abs(location.x - x) + Math.abs(location.y - y) <= 2) {
        reachable = true;
        break;
      }
      for (const [dx, dy] of [[1,0], [-1,0], [0,1], [0,-1]]) {
        const key = `${x+dx},${y+dy}`;
        if (!seen.has(key) && !world.blocked(map, x+dx, y+dy)) {
          seen.add(key);
          queue.push({ x:x+dx, y:y+dy });
        }
      }
    }
    if (!reachable) throw Error(`Unreachable: ${id}`);
  }
  const content = stringify({ format: 'quest-content', version: 1, challenges: parsed });
  writeFileSync(resolve(output, `ctf-rpg-${name}.zip`),
    zipSync({ 'content.yaml': strToU8(content) }), { mode: 0o600 });
  console.log(`Validated ${parsed.length} entries for ${name}.`);
}
