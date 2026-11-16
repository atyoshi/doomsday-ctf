#!/usr/bin/env node
// Organizer regression: creates two test students/team on an explicitly isolated instance.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomBytes} from 'node:crypto';
const args=process.argv.slice(2),arg=(key,fallback)=>{const i=args.indexOf(key);return i<0?fallback:args[i+1];};
if(!args.includes('--isolated')){console.error('Requires --isolated: this test creates accounts and solves all five challenges. Never use the student event.');process.exit(1);}
const base=arg('--base','http://127.0.0.1:3317');
const env=Object.fromEntries(readFileSync(arg('--admin-env','build/platform-smoke/admin.env'),'utf8').trim().split('\n').map(line=>line.split(/=(.*)/s).slice(0,2)));
const flags=JSON.parse(readFileSync(arg('--manifest','release/dw26-v2/admin/private-manifest.json'),'utf8')).flags;
function client(){let cookie='';return async(path,body)=>{
 const r=await fetch(base+path,{method:body?'POST':'GET',headers:{Origin:base,'Content-Type':'application/json',Cookie:cookie},body:body?JSON.stringify(body):undefined});
 if(r.headers.get('set-cookie'))cookie=r.headers.get('set-cookie').split(';')[0];return {status:r.status,data:await r.json()};
};}
const admin=client();assert.equal((await admin('/api/auth',{mode:'login',username:env.ADMIN_USERNAME,password:env.ADMIN_PASSWORD})).status,200);
const suffix=randomBytes(3).toString('hex'),pass=randomBytes(16).toString('hex');
const users=[`pilot-a-${suffix}`,`pilot-b-${suffix}`];
for(const username of users){const r=await admin('/api/admin/users',{username,password:pass,hero:'web',role:'student',disabled:false,editing:false,revision:0});assert.equal(r.status,200,JSON.stringify(r.data));}
const a=client(),b=client();for(const [call,username] of [[a,users[0]],[b,users[1]]])assert.equal((await call('/api/auth',{mode:'login',username,password:pass})).status,200);
const team=(await a('/api/teams',{mode:'create',name:`Pilot-${suffix}`,password:pass}));assert.equal(team.status,200,JSON.stringify(team.data));
assert.equal((await b('/api/teams',{mode:'join',id:team.data.team.id,password:pass})).status,200);
const gated=await a('/api/game',{action:'answer',id:'dw26-trace',answer:flags['dw26-trace']});assert.notEqual(gated.status,200);
const initial=await a('/api/game');assert.ok(!JSON.stringify(initial.data).includes('FLAG{'));
const wrong=await a('/api/game',{id:'dw26-alert',answer:flags['dw26-alert'].toLowerCase()});assert.equal(wrong.data.correct,false);
let total=0;
for(const [id,points] of [['dw26-alert',25],['dw26-trace',50],['dw26-relay',75],['dw26-lotl',100],['dw26-diagnostic',100]]){
 const discovered=await a('/api/game',{id,action:'discover'});assert.equal(discovered.status,200,JSON.stringify(discovered.data));
 const hint=await a('/api/game',{id,action:'hint',hintId:'nudge-1'});assert.equal(hint.status,200,JSON.stringify(hint.data));
 const solved=await a('/api/game',{id,answer:flags[id]});assert.equal(solved.status,200,JSON.stringify(solved.data));assert.equal(solved.data.correct,true);assert.equal(solved.data.awardedPoints,points);
 total+=points;assert.equal(solved.data.score,total);
 const repeat=await b('/api/game',{id,answer:flags[id]});assert.equal(repeat.data.awardedPoints,0);assert.equal(repeat.data.score,total);
 console.log(`PASS ${id}: +${points}, total=${total}, teammate repeat=0`);
}
assert.equal(total,350);console.log('PASS exact five flags, case sensitivity, dependencies, free hints, shared team progress, 350-point maximum.');
