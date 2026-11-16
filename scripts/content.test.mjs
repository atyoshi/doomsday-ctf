import test from 'node:test';
import assert from 'node:assert/strict';
import { createCatalog, validateCatalog, buildPacks } from '../organizer/platform.mjs';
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
test('packs can be produced using actual platform definitions',async()=>{
  const dir=mkdtempSync(join(tmpdir(),'doom-pack-'));
  await buildPacks(dir);
  assert.ok(readFileSync(join(dir,'content.zip')).length>100);
  assert.ok(readFileSync(join(dir,'theme.zip')).length>1000);
});
