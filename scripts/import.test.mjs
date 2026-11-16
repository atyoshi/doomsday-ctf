import test from 'node:test';
import assert from 'node:assert/strict';
import { checkImportTarget } from '../tools/import_adventure.mjs';

test('fresh-only refuses existing unrelated content and recognizes exact installed adventure',()=>{
 assert.throws(()=>checkImportTarget({challengeCount:9,contentRevision:2},[],{}),/refus/i);
 assert.equal(checkImportTarget({challengeCount:0,contentRevision:0,themeRevision:0},[],{}),'import');
 const expected={a:'FLAG{a}'};
 assert.equal(checkImportTarget({challengeCount:1,contentRevision:1},[{id:'a',flags:['FLAG{a}'],caseSensitive:true}],expected),'installed');
 assert.throws(()=>checkImportTarget({challengeCount:1,contentRevision:1},[{id:'a',flags:['wrong']}],expected),/refus/i);
});
