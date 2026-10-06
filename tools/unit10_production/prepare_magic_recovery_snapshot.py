#!/usr/bin/env python3
"""Prepare-only native boat recovery observer. Never launches an emulator.

Default stop is the first genuine native12 zero-input wait. --through port
prepares the same finite observer with one causal A pulse and the native tail.
All candidate, source, source-run, state, CPU, and helper identities are pinned.
"""
from pathlib import Path
import argparse, copy, hashlib, json, re, shutil, subprocess
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT.parent
REF = ROOT / 'route_reference.json'
ROM = WORK / 'rs1-unit10-sheryl/build-v4/candidate.sfc'
BUILD = ROM.with_name('build.json')
CANDIDATE = 'ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b'
BUILD_SHA = 'd2aa35f270c52517ff45a63820b6a51de006f06a0b9e03d37e8a3e771d9bdb21'
OLD_SHA = '01787cb19de6ce72f64c9258ac26f18b1234632f0c2336aa8ac90afa28a52dca'

def need(v, message):
    if not v: raise ValueError(message)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b): return hashlib.sha256(b).hexdigest()
def rec(p): return {'path': str(p.resolve()), 'sha256': sha(p)}
def off(bus): return (bus >> 16) * 0x8000 + (bus & 0x7fff)
def lua(v):
    if isinstance(v, dict): return '{' + ','.join('[' + (str(k) if isinstance(k, int) else json.dumps(k)) + ']=' + lua(x) for k, x in v.items()) + '}'
    if isinstance(v, list): return '{' + ','.join(map(lua, v)) + '}'
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, bool): return str(v).lower()
    if v is None: return 'nil'
    return str(v)
def once(s, old, new):
    need(s.count(old) == 1, 'Unique observer replacement: ' + old[:80])
    return s.replace(old, new)
