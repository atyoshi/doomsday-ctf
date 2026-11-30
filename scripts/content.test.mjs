import test from 'node:test';
import assert from 'node:assert/strict';
import { createCatalog, validateCatalog, buildPacks, PLATFORM } from '../organizer/platform.mjs';
import { createCatalog as createToolCatalog, buildPacks as buildToolPacks } from '../tools/build_content.mjs';
import { createRequire } from 'node:module';
import { mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

test('five exact case-sensitive flags and 350 points', async () => {
  const cs=createCatalog();
  assert.equal(cs.length,5);
  assert.equal(cs.reduce((n,c)=>n+c.points,0),350);
  assert.equal(new Set(cs.flatMap(c=>c.flags)).size,5);
  assert.ok(cs.every(c=>c.caseSensitive));
  assert.deepEqual(cs[1].dependsOn,['dw26-alert']);
  assert.deepEqual(cs[2].dependsOn,['dw26-trace']);
  assert.equal(cs[3].dependsOn.length,0);
  assert.equal((await validateCatalog(cs)).length,5);
});
test('real platform rejects collision, cycle, unknown fields and blocked tiles', async () => {
  for(const mutation of [
    cs=>{cs[1].location={...cs[0].location};},
    cs=>{cs[0].dependsOn=['dw26-relay'];},
    cs=>{cs[0].madeUp=true;},
    cs=>{cs[0].location={x:0,y:0};},
  ]){const cs=createCatalog();mutation(cs);await assert.rejects(()=>validateCatalog(cs));}
});
test('release rejects an incomplete catalog',async()=>{
 await assert.rejects(()=>validateCatalog(createCatalog().slice(0,4)),/five|5/);
});
test('tool-generated content preserves student paths and checker instructions', async()=>{
  const dir=mkdtempSync(join(tmpdir(),'doom-tool-pack-'));
  const catalog=createToolCatalog();
  await buildToolPacks(PLATFORM,dir);
  const require=createRequire(join(PLATFORM,'package.json'));
  const {unzipSync,strFromU8}=require('fflate');
  const {parse}=require('yaml');
  const archive=unzipSync(readFileSync(join(dir,'doom-content.zip')));
  const generated=parse(strFromU8(archive['content.yaml'])).challenges;
  assert.equal(generated.length,5);
  for(const cs of [catalog,generated]){
    const byId=Object.fromEntries(cs.map(c=>[c.id,c]));
    assert.deepEqual(cs.map(({id,object})=>({id,object})),createCatalog().map(({id,object})=>({id,object})));
    assert.match(byId['dw26-alert'].text, /`tool-said-so\/README\.md`/);
    assert.match(byId['dw26-lotl'].text, /`borrowed-tools\/README\.md`/);
    assert.match(byId['dw26-diagnostic'].text, /`relay-diagnostic\/README\.md`/);
    assert.match(byId['dw26-lotl'].text, /python3 check\.py --answers answers\.json/);
    assert.match(byId['dw26-lotl'].text, /validate your evidence and reveal the flag/);
    assert.ok(cs.every(c=>!/~\/doomsday|\/home\/student\/doomsday|doomsday-player|offline grading|only checks format/i.test(c.text)));
  }
});

test('packs can be produced using actual platform definitions',async()=>{
  const dir=mkdtempSync(join(tmpdir(),'doom-pack-'));
  await buildPacks(dir);
  assert.ok(readFileSync(join(dir,'content.zip')).length>100);
  assert.ok(readFileSync(join(dir,'theme.zip')).length>1000);
});
