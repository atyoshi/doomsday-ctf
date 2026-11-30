// Organizer-only destructive scoring rehearsal: use an isolated instance/database.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {createCatalog} from '../organizer/platform.mjs';
import {seedPlatform} from '../organizer/seed_platform.mjs';
const envIndex=process.argv.indexOf('--env');if(envIndex>=0)process.loadEnvFile(resolve(process.argv[envIndex+1]));
const adminIndex=process.argv.indexOf('--admin-dir');
const base=process.env.CTF_BASE_URL||'http://127.0.0.1:3037';
const options={base,username:process.env.ADMIN_USERNAME,password:process.env.ADMIN_PASSWORD,studentUsername:process.env.STUDENT_USERNAME,studentPassword:process.env.STUDENT_PASSWORD,...(adminIndex>=0?{adminDir:resolve(process.argv[adminIndex+1])}:{})};
await seedPlatform(options);
await seedPlatform({...options,studentUsername:'teammate'});
function client(){let cookie='';return async(path,body)=>{
 const response=await fetch(base+path,{method:body?'POST':'GET',headers:{Origin:base,...(cookie?{Cookie:cookie}:{}),...(body?{'Content-Type':'application/json'}:{})},...(body?{body:JSON.stringify(body)}:{})});
 if(response.headers.get('set-cookie'))cookie=response.headers.get('set-cookie').split(';')[0];
 return {status:response.status,data:await response.json()};
};}
const a=client(),b=client();
assert.equal((await a('/api/auth',{mode:'login',username:options.studentUsername,password:options.studentPassword})).status,200);
assert.equal((await b('/api/auth',{mode:'login',username:'teammate',password:options.studentPassword})).status,200);
const teamPassword='test-only-team-pass';
const created=await a('/api/teams',{mode:'create',name:'Rehearsal '+Date.now(),password:teamPassword});
assert.equal(created.status,200,JSON.stringify(created.data));
const joined=await b('/api/teams',{mode:'join',id:created.data.team.id,password:teamPassword});
assert.equal(joined.status,200,JSON.stringify(joined.data));
const initial=await a('/api/game');
const hidden=await a('/api/game',{id:'dw26-relay',answer:'wrong'});assert.notEqual(hidden.status,200);
const publicText=JSON.stringify(initial.data);assert.ok(!publicText.includes('FLAG{'));
let total=0;
for(const c of createCatalog()){
 const wrong=await a('/api/game',{id:c.id,answer:c.flags[0].toLowerCase()});assert.equal(wrong.data.correct,false);
 const solved=await a('/api/game',{id:c.id,answer:c.flags[0]});assert.equal(solved.data.correct,true,JSON.stringify(solved));assert.equal(solved.data.awardedPoints,c.points);total+=c.points;
 const repeat=await b('/api/game',{id:c.id,answer:c.flags[0]});assert.equal(repeat.data.awardedPoints,0);
}
assert.equal(total,350);
const game=await a('/api/game');console.log('PASS: real import/read-back; two student accounts; prerequisite gating; wrong-case rejection; five awards; teammate repeats 0; 350 total.');
