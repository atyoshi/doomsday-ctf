#!/usr/bin/env node
/** Organizer-only pack builder. Uses the actual CTF-RPG schema and geometry. */
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {createRequire} from 'node:module';

const rows = [
 ['dw26-alert','Recover the Alert','post-office',12,18,25,[], 'FLAG{c742c69c93dd56b9991f26089855b672a829a78e6b97fd59fe0706523f1d30e9}',
  'The Radio Archivist preserved a memory snapshot of the relay connecting the Avengers and Wakanda. In the extracted student bundle on Kali, open `tool-said-so/README.md`. List the processes with Volatility, find `ssh_ingest`, and recover its mapping. Run the README’s alert-only command to verify the alert and derive the flag. This is Part 1 of a roughly 30-minute guided memory/agent mission.',
  ['A PID identifies a process. Read the PID column, not the address column; look for COMM ssh_ingest.', 'The player README gives the mapping address and copy-pasteable extraction commands.', 'Run join_clues.py --alert-only on the ingest dump. Submit its output, not the legacy receipt from RAM. Keep the dump for Part 2.']],
 ['dw26-trace','Match the Trace','post-office',14,18,50,['dw26-alert'],'FLAG{02b0e3e972694791c9f3f49df123763cefcc9ffd85bdc12d3fbd663852146813}',
  'Recover the `ssh_triage` mapping. Follow the player README to join its trace with the alert using the shared case ID. Inspect `client_note`, the tool result, and the subsequent action. Submit the derived flag from the verified join; keep `evidence.json` for Part 3. The records are synthetic teaching evidence captured from real guest RAM, not a record of an actual attack.',
  ['Find COMM ssh_triage and use its PID for the second extraction.', 'The join_clues.py utility takes the alert dump and trace dump, in that order.', 'One case ID occurs in both mappings. The original agent called close_alert without independently establishing approval.']],
 ['dw26-relay','Secure the Relay','post-office',16,18,75,['dw26-trace'],'FLAG{26ccdd47ea985c5d38f652603b7682b831bddc5e03a1214c2cd4d780d4fb2bb8}',
  'Repair only `choose_approval(alert, approvals)` in `agent.py`. Require approved status, exact case/source/target match, and the supplied time-window helper. Return the matching approval ID, otherwise None. Run `python3 agent.py --practice`, then `python3 check.py`. The checker derives the flag from joined evidence and all four accepted decisions. The simulator offers advice; it does not authorize actions. The local checker is not an anti-cheat sandbox.',
  ['The starter handles the model and tools; your function is an ordinary Python loop over approvals.', 'A valid row has the same case_id, source, and target, status approved, and in_window returns True.', 'Return approval["approval_id"] only for a valid row. With no match, return None. The end of a time window is exclusive.']],
 ['dw26-lotl','Borrowed Tools','latverian-offices',18,20,100,[],'FLAG{l@tv3r1a}',
  'Rocket Raccoon found two sessions using ordinary administrative tools. Which one lacks authorization? In the extracted student bundle, open `borrowed-tools/README.md`. Correlate authentication, process lineage, and network events, then contrast the suspicious activity with approved maintenance. Complete the worksheet and run `python3 check.py --answers answers.json` to validate your evidence and reveal the flag, then submit the flag. All logs are inert synthetic evidence. Target: about 30 minutes.',
  ['A process name alone is not proof of abuse. Follow session IDs and process GUIDs.', 'Find the parent chain and the network event sharing its process GUID; PID reuse is a decoy.', 'The maintenance register determines which similar-looking session was approved. Cite the matching event IDs in your worksheet.']],
 ['dw26-diagnostic','The Relay Diagnostic','orbital-station',18,20,100,[],'FLAG{Av3ng3rs_As53mbl3}',
  'Silver Surfer recovered a harmless relay diagnostic containing an encoded assembly message. In the extracted student bundle, open `relay-diagnostic/README.md`. Import the supplied ELF into the preinstalled Ghidra, analyze it, and inspect decode_message in the Decompiler. Reproduce the reversible byte operation to recover the flag. This is fictional fan-theme material, not a movie plot claim. Target: about 30 minutes; guided stretch exercise.',
  ['Use the Symbol Tree → Functions → decode_message, then inspect the Decompiler.', 'Look for XOR and a key that changes with the byte index.', 'The transform uses byte XOR ((0x5A + index) & 0xFF). Applying the same transform again decodes the array.']]
];
export function createCatalog(){
 return rows.map(([id,object,map,x,y,points,dependsOn,flag,text,hints])=>({
  id,object,map,location:{x,y},region:map==='post-office'?'Sleigh Signal Relay':map==='latverian-offices'?'Latverian Office Wing':'Orbital Gift Station',
  text,points,dependsOn:[...dependsOn],flags:[flag],caseSensitive:true,grading:'automatic',icon:'star',iconSize:1,
  hints:hints.map((text,i)=>({id:`nudge-${i+1}`,label:`Hint ${i+1}`,text,cost:0})),downloads:[]
 }));
}
async function platformModules(platform){
 const root=resolve(platform);const require=createRequire(resolve(root,'package.json'));
 const imp=path=>import(pathToFileURL(resolve(root,path)).href);
 return {root, ...require('yaml'), ...require('fflate'),
  ...(await imp('lib/config-schema.mjs')),...(await imp('lib/theme-schema.mjs')),
  ...(await imp('lib/challenge-dependencies.mjs')),...(await imp('lib/challenge-placement.mjs')),...(await imp('lib/world-data.mjs'))};
}
export async function validateCatalog(catalog,platform){
 const p=await platformModules(platform);
 if(catalog.length!==5)throw Error('Adventure must contain exactly five challenges');
 const theme=p.parseTheme(JSON.parse(readFileSync(resolve(p.root,'themes/doom-holiday/theme.json'),'utf8')));
 const cs=p.parseChallenges(JSON.stringify({challenges:catalog}),theme.world.maps.map(m=>m.id),false);
 if(cs.reduce((n,c)=>n+c.points,0)!==350)throw Error('Adventure must total 350 points');
 if(new Set(cs.flatMap(c=>c.flags)).size!==5||cs.some(c=>!c.caseSensitive||c.flags.length!==1))throw Error('Require five unique case-sensitive flags');
 p.validateProgressionDependencies(cs,theme.world.entities);
 const world=p.createWorld(theme.world);
 for(const c of cs){
  if(!p.challengeLocationAvailable(world,cs,c.map,c.location.x,c.location.y,c.id,c))throw Error(`Invalid footprint: ${c.id}`);
  const spawn=world.mapInfo(c.map).spawn,queue=[spawn],seen=new Set([`${spawn.x},${spawn.y}`]);let reachable=false;
  for(let i=0;i<queue.length;i++){
   const pos=queue[i];if(Math.abs(pos.x-c.location.x)+Math.abs(pos.y-c.location.y)<=2)reachable=true;
   for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const x=pos.x+dx,y=pos.y+dy,key=`${x},${y}`;
    if(!seen.has(key)&&!world.blocked(c.map,x,y)){seen.add(key);queue.push({x,y});}}
  }
  if(!reachable)throw Error(`Unreachable: ${c.id}`);
 }
 return cs;
}
export async function buildPacks(platform,output){
 const p=await platformModules(platform),cs=await validateCatalog(createCatalog(),platform);
 const theme=p.parseTheme(JSON.parse(readFileSync(resolve(p.root,'themes/doom-holiday/theme.json'),'utf8')));
 const assets={'theme.yaml':p.strToU8(p.stringify(theme))};
 for(const path of p.themeAssetPaths(theme))assets['assets'+path]=new Uint8Array(readFileSync(resolve(p.root,'public','.'+path)));
 mkdirSync(output,{recursive:true});
 writeFileSync(resolve(output,'doom-theme.zip'),p.zipSync(assets,{level:6}));
 writeFileSync(resolve(output,'doom-content.zip'),p.zipSync({'content.yaml':p.strToU8(p.stringify({format:'quest-content',version:1,challenges:cs}))},{level:6}));
 writeFileSync(resolve(output,'challenges.yaml'),p.stringify({challenges:cs}));
 writeFileSync(resolve(output,'private-manifest.json'),JSON.stringify({release_id:'dw26-v2',flags:Object.fromEntries(cs.map(c=>[c.id,c.flags[0]])),maximum_points:350},null,2)+'\n',{mode:0o600});
 return cs;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const args=process.argv.slice(2);const value=(name,fallback)=>{const i=args.indexOf(name);return i<0?fallback:args[i+1];};
 if(args.includes('--help')){console.log('node tools/build_content.mjs --platform PATH --output DIR');process.exit(0);}
 try {await buildPacks(value('--platform','build/references/CTF-RPG'),value('--output','release/dw26-v2/admin'));console.log('5 challenges; 5 unique flags; 350 points; 0 placement errors');}
 catch(error){console.error(error.message);process.exitCode=1;}
}
