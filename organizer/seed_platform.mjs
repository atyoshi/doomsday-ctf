import {existsSync,readFileSync} from 'node:fs';
import {resolve,dirname,join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {createCatalog} from './platform.mjs';
const ROOT=resolve(dirname(fileURLToPath(import.meta.url)),'..');

export async function seedPlatform({base,username,password,studentUsername,studentPassword,adminDir=join(ROOT,'release/admin'),replace=false}){
 const origin=new URL(base).origin;
 if(base.replace(/\/$/,'')!==origin)throw Error('Use an origin URL without a path');
 let cookie='';
 async function request(path,options={}){
  const headers={Origin:origin,...options.headers};if(cookie)headers.Cookie=cookie;
  const response=await fetch(origin+path,{...options,headers});
  if(response.headers.get('set-cookie'))cookie=response.headers.get('set-cookie').split(';')[0];
  const body=await response.json();
  if(!response.ok||body.error)throw Error(`${path}: ${response.status} ${body.error||JSON.stringify(body)}`);
  return body;
 }
 await request('/api/auth',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({mode:'login',username,password})});
 let state=await request('/api/admin/packs');
 const current=await request('/api/admin/challenges');
 const staged=existsSync(join(adminDir,'private-manifest.json'));
 const expected=staged?JSON.parse(readFileSync(join(adminDir,'private-manifest.json'))).flags:JSON.parse(readFileSync(join(adminDir,'flags.private.json')));
 const actual=current.challenges||[];
 const definitions=createCatalog();
 const matches=(c)=>{
  const wanted=definitions.find(row=>row.id===c.id);
  return wanted && c.flags?.length===1 && c.flags[0]===expected[c.id] && c.caseSensitive===true && c.points===wanted.points && c.map===wanted.map && c.location?.x===wanted.location.x && c.location?.y===wanted.location.y && JSON.stringify(c.dependsOn||[])===JSON.stringify(wanted.dependsOn);
 };
 const same=actual.length===5&&actual.every(matches);
 if(!same || replace){
  if((state.contentRevision||state.themeRevision)&&!replace)throw Error('Existing edited content: refusing replacement; back up and use --replace intentionally');
  const form=new FormData();
  form.set('themeRevision',String(state.themeRevision));form.set('contentRevision',String(state.contentRevision));
  form.set('file',new Blob([readFileSync(join(adminDir,staged?'doom-theme.zip':'theme.zip'))],{type:'application/zip'}),'theme.zip');
  form.set('content',new Blob([readFileSync(join(adminDir,staged?'doom-content.zip':'content.zip'))],{type:'application/zip'}),'content.zip');
  const imported=await request('/api/admin/packs?kind=theme',{method:'POST',body:form});
  if(imported.needsDecision||imported.placement?.moved?.length||imported.placement?.excluded?.length)throw Error('Import requires unexpected relocation/decision');
 }
 const verify=await request('/api/admin/challenges');
 if(verify.challenges?.length!==5||!verify.challenges.every(matches))throw Error('Read-back differs from five-flag manifest, placement or progression');
 const info=await request('/api/config');
 if(info.theme?.world?.maps?.length!==17)throw Error('Doom theme read-back failed');
 if(studentUsername&&studentPassword){
  const users=await request('/api/admin/users');
  if(!(users.users||[]).some(u=>u.username===studentUsername)){
   await request('/api/admin/users',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:studentUsername,password:studentPassword,hero:'web',role:'student',disabled:false,editing:false,revision:0})});
   const readback=await request('/api/admin/users');
   if(!(readback.users||[]).some(u=>u.username===studentUsername&&u.role==='student'))throw Error('Student account verification failed');
  }
 }
 console.log('Verified Doom theme, five challenges, exact case-sensitive flags and student account.');
 return {count:5,theme:info.theme.title};
}

if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const args=process.argv.slice(2);
 if(args.includes('--help')){console.log('ADMIN_USERNAME/PASSWORD and optional STUDENT_USERNAME/PASSWORD via --env PRIVATE_FILE; CTF_BASE_URL selects origin. node organizer/seed_platform.mjs --env FILE [--admin-dir DIR] [--replace]');process.exit(0);}
 const envIndex=args.indexOf('--env');
 if(envIndex>=0)process.loadEnvFile(resolve(args[envIndex+1]));
 const base=process.env.CTF_BASE_URL||'http://127.0.0.1:3000';
 if(!process.env.ADMIN_USERNAME||!process.env.ADMIN_PASSWORD)throw Error('ADMIN_USERNAME and ADMIN_PASSWORD required; use --env with private credentials file');
 const dirIndex=args.indexOf('--admin-dir');
 await seedPlatform({base,username:process.env.ADMIN_USERNAME,password:process.env.ADMIN_PASSWORD,studentUsername:process.env.STUDENT_USERNAME,studentPassword:process.env.STUDENT_PASSWORD,replace:args.includes('--replace'),...(dirIndex>=0?{adminDir:resolve(args[dirIndex+1])}:{})});
}