def stack_frame(rom, start, end, size):
    b = rom[off(start):off(end)]
    need(b[:2] == bytes.fromhex('8b0b') and len(b) == 2 + 3 * size // 2, 'Actual DB/DP/PEA frame extent')
    words = [b[i+1:i+3] for i in range(2, len(b), 3)]
    need(all(b[i] == 0xf4 for i in range(2, len(b), 3)), 'Actual PEA frame instructions')
    return b''.join(reversed(words))
def map_records(rom):
    need(rom[0xc002a:0xc002c] == bytes.fromhex('7d8c'), 'Native harbor pointer')
    p = 0xc0c8e; template = None; rows = []
    while rom[p] != 255:
        if rom[p] == 254:
            need(template is not None, 'Compressed native record template')
            r = bytearray(template); r[1:4] = rom[p+1:p+4]; p += 4
        else:
            n = 9 + rom[p+8]; r = bytearray(rom[p:p+n]); template = bytes(r); p += n
        rows.append(dict(condition=r[0], minimum=r[1] >> 4, maximum=r[1] & 15, xy=r[2:4].hex(), settings=r[4], kind=r[5], event=int.from_bytes(r[6:8], 'little')))
    need(p == 0xc0ce3 and len(rows) == 10, 'Native harbor record extent')
    need(rows[0] == dict(condition=0, minimum=0, maximum=15, xy='4348', settings=17, kind=18, event=255), 'Native actor06 record')
    return rows

def static():
    ref = json.loads(REF.read_text()); need(sha(ROM) == CANDIDATE and sha(BUILD) == BUILD_SHA, 'Pinned current candidate and build')
    b = json.loads(BUILD.read_text()); rom = ROM.read_bytes()
    need(b['sha256'] == CANDIDATE, 'Build candidate identity')
    for r in b['owned_ranges']:
        need(digest(rom[r['start']:r['end']]) == r['data_sha256'], 'Current owned bytes: ' + r['owner'])
    for r in ref['retained_current_ranges']:
        need(digest(rom[int(r['file_start'],16):int(r['file_end_exclusive'],16)]) == r['sha256'], 'Return range: ' + r['owner'])
    for key in ('old_native_contact_body_observer', 'capture', 'current_return_source', 'current_speaker_source'):
        p = Path(ref['helpers'][key]['path']); need(sha(p) == ref['helpers'][key]['sha256'], 'Source identity: ' + key)
    old = Path(ref['helpers']['old_native_contact_body_observer']['path']); need(sha(old) == OLD_SHA, 'Reviewed legacy observer')
    # Current C0D6 is the Sheryl outer hook. X0072 takes its native branch,
    # restores P/A/X/Y, and JMLs 00980C. It adds no persistent wrapper frame.
    need(rom[0xc0d6:0xc0da] == bytes.fromhex('2200b021'), 'Current C0D6 JSL hook')
    outer = 0x10b000; native = off(0x210000 + b['labels']['outer']['native'])
    need(rom[outer:outer+12] == bytes.fromhex('08c23048da5ae0ff00f00382'), 'Outer X00FF classification')
    disp = int.from_bytes(rom[outer+12:outer+14], 'little', signed=True)
    need(outer+14+disp == native and rom[native:native+10] == bytes.fromhex('c2307afa68285c0c9800'), 'Native branch is balanced and tail-jumps')
    for a, h in [(0x180c,'4c4593'),(0x1345,'202a9f6b'),(0x1fad,'20a5a0'),(0x114b1e,'1210'),(0x23c6,'b59e48aba19c48a90048ab6860'),(0x5d06,'220c800029ffd00d2209800029f0f0e9'),(0x5d14,'f0e99cbe16800529808dbe16'),(0x201b8,'a6028e42218606')]:
        need(rom[a:a+len(bytes.fromhex(h))] == bytes.fromhex(h), 'Actual native ABI bytes at ' + hex(a))
    n = copy.deepcopy(b['magic']['return_nine']); t = b['magic']['speaker']
    nine_frame = stack_frame(rom, n['scene_labels']['scene_entry'], n['scene_labels']['locals_ready'],40)
    tail_frame = stack_frame(rom, t['actor_labels']['entry'],t['actor_labels']['locals_ready'],12)
    for actor in n['actors']:
        i=actor['actor']-7; actor['total_tiles']=sum(v&15 for v in actor['approach']+actor['departure'])
        actor['update_cap']=int.from_bytes(nine_frame[7+3*i:9+3*i],'little')+16*actor['total_tiles']+len(actor['approach'])+len(actor['departure'])+7
    need(max(x['update_cap'] for x in n['actors']) == 667, 'Source update cap')
    return ref,b,rom,n,t,nine_frame,tail_frame

def observer(old):
    s = old.read_text()
    # Exact restore CPU is from the current producer. All dependent stack
    # addresses preserve the verified native frame deltas, never old CPU pins.
    s=s.replace("s['cpu.sp']==0x1f14", "s['cpu.sp']==c.restore_cpu.sp")
    s=s.replace("s['cpu.sp']==0x1f06", "s['cpu.sp']==c.restore_cpu.sp-14")
    s=s.replace("s['cpu.sp']==0x1ed8", "s['cpu.sp']==c.restore_cpu.sp-60")
    s=s.replace("s['cpu.sp']==0x1f0d", "s['cpu.sp']==c.restore_cpu.sp-7")
    s=s.replace("s['cpu.sp']==0x1ef4", "s['cpu.sp']==c.restore_cpu.sp-32")
    s=s.replace('raw(0x1ef5,12)', 'raw(c.restore_cpu.sp-31,12)')
    s=s.replace('raw(0x1f0e,7)', 'raw(c.restore_cpu.sp-6,7)')
    s=s.replace('0x1e00,0x1ea7', '0x1e00,c.restore_cpu.sp-0x6d')
    s=s.replace('compatibility_switch=true,compatibility_receipt_sha256=c.compatibility_receipt_sha256','compatibility_switch=false,same_candidate=true')
    s=s.replace('compatibility_switch=true,helper_executed=false','compatibility_switch=false,same_candidate=true,helper_executed=false')
    s=s.replace('ACTUAL_NATIVE_CONTACT_WITH_EXPLICIT_ROM_SWITCH','ACTUAL_SAME_CANDIDATE_NATIVE_CONTACT')
    # Bind original parameters once; per-effect guards already require exact
    # pair/cache restoration. Original BGM driver caches its incoming pair.
    s=once(s,"source={inventory=raw(0x101d,124)}", "H.audio_pair=rw(0x1702);H.audio_cache=rw(0x1706);H.context=raw(0x1ff00,16);source={inventory=raw(0x101d,124)}")
    s=s.replace('rw(0x1702)==0x4f0f and rw(0x1706)==0x4f0f','rw(0x1702)==H.audio_pair and rw(0x1706)==H.audio_pair')
    s=once(s,"local destinationCount=nil", "local destinationCount=nil;local nativeBgmPair=nil;local nativeBgmCalls=0")
    s=once(s,"local waitArmed=nil;local waitZeros=0;local waitReleased=false", "local waitArmed=nil;local waitZeros=0;local waitReleased=false;local waitAdvanced=false;local acknowledgments=0;local pulseStarted=false")
    s=s.replace('rw(0x129c)==0xcb1f','rw(0x129c)==0xcb1e')
    start=s.index('cb(0x00dd14,function()');end=s.index('cb(0x00bebd',start)
    s=s[:start]+'''cb(0x00dd14,function()
 if phase~='prefix'then return end
 local v=emu.getState()
 if not need(r(0x129e)==0x22 and rw(0x129c)==0xcb1e and rw(0x129f)==0xcba7,'EXACT_RETURN_NATIVE12_WAIT')then return end
 if v['cpu.a']&255==0 then
  waitZeros=waitZeros+1
  if waitZeros==1 then
   record('RETURN_NATIVE12_WAIT');out('recovery_dialogue.png',emu.takeScreenshot())
   if c.through=='native12'then finish('PASS_NINE_NATIVE12_WAIT_REVIEW');return end
  end
  if waitZeros==4 then waitArmed=frame;record('NORMAL_A_ARMED_AFTER_TEXT_WAIT')end
 else
  if not need(waitArmed~=nil and pulseStarted and not waitReleased and v['cpu.a']&255==0x80 and v['cpu.ps']&2==0,'HELD_A_CAUSAL_FALLTHROUGH')then return end
  record('NATIVE_HELD_A_FALLTHROUGH')
 end
end)
local function acknowledge(path)
 if phase~='prefix'then return end
 if not need(r(0x129e)==0x22 and rw(0x129c)==0xcb1e and rw(0x129f)==0xcba7 and waitArmed~=nil and pulseStarted and not waitReleased and emu.getState()['cpu.a']&0x80~=0,'ONE_RETURN_TEXT_ACK')then return end
 waitReleased=true;acknowledgments=acknowledgments+1;record('RETURN_NATIVE12_ACK_'..path)
end
cb(0x00dd16,function()acknowledge('HELD')end)
cb(0x00dd1b,function()acknowledge('FRESH')end)
cb(0x00a0a5,function()
 if phase=='prefix'and r(0x129e)==0x22 and rw(0x129c)==0xcb1f then
  if not need(waitReleased and acknowledgments==1 and not waitAdvanced and rw(0x129f)==0xcba7,'NATIVE12_ADVANCED_TO_CLOSE')then return end
  waitAdvanced=true;record('NATIVE12_ADVANCED_TO_CLOSE')
 end
end)
-- This original driver performs LDX $02; STX $2142; STX $06.
cb(0x0481b8,function()
 if phase=='exit'then nativeBgmPair=rw(0x1702);nativeBgmCalls=nativeBgmCalls+1;record('NATIVE_BGM_PAIR_SEND')end
end)
cb(0x0481bf,function()
 if phase=='exit'then need(nativeBgmPair~=nil and rw(0x1706)==nativeBgmPair,'NATIVE_BGM_PAIR_CACHED')end
end)
''' + s[end:]
    s=once(s,'if not need(init47==12 and init4a==1','if not need(waitAdvanced and acknowledgments==1 and init47==12 and init4a==1')
    s=once(s," emu.setInput({a=press,b=false", " if press and not pulseStarted then pulseStarted=true;record('ONE_NATIVE_A_PULSE_BEGIN')end\n emu.setInput({a=press,b=false")
    s=once(s,'expected_destination_actor_count=destinationCount}', 'expected_destination_actor_count=destinationCount,normal_A_acknowledgments=acknowledgments,wait_advanced=waitAdvanced,ordinary_A_pulses=pulseStarted and 1 or 0,original_audio_pair=H.audio_pair,original_audio_cache=H.audio_cache,native_BGM_calls=nativeBgmCalls,final_audio_pair=rw(0x1702),final_audio_cache=rw(0x1706)}')
    # Preserve the original complete tail gate; native cache may be untouched
    # only when it already equals the entry pair. No invented literal4F0F.
    s=once(s,"if not need(loads==1 and clears==1 and motion==1 and draws>0", "if not need((nativeBgmCalls==0 or nativeBgmPair==H.audio_pair)and loads==1 and clears==1 and motion==1 and draws>0")
    s=once(s,"if not need(raw(0x1133,2)..raw(0x1444,1)..raw(0x1463,1)..raw(0x1488,2)==c.destination_actor06,'NATIVE_ACTOR06_REBUILT')then return end", "if not need(raw(0x1133,2)..raw(0x1444,1)..raw(0x1463,1)..raw(0x1488,2)==c.destination_actor06,'NATIVE_ACTOR06_REBUILT')then return end\n if not need(raw(0x1ff00,18)==string.rep(string.char(0),18)and r(0x10fc)==0,'CURRENT_CONTEXT_AND_BOAT_CLEARED')then return end")
    s=once(s,"for _,labels in ipairs({c.bridge,c.scene,c.audio})", """cb(0x00980c,function()
 if phase~='prefix'then return end
 local s=state()
 for _,k in ipairs({'a','x','y','ps','d','dbr','emulationMode'})do if not need(s['cpu.'..k]==c.restore_cpu[k],'CURRENT_OUTER_NATIVE_ABI_'..k)then return end end
 need(s['cpu.sp']==c.restore_cpu.sp-3 and raw(s['cpu.sp']+1,3)==string.char(0xd9,0xc0,1),'CURRENT_OUTER_NATIVE_JSL_FRAME');record('CURRENT_OUTER_NATIVE_DELEGATION')
end)
for _,labels in ipairs({c.bridge,c.scene,c.audio})""")
    # Required current 18-byte contract: low16 remain inactive, last2 are
    # native Magic scope. The old unrelated 66-byte guard is not injected.
    s=once(s,"local function guards()\n local s=state()", "local function guards()\n local s=state()\n if not need(raw(0x1ff00,16)==H.context,'CURRENT_BODY_CONTEXT')then return false end")
    s=once(s,"local function protected(expectedX)\n return need(", "local function protected(expectedX)\n if not need(raw(0x1ff00,16)==H.context,'CURRENT_TAIL_CONTEXT')then return false end\n return need(")
    need(s.count('emu.loadSavestate(')==1 and 'emu.write(' not in s and 'emu.setState(' not in s and 'emu.createSavestate' not in s, 'One restore; zero RAM/CPU/ROM edits; shared capture only')
    need('compatibility_switch=true' not in s and 'c.drain_' not in s and '0x4f0f' not in s, 'No switch/drain/literal audio pin')
    return '-- Prepared current-candidate observer. No emulator execution by preparer.\n'+s

def bind(a, meta, obs):
    ref,b,rom,n,t,nine_frame,tail_frame=meta
    d=a.source_run.resolve(); out=a.out.resolve()
    need(d.is_relative_to(ROOT) and d != ROOT, 'Source must be the CURRENT strengthened lineage, not legacy or weak state')
    need(out.is_relative_to(ROOT) and not out.exists(), 'Fresh strengthened output directory required')
    pre=json.loads((d/'preflight.json').read_text());rt=json.loads((d/'runtime.json').read_text());receipt=json.loads((d/'result.json').read_text())
    need(rt['exit_code']==0 and not rt.get('timeout',False), 'Producer process completed')
    need(receipt['result']=='PASS_NATIVE_BOAT_NPC_CALL' and receipt['setup_writes']==0, 'Genuine zero-setup boat producer')
    need(pre['inputs']['rom']['sha256']==CANDIDATE and sha(Path(pre['inputs']['rom']['path']))==CANDIDATE and pre['setup_mutations']==[], 'Same candidate producer and no setup edits')
    for name in ('final.mss','final.ram','result.json','observer.lua','job.lua','preflight.json'):
        need(name in rt['files'] and sha(d/name)==rt['files'][name], 'Producer artifact: '+name)
    r=(d/'final.ram').read_bytes();need(len(r)==0x20000,'Full WRAM geometry')
    cpu=receipt.get('restore_cpu')
    need(cpu is not None and set(('k','pc','a','x','y','ps','d','dbr','sp')).issubset(cpu), 'Producer exact CPU required')
    cpu=dict(cpu);cpu['emulationMode']=False
    for k,v in dict(k=1,pc=0xc0d6,x=0x72,d=0x1800,dbr=1).items():need(cpu[k]==v,'Actual native contact ABI '+k)
    need(cpu['ps']&0x30==0x20 and 0x1f00<=cpu['sp']<=0x1fff,'Native M8/X16 and stack domain')
    rw=lambda p:int.from_bytes(r[p:p+2],'little')
    need(rw(0x15e0)&0xfff==0xf4 and rw(0x100b)==0x301e and rw(0x112b)==0x301d and r[0x11a0]&0x30==0x30,'Actual west boat approach')
    need(r[0x10f9]==0x20 and r[0x10fc]==0 and r[0x1ff00:0x1ff12]==bytes(18) and r[0x129b]==0,'Accepted progression and inactive context')
    need(rw(0x18f0)==0x72 and rw(0x180a)==4 and rw(0x18f6)==0x41,'Genuine native0072 request')
    need(rw(0x112b)==rw(0x1017) and not r[0x1167]&0x40 and rw(0x11b2)==rw(0x15e6),'Original boat record matches')
    need(r[0x101d:0x1099]==b'\xff'*124,'Naturally empty pre-grant inventory')
    for i in range(6,29):need(r[0x1400+i]==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'SOURCE_GATE_NOT_READY: native actor motion '+str(i))
    out.mkdir();(out/'home').mkdir();shutil.copyfile(obs,out/'observer.lua');shutil.copyfile(Path(ref['helpers']['capture']['path']),out/'capture.lua')
    (out/'input_cpu.json').write_text(json.dumps(cpu,indent=2)+'\n')
    c=dict(output=str(out),state=str(d/'final.mss'),reference_ram=str(d/'final.ram'),capture_helper=str(out/'capture.lua'),restore_cpu=cpu,state_sha256=sha(d/'final.mss'),ram_sha256=sha(d/'final.ram'),cpu_sha256=sha(out/'input_cpu.json'),source_rom_sha256=CANDIDATE,target_rom_sha256=CANDIDATE,entry_cursor={str(i):r[0x1165+i]for i in range(6,29)},through=a.through,side='candidate',bridge=n['bridge_labels'],scene=n['scene_labels'],audio=n['audio_labels'],actors=n['actors'],scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,nine_frame_hex=nine_frame.hex(),G=t['gateway_labels'],L=t['actor_labels'],west=t['west'],west_hold=t['west_end']-5,frame_hex=tail_frame.hex(),destination_actor06_hex='43481112ff00',destination_records=map_records(rom))
    (out/'job.json').write_text(json.dumps(c,indent=2)+'\n')
    (out/'job.lua').write_text('local c='+lua(c)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.nine_frame_bytes=bytes(c.nine_frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n')
    for name in ('job.lua','observer.lua','capture.lua'):subprocess.run(['texluac','-p',str(out/name)],check=True)
    inputs={k:v for k,v in pre['inputs'].items() if k in ('rom','runner','core')}
    inputs.update({k:rec(p) for k,p in dict(build=BUILD,reference=REF,state=d/'final.mss',ram=d/'final.ram',cpu=out/'input_cpu.json',producer_result=d/'result.json',producer_runtime=d/'runtime.json',producer_preflight=d/'preflight.json',observer=out/'observer.lua',job=out/'job.lua',capture=out/'capture.lua').items()})
    for k,v in inputs.items():need(sha(Path(v['path']))==v['sha256'],'Bound input identity: '+k)
    report=dict(status='CURRENT_NATIVE_RECOVERY_PREPARED_NOT_RUN',inputs=inputs,previous=d.name,source_run=str(d),setup_mutations=[],same_candidate=True,compatibility_switch=False,helper_executed=False,helper_adopted=False,state_loads=1,runtime_started=False,through=a.through,ordinary_input='all released; at most one A pulse only in port mode after four observed native12 zero waits at22:CB1E; DD16 orDD1B once then fetchCB1F',prefix_frame_cap=128,nine_update_cap=667,nine_frame_cap=669,tail_frame_cap=768,total_frame_cap=1565,diagnostics_policy='Preserve all FAIL results and all runtime diagnostics; gameplay evidence is not a clean runtime claim.',entry_audio_pair=f'{rw(0x1702):04X}',entry_audio_cache=f'{rw(0x1706):04X}',stack_abi='Exact current CPU plus balanced current outer native tail jump; SP-relative original return frames preserved')
    (out/'preflight.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source-run',type=Path);p.add_argument('--out',type=Path);p.add_argument('--through',choices=('native12','port'),default='native12');p.add_argument('--validate-only',action='store_true');a=p.parse_args()
    need((a.source_run is None)==(a.out is None),'source-run and out are required together')
    need(not a.validate_only or a.source_run is None,'validate-only does not bind input')
    meta=static();ref=meta[0];obs=HERE/'observe_recovery.lua';obs.write_text(observer(Path(ref['helpers']['old_native_contact_body_observer']['path'])))
    subprocess.run(['texluac','-p',str(obs)],check=True)
    report=dict(status='OBSERVER_SOURCE_VALIDATED_UNBOUND_NOT_RUN',candidate=rec(ROM),build=rec(BUILD),observer=rec(obs),preparer=rec(Path(__file__)),read_only=True,runtime_started=False,current_outer_hook_verified=True,native12_cursor='22:CB1E',next_close='22:CB1F',native_ack_paths=['00:DD16','00:DD1B'],audio_policy='Capture original pair/cache, verify each effect restore, verify original BGM send/cache semantics; no fixed parameter literal',required_bind_inputs=['CURRENT strengthened boat directory with final.mss/final.ram/result.json.restore_cpu/preflight.json/runtime.json and native PASS_NATIVE_BOAT_NPC_CALL'],remaining_bind_points=['Actual native boat full WRAM and exact CPU','Native06..1C motion gates all quiet','Parent choice: stop at native12 for review, or continue through original port with one ordinary A'],no_helper=True,no_rom_switch=True)
    if a.source_run is not None:report=bind(a,meta,obs)
    (HERE/'prepared_source.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
