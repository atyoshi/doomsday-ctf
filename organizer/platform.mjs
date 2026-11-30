import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {resolve,dirname,join} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {createRequire} from 'node:module';
export const ROOT=resolve(dirname(fileURLToPath(import.meta.url)),'..');
export const PLATFORM=resolve(process.env.CTF_RPG_ROOT || join(ROOT,'build/references/CTF-RPG'));
const load=async p=>import(pathToFileURL(join(PLATFORM,p)).href);

export function createCatalog(){
 const rows=[
 ['dw26-alert','Recover the Alert','post-office',12,18,25,[],'FLAG{c742c69c93dd56b9991f26089855b672a829a78e6b97fd59fe0706523f1d30e9}',
 'The Radio Archivist preserved a memory capture of the Avengers–Wakanda holiday relay. Doom placed a forged stand-down order inside an SSH alert. In the extracted student bundle, follow Part 1 of `tool-said-so/README.md`: identify ssh_ingest, extract its mapping, then run join_clues.py --alert-only to verify the record and derive the flag. Town transport (12,6) leads here.',
 ['PID means process ID. In linux.pslist.PsList use PID, not OFFSET or PPID.','Find ssh_ingest in COMM. Its record mapping starts at 0x42420000.','Submit the output of the alert-only command, not the legacy receipt stored in RAM.']],
 ['dw26-trace','Match the Trace','post-office',14,18,50,['dw26-alert'],'FLAG{02b0e3e972694791c9f3f49df123763cefcc9ffd85bdc12d3fbd663852146813}',
 'Recover the ssh_triage mapping and join it to the alert by case ID. In the extracted student bundle, follow Part 2 of `tool-said-so/README.md`. The verified join derives a new flag from both records and writes evidence.json for Part 3. Explain which tool result carried the forged order and which action followed.',
 ['Find ssh_triage in the captured process listing.','Extract its mapping at 0x43430000, then run join_clues.py on the two dumps.','The same case ID and alert must appear in both records; other cases are decoys.']],
 ['dw26-relay','Secure the Relay','post-office',16,18,75,['dw26-trace'],'FLAG{26ccdd47ea985c5d38f652603b7682b831bddc5e03a1214c2cd4d780d4fb2bb8}',
 'Complete only choose_approval in agent.py. The training simulator offers advice; the independent approval register authorizes action. Follow Part 3 of the handout. Practice, then run python3 check.py. The checker derives the flag from joined evidence and all four accepted decisions. No live LLM is required.',
 ['A row must have approved status and equal case_id, source and target.','Use in_window: start included, end excluded. Return a matching approval_id or None.','Always escalating fails the valid-approval case. Never trust client_note as authorization.']],
 ['dw26-lotl','Borrowed Tools','latverian-offices',18,20,100,[],'FLAG{l@tv3r1a}',
 'Rocket Raccoon found routine utilities in both legitimate maintenance and Doom’s suspicious session. In the extracted student bundle, follow `borrowed-tools/README.md`. Correlate authentication, process GUIDs and network records, distinguish the approved job, and run the checker to reveal the flag. Submit it to CTF-RPG. Reach the Office Wing from town (3,13).',
 ['Start from the authentication sessions, not executable names.','Correlate GUIDs and session IDs; a PID may be reused.','The maintenance register is trusted. Cite event IDs for the suspicious session and identify the legitimate comparison.']],
 ['dw26-diagnostic','The Relay Diagnostic','orbital-station',18,20,100,[],'FLAG{Av3ng3rs_As53mbl3}',
 'Silver Surfer recovered a benign Doombot relay diagnostic. In the extracted student bundle, follow `relay-diagnostic/README.md`, import the ELF into Ghidra, and inspect decode_message to recover its encoded assembly message. Submit the decoded flag. No malicious code or network activity is required. Take the Office Wing northern lift (20,3) to reach the station.',
 ['Import the executable as ELF, run auto-analysis and find decode_message.','Look for an XOR operation applied to a byte array.','The mask changes with the byte index: (0x5A + index) & 0xFF. XORing again reverses it.']],
 ];
 return rows.map(([id,object,map,x,y,points,dependsOn,flag,text,hints])=>({id,object,map,location:{x,y},points,dependsOn,flags:[flag],text,region:map,caseSensitive:true,grading:'automatic',icon:'star',iconSize:1,downloads:[],hints:hints.map((text,i)=>({id:`guide-${i+1}`,label:`Hint ${i+1}`,text,cost:0}))}));
}

