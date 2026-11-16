#!/usr/bin/env node
/** Install only into an empty CTF-RPG catalog; read back the exact imported target. */
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
export function checkImportTarget(state,challenges,expected){
 const entries=Object.entries(expected);
 if(entries.length && challenges.length===entries.length && entries.every(([id,flag])=>challenges.some(c=>c.id===id&&c.flags?.length===1&&c.flags[0]===flag&&c.caseSensitive===true)))return 'installed';
 if(state.challengeCount===0&&state.contentRevision===0&&state.themeRevision===0)return 'import';
 throw Error('Refusing to replace an existing event. Use a fresh instance/database; no reset is automatic.');
}
export async function install({base,adminEnv,packs}){
 const origin=new URL(base).origin;
 if(base.replace(/\/$/,'')!==origin)throw Error('Base must be a browser origin without a path');
 const env={};for(const line of readFileSync(adminEnv,'utf8').split(/\r?\n/)){const m=line.match(/^([A-Z_]+)=(.*)$/);if(m)env[m[1]]=m[2].replace(/^(['"])(.*)\1$/,'$2');}
 if(!env.ADMIN_USERNAME||!env.ADMIN_PASSWORD)throw Error('Admin environment file needs ADMIN_USERNAME and ADMIN_PASSWORD');
 let cookie='';
 async function request(path,method='GET',body){
  const headers={'Origin':origin};if(cookie)headers.Cookie=cookie;
  if(body && !(body instanceof FormData))headers['Content-Type']='application/json';
  const response=await fetch(origin+path,{method,headers,body:body instanceof FormData?body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(120000)});
  const set=response.headers.get('set-cookie');if(set)cookie=set.split(';')[0];
  const value=await response.json();if(!response.ok)throw Error(`${path}: ${response.status} ${value.error||'request failed'}`);return value;
 }
 await request('/api/auth','POST',{mode:'login',username:env.ADMIN_USERNAME,password:env.ADMIN_PASSWORD});
 const state=await request('/api/admin/packs');
 const current=await request('/api/admin/challenges');
 const manifest=JSON.parse(readFileSync(resolve(packs,'private-manifest.json'),'utf8'));
 if(checkImportTarget(state,current.challenges,manifest.flags)==='installed'){
  if(state.theme.title!=="Doom’s Winter Dominion")throw Error('Challenges match but active theme does not; refusing partial replacement');
  console.log('Adventure already installed; existing student progress preserved.');return;
 }
 const form=new FormData();form.set('file',new Blob([readFileSync(resolve(packs,'doom-theme.zip'))],{type:'application/zip'}),'doom-theme.zip');
 form.set('content',new Blob([readFileSync(resolve(packs,'doom-content.zip'))],{type:'application/zip'}),'doom-content.zip');
 form.set('themeRevision',String(state.themeRevision));form.set('contentRevision',String(state.contentRevision));
 const result=await request('/api/admin/packs?kind=theme','POST',form);
 if(result.needsDecision||result.placement?.moved?.length||result.placement?.excluded?.length)throw Error('Import unexpectedly relocated/excluded challenges; inspect staging instance');
 const actual=await request('/api/admin/challenges');
 const verified=await request('/api/admin/packs');
 if(checkImportTarget(verified,actual.challenges,manifest.flags)!=='installed')throw Error('Import read-back mismatch');
 if(verified.theme.title!=="Doom’s Winter Dominion")throw Error('Theme read-back mismatch');
 console.log('Verified import: 5 challenges; Doom’s Winter Dominion; exact flags; progress-safe reruns.');
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const args=process.argv.slice(2),value=(key,fallback)=>{const i=args.indexOf(key);return i<0?fallback:args[i+1];};
 if(args.includes('--help')){console.log('node tools/import_adventure.mjs --base http://127.0.0.1:3000 --admin-env PATH --packs DIR --fresh-only');process.exit(0);}
 if(!args.includes('--fresh-only')){console.error('Required safety switch: --fresh-only');process.exit(1);}
 try{await install({base:value('--base','http://127.0.0.1:3000'),adminEnv:value('--admin-env','runtime/admin.env'),packs:value('--packs','release/dw26-v2/admin')});}
 catch(error){console.error(error.message);process.exitCode=1;}
}