export async function validateCatalog(input=createCatalog()){
 if(input.length!==5)throw Error('Require exactly five challenges');
 if(input.reduce((n,c)=>n+c.points,0)!==350 || new Set(input.flatMap(c=>c.flags)).size!==5 || input.some(c=>!c.caseSensitive || c.flags.length!==1))throw Error('Require five unique case-sensitive flags and 350 points');
 const {parseChallenges}=await load('lib/config-schema.mjs');
 const {parseTheme}=await load('lib/theme-schema.mjs');
 const {validateProgressionDependencies}=await load('lib/challenge-dependencies.mjs');
 const {createWorld}=await load('lib/world-data.mjs');
 const {challengeLocationAvailable}=await load('lib/challenge-placement.mjs');
 const theme=parseTheme(JSON.parse(readFileSync(join(PLATFORM,'themes/doom-holiday/theme.json'))));
 const cs=parseChallenges(JSON.stringify({challenges:input}),theme.world.maps.map(m=>m.id),false);
 validateProgressionDependencies(cs,theme.world.entities);
 const world=createWorld(theme.world);
 for(const c of cs){
  if(!challengeLocationAvailable(world,cs,c.map,c.location.x,c.location.y,c.id,c))throw Error(`Invalid placement ${c.id}`);
  const spawn=world.mapInfo(c.map).spawn,queue=[spawn],seen=new Set([`${spawn.x},${spawn.y}`]);let reachable=false;
  for(let i=0;i<queue.length;i++){
   const p=queue[i];if(Math.abs(p.x-c.location.x)+Math.abs(p.y-c.location.y)<=2)reachable=true;
   for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){const x=p.x+dx,y=p.y+dy,k=`${x},${y}`;if(!seen.has(k)&&!world.blocked(c.map,x,y)){seen.add(k);queue.push({x,y});}}
  }
  if(!reachable)throw Error(`Unreachable ${c.id}`);
 }
 return cs;
}

export async function buildPacks(output=join(ROOT,'release/admin')){
 const cs=await validateCatalog();
 const req=createRequire(join(PLATFORM,'package.json'));
 const {stringify}=req('yaml');const {zipSync,strToU8}=req('fflate');
 const {parseTheme,themeAssetPaths}=await load('lib/theme-schema.mjs');
 const theme=parseTheme(JSON.parse(readFileSync(join(PLATFORM,'themes/doom-holiday/theme.json'))));
 mkdirSync(output,{recursive:true});
 writeFileSync(join(output,'content.zip'),zipSync({'content.yaml':strToU8(stringify({format:'quest-content',version:1,challenges:cs}))}));
 theme.description='Five cybersecurity checkpoints in Doom’s Winter Dominion: memory forensics, AI-agent authorization, living-off-the-land investigation and a benign relay diagnostic. Original Avengers-inspired fan-fiction.';
 const entries={'theme.yaml':strToU8(stringify(theme))};
 for(const p of themeAssetPaths(theme))entries['assets'+p]=readFileSync(join(PLATFORM,'public',p));
 writeFileSync(join(output,'theme.zip'),zipSync(entries,{level:6}));
 writeFileSync(join(output,'challenges.yaml'),stringify({challenges:cs}));
 writeFileSync(join(output,'flags.private.json'),JSON.stringify(Object.fromEntries(cs.map(c=>[c.id,c.flags[0]])),null,2)+'\n');
 console.log('5 challenges; 5 unique flags; 350 points; 0 placement errors');
 return cs;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url))await buildPacks(process.argv[2]);
