#!/usr/bin/env python3
"""Verify one immutable natural-Sheraha reset/title-LOAD pair; local evidence only.

No assert-based acceptance: normal and -O use the same checks. Existing native
transfer checker supplies only ROM sequence/BRR decoding. This is neither a
new two-loop test nor an all-slots/all-progress persistence matrix.
"""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, re, struct
from pathlib import Path

REF='37d26fd7e61acad9dc360d3deeccd9e06425cd72'
PINS={
 'sfc':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'spc':'be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'candidate':'737e6f5bbc0cae39ee79c86090573c4dff51576e12440e580b6df45cae319248',
 'predecessor':'8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77',
 'transfer_checker':'107312c89dd27eaf6b0ec4eba85898f9c968acc6e1e231ff522ef3bc83bf0d00',
}
SOURCE_PINS={'README.md': '7242fe97a7cfedafab4f15e7e7d304507c43983ea5016246d26fb2d9b3b3db63', 'checkpoints__UNIT9_SONG30_TRANSFER_2026-10-04.md': 'd3c3b32aa1dfd5c79c0144a27290cbf4aef6a2f1c801d8e953e1ee256ff2b889', 'docs__operations__WORKFLOW.md': '88c6631be58085a2369471db91a702a59edfd53ab92e0650d396aa6808a3f575', 'docs__plans__SFC_REMAINING_WORK_PLAN_APPROVED_2026-09-27.md': 'eb319a16b94148e0428093b8be4d8f401c040e631034131ede858f5533854b54', 'research__confirmed__SFC_UNIT9_NATIVE_LOAD_2026-10-03.md': 'e79288c9877229bc8f12a620f6dfb64983c0d44564af3abb98243ef2e28ab21d', 'research__confirmed__SFC_UNIT9_NATIVE_MENU_SAVE_2026-10-03.md': 'b53b19745ad9d3fa76b49b450935f89a7eddd5153ddd096fd18132ac6232297f', 'research__evidence__UNIT9_SHERYL_COUNTER_A_2026-10-03.json': '5992680a814f3df0e124ad1f70bed79055068f1d93fd600d435306beb2f198cc', 'research__evidence__UNIT9_SHERYL_MAPAA_2026-10-03.json': 'ab89c1a85016cee5fa9b063a27f4ab4447509e7be656df6e4dcc8f7a0f2fd359', 'tools__unit9_native_load_probe.lua': '6071ec345d58a15c8e40feba16eebc764aff83710b9b2652722bd47febf38055', 'tools__unit9_native_load_replay.py': 'f487d684b6eb7a3451c659214adb22b369b632757af9e4cf62b46a7ecabdc0e8', 'tools__unit9_native_menu_save_probe.lua': 'd2cc9638bbd8abdce9a8e995a509ec5b6221ed15bb2ed8ee00f6f2036a407bf8', 'tools__unit9_sheryl_mapaa_replay.py': '35c7d86001299d594752e7235801421c7eb57296e174e2531b85b4241bbe9315'}
STATE_PINS={'target':'45a6bc6664ce674cdb42789b1ee4808cc1465a011ae95aed642b0160340224b0','predecessor':'a75f3faaffeb76e5103e7a89e5b99d3482cf9a158dd0abb6c4950f33df23b95b'}
SRAM='130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1'
APPROACH='0ece419c0de04622c435c7718242cf514317a9adab413a6b61135cff65c1796a'
ABI=['a','x','y','ps','d','dbr','sp','emulationMode','k','pc']

def require(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fh(p):return sha(Path(p).read_bytes())
def canon(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def word(b,p):return int.from_bytes(b[p:p+2],'little')
def state_bytes(b):
 out={}
 for l in b.decode().splitlines():
  k,v=l.split('=',1);require(k not in out,'Duplicate CPU key')
  try:v=int(v)
  except ValueError:pass
  out[k]=v
 return out

def trace_bytes(b):
 out=[]
 for l in b.decode().splitlines():
  z=l.split('\t');d=dict(frame=int(z[0]),tag=z[1]);d.update(t.split('=',1)for t in z[2:]if t);out.append(d)
 return out

def sound(spc,dsp,song,original,accepted,transfer):
 require(len(spc)==65536 and len(dsp)==128,'Audio dump size')
 seq=transfer.sequence(original,accepted,song)
 require(spc[0x2000:0x2000+len(seq)]==seq,'Resident sequence differs')
 require(spc[0x800:0x1b03]==accepted[0x800:0x1b03],'Resident original driver differs')
 require(spc[0x3000:0x4800]==accepted[0x3000:0x4800],'Fixed BRR samples differ')
 ids=[1,8]if song==0x30 else struct.unpack_from('<16H',original,0x24980+song*32)
 samples=[];echo=dsp[0x6d]*256
 require(echo==0xc000 and echo+(dsp[0x7d]&15)*0x800<=0xe800,'Echo bounds')
 for slot,sid in enumerate(ids):
  if not sid:continue
  start=word(spc,0x1f80+slot*4);loop=word(spc,0x1f82+slot*4);data=transfer.sample(original,sid);ix=sid-1
  require(0x4800<=start and start+len(data)<=echo,'BRR placement')
  require(spc[start:start+len(data)]==data,'Resident BRR differs')
  require(loop-start==word(original,0x25180+ix*2),'BRR loop offset')
  require(spc[0x1e60+slot]==original[0x25200+ix],'Sample tuning')
  require(spc[0x1ec0+slot*2:0x1ec2+slot*2]==original[0x25240+ix*2:0x25242+ix*2],'Sample ADSR')
  samples.append(dict(slot=slot,sample_id=sid,start=f'{start:04X}',bytes=len(data),sha256=sha(data),relative_loop=loop-start))
 return dict(song=f'{song:02X}',sequence_bytes=len(seq),sequence_sha256=sha(seq),driver_and_fixed_brr_unchanged=True,samples=samples)

def case(directory,name,original,accepted,transfer,override=None):
 override=override or{}
 def read(n):return override[n]if n in override else(directory/n).read_bytes()
 rs=trace_bytes(read('trace.tsv'));by={}
 for row in rs:by.setdefault(row['tag'],[]).append(row)
 def one(t):require(len(by.get(t,[]))==1,'Expected one '+t);return by[t][0]
 result=json.loads(read('result.json'))
 expected=dict(result='NATIVE_LOAD_FIELD_RETURN',frames=638,loads=4,reset_clear_entries=2,awards=0,stores=0,battles=0,roots=0,saves=0,music_calls=7,scope='0000',flagbyte=13,depth=0,mode=0)
 require(result==expected,'Runtime result/counts')
 require(not read('sram_writes.tsv'),'Unexpected SRAM write')
 require(not any(t in by for t in ['AWARD_ENTRY','STORE_ENTRY','BATTLE_ENTRY','SHERYL_WRAPPER','SAVE_ENTRY']),'Forbidden lifecycle hook')
 setup=read('setup.ram');final=read('final.ram');saved=read('setup.sram');song=0x30 if name=='target'else 2
 require(len(setup)==len(final)==0x20000 and len(saved)==0x2000,'Memory dump sizes')
 require(setup[0x1700]==0 and setup[0x1705]==song,'Initial native battle music')
 require(setup[0x1ff04]==0xa5 and setup[0x1ff10:0x1ff12]==bytes.fromhex('5a05'),'Initial active context')
 require(setup[0x100b:0x100d]==bytes.fromhex('6205')and word(setup,0x1700e)==word(setup,0x17010)==40000,'Initial natural battle fixture')
 require(sha(saved)==SRAM,'Existing unmodified SRAM identity')
 valid=[]
 for slot in range(3):
  b=saved[slot*0xa00:(slot+1)*0xa00]
  if word(b,0x9fc)==sum(word(b,i)for i in range(0,0x9fc,2))&65535 and b[0x9fe:]==b'\xcd\xcd':valid.append(slot)
 require(valid==[0],'Unique native valid slot1')
 require(one('VALID_EXISTING_SLOT_0')['frame']==0,'Existing-slot preflight')
 for f in directory.glob('*.sram'):require(read(f.name)==saved,'SRAM not preserved at '+f.name)
 require(one('CONSOLE_RESET_REQUEST')['frame']==10,'Console reset timing')
 for i in [1,2]:require(read(f'reset_exit_{i}.ram')[0x1ff00:0x1ff42]==bytes(66),'Reset context clear')
 entered=[one(f'LOAD_{i}_ENTRY')for i in range(1,5)]
 returned=[one(f'LOAD_{i}_RETURN')for i in range(1,5)]
 require([x['a']for x in entered]==['0000','0001','0002','0E00'],'Preview/actual LOAD distinction')
 require([x['a']for x in returned]==['FFFF','0A01','1401','FFFF'],'Native slot results')
 require(all(x['pc']=='00:C8B4'and x['sp']=='1F17'for x in returned),'Native LOAD return ABI boundary')
 require(entered[-1]['frame']==457 and returned[-1]['frame']==458,'Actual LOAD timing')
 require(result['frames']-returned[-1]['frame']==180,'Post-LOAD observation duration')
 require(len(by.get('PATCH_LOAD_CLEARED',[]))==len(by.get('ORIGINAL_LOAD_BODY',[]))==4,'Existing LOAD clear chain')
 for i in range(4):
  for key in ['a','x','y','p','d','db','sp']:require(entered[i][key]==by['PATCH_LOAD_CLEARED'][i][key],'LOAD clear ABI '+key)
 for n in ['load_4_return','final']:
  b=read(n+'.ram')
  require(b[0x101d:0x109d]==saved[0x81d:0x89d]==setup[0x101d:0x109d],'Inventory62+reserved4 restoration')
  require(b[0x45:0x63]==setup[0x45:0x63],'Equipment restoration')
  require(b[0x10f9]==saved[0x8f9]==0x0d,'B8/B9 restoration')
  require(b[0x100b:0x100d]==saved[0x80b:0x80d]==bytes.fromhex('4256'),'Saved field position')
  require(b[0x1121]==saved[0x921]==0x10,'Saved field BGM')
  require(b[0x1ff00:0x1ff42]==bytes(66),'Old context revived')
  require(not any(b[0x101d+i*2]==0xe4 and b[0x101e+i*2]for i in range(62)),'Unexpected Diamond')
 require(final[0x1700]==0 and final[0x1705]==0x10 and final[0x129b]==final[0x1684]==0,'Final closed field/audio')
 require(final[0x15e0:0x15e2]==bytes.fromhex('0210'),'Restored map02 descriptor')
 require(final[0x180a:0x180c]==bytes(2)and final[0x18f6:0x18f8]==bytes(2),'Pending field event')
 for row in rs:
  if row['frame']>=21:require(row['scope']=='0000'and row['context']=='00'*16 and row['legacy']=='00','Post-reset context in trace')
 legacy=[l.split('\t')for l in read('legacy.tsv').decode().splitlines()]
 require(len(legacy)==140 and sum(l[1]=='read'for l in legacy)==68,'Legacy observed accesses')
 require(all(l[3]=='00'and l[4]=='00:81B0'for l in legacy if l[1]=='read'),'Non-reset old parent read')
 require(all(l[3]=='00'and l[4]in ['00:81B0','21:B818']for l in legacy if l[1]=='write'),'Unexpected legacy write')
 audio=[];requests=[]
 for i in range(1,8):
  e=one(f'MUSIC_{i}_ENTRY');r=one(f'MUSIC_{i}_RETURN');requests.append(e['request'][:8])
  before=state_bytes(read(f'music_{i}_entry.state'));after=state_bytes(read(f'music_{i}_return.state'))
  for k in ['a','x','y','d','dbr','emulationMode']:require(before['cpu.'+k]==after['cpu.'+k],'Native music ABI '+k)
  require(after['cpu.sp']==before['cpu.sp']+3,'Native RTL stack')
  p=(before['cpu.ps']&~0x82)|(0x80 if before['cpu.dbr']&128 else 0)|(2 if before['cpu.dbr']==0 else 0)
  require(after['cpu.ps']==p,'Native PLB flags')
  a=read(f'music_{i}_entry.ram');b=read(f'music_{i}_return.ram');sp=after['cpu.sp']
  require(a[sp+1:0x1f20]==b[sp+1:0x1f20],'Native music live stack')
  require(a[:0x1200]==b[:0x1200]and a[0x1ff00:]==b[0x1ff00:],'Music protected gameplay')
  require(b[0x1700]==0,'Native music completion')
  if a[0x1700]==1 and a[0x1701]<0x80:
   s=a[0x1701];require(s!=0x30,'Old Song30 revived');require(b[0x1705]==s,'Current native song')
   audio.append(dict(call=i,frame_entry=e['frame'],frame_return=r['frame'],**sound(read(f'music_{i}_return.spcram'),read(f'music_{i}_return.dsp'),s,original,accepted,transfer)))
 require(requests==['01210F4F','F2210F4F','01180F4F','01830F4F','01830F4F','01100F4F','84100F4F'],'Native audio sequence')
 initial_sound=sound(read('setup.spcram'),read('setup.dsp'),song,original,accepted,transfer)
 final_sound=sound(read('final.spcram'),read('final.dsp'),0x10,original,accepted,transfer)
 return dict(result=result,initial_sound=initial_sound,actual_load_entry=entered[-1],actual_load_return=returned[-1],native_audio_requests=requests,music_abi_returns=7,music=audio,final_sound=final_sound,sram_sha256=SRAM,saved_slot=1,saved_flag='0D',saved_position='4256',inventory_equipment_preserved=True,reset_clears_before_load=True,legacy_reads=68,legacy_nonreset_reads=0)

def compare(a,b):
 sets={};out={}
 for f in sorted(a.glob('*.ram')):
  n=f.stem;x=f.read_bytes();y=(b/f.name).read_bytes();sx=state_bytes((a/(n+'.state')).read_bytes());sy=state_bytes((b/(n+'.state')).read_bytes());sp=sx['cpu.sp']
  require(all(sx['cpu.'+k]==sy['cpu.'+k]for k in ABI),n+' matched CPU ABI')
  require(x[sp+1:0x1f20]==y[sp+1:0x1f20],n+' matched live stack')
  ds=[i for i,(u,v)in enumerate(zip(x,y))if u!=v];dead=[i for i in ds if 0x1e00<=i<=sp];other=sorted(set(ds)-set(dead))
  if n=='setup':require(all(i==0x12f5 or 0x1700<=i<0x1800 or 0x1f20<=i<0x2000 for i in other),'Initial inherited residual addresses')
  elif n=='reset_exit_1':
   require(all(0x1700<=i<0x1800 or 0x1f20<=i<0x2000 for i in other),'First reset inherited residual addresses')
   ax=(a/'setup.ram').read_bytes();by=(b/'setup.ram').read_bytes()
   require(all(x[i]==ax[i]and y[i]==by[i]for i in other),'First reset residuals must equal pre-reset source bytes')
  else:require(not other or other==[0x16b5]and x[0x16b5]==0x24 and y[0x16b5]==4,'Post-reset nonstack difference '+n)
  values=[]
  for i in ds:
   if values and int(values[-1][0],16)+len(values[-1][1])//2==i:values[-1][1]+=f'{x[i]:02X}';values[-1][2]+=f'{y[i]:02X}'
   else:values.append([f'{i:05X}',f'{x[i]:02X}',f'{y[i]:02X}'])
  key=sha(canon(values));sets[key]=values
  spx=(a/(n+'.spcram')).read_bytes();spy=(b/(n+'.spcram')).read_bytes();dx=(a/(n+'.dsp')).read_bytes();dy=(b/(n+'.dsp')).read_bytes()
  regions=[('working',0,0x800),('driver',0x800,0x1b03),('spc_work_metadata',0x1b03,0x2000),('sequence_region',0x2000,0x3000),('fixed_brr',0x3000,0x4800),('dynamic_brr_and_unused',0x4800,0xc000),('echo_and_unused',0xc000,0x10000)]
  audio={name:sum(u!=v for u,v in zip(spx[lo:hi],spy[lo:hi]))for name,lo,hi in regions}
  out[n]=dict(cpu_registers_equal=True,live_stack_equal=True,wram_differences=len(ds),used_stack_differences=len(dead),nonstack_addresses=[f'{i:05X}'for i in other],difference_set_sha256=key,cycle_count_delta=sx['cpu.cycleCount']-sy['cpu.cycleCount'],spc_region_difference_counts=audio,dsp_differences=[[f'{i:02X}',f'{u:02X}',f'{v:02X}']for i,(u,v)in enumerate(zip(dx,dy))if u!=v])
 return dict(boundaries=out,exact_wram_difference_sets=sets,limits='Initial songs differ by design. Initial residual WRAM outside1700..179F is enumerated without a causal explanation; first-reset residuals must equal the pinned pre-reset bytes. All post-bootstrap differences are dead stack and the declared native-call bank. SPC working/unused/echo data and timing are enumerated; active sound assets are independently verified.')

def main():
 p=argparse.ArgumentParser()
 for k in ['work','routing_work',*PINS]:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 p.add_argument('--source-dir',type=Path);p.add_argument('--verify-only',action='store_true');args=p.parse_args();w=args.work;src=args.source_dir or w/'source'
 for k,h in PINS.items():require(fh(getattr(args,k))==h,k+' input pin')
 def source_path(f):return src/f if(src/f).is_file()else src/f.replace('__','/')
 for f,h in SOURCE_PINS.items():require(fh(source_path(f))==h,'Authoritative source pin '+f)
 require(fh(args.routing_work/'runtime_cases.json')=='ac631debee92db3e1593103701c47ea12f507a4c38b8263ccae7e2872aa36f88','Natural routing case manifest')
 routing=json.loads((args.routing_work/'runtime_cases.json').read_text())
 spec=importlib.util.spec_from_file_location('pinned_transfer',args.transfer_checker);transfer=importlib.util.module_from_spec(spec);spec.loader.exec_module(transfer)
 original=args.sfc.read_bytes();accepted=args.spc.read_bytes()[256:65792];tools=Path(__file__).parent
 lineage={};runs={};artifact_count=0
 for name in ['target','predecessor']:
  source=args.routing_work/(name+'_approach');d=w/name
  require(fh(source/'final.mss')==STATE_PINS[name],'Natural source state')
  source_id=json.loads((source/'identity.json').read_text());require(source_id['inputs']['state']['sha256']==APPROACH,'Inherited approach source')
  require(source_id['inputs']['observer.lua']['sha256']==routing['cases'][name+'_approach']['observer_sha256'],'Natural observer lineage')
  require(not(source/'setup.tsv').read_bytes(),'Approach setup mutation')
  for f,h in source_id['artifacts'].items():require(fh(source/f)==h,'Natural lineage artifact '+f)
  require(source_id['inputs']['rom']['sha256']==PINS['candidate'if name=='target'else'predecessor'],'Natural source ROM')
  require(source_id['exit_code']==source_id['diagnostic_count']==0,'Natural source runtime')
  ident=json.loads((d/'identity.json').read_text());log=(d/'runner.log').read_text()
  require(ident['exit_code']==0 and ident['diagnostic_count']==log.count('Uninitialized memory read')==16,'Runtime exit/diagnostic count')
  require(not any(s in log for s in ['LuaException','stack traceback','Script failed','assertion failed']),'Runtime exception')
  for f,h in ident['artifacts'].items():require(fh(d/f)==h,'Raw artifact hash '+name+'/'+f)
  artifact_count+=len(ident['artifacts'])
  for k in ['core','runner']:require(ident['inputs'][k]['sha256']==PINS[k],'Runtime binary identity')
  require(ident['inputs']['rom']['sha256']==PINS['candidate'if name=='target'else'predecessor'],'Runtime ROM')
  require(ident['inputs']['state']['sha256']==STATE_PINS[name],'Runtime state')
  for key,path in [('observer.lua',tools/'unit9_song30_reset_load.lua'),('runner.py',tools/'run_song30_reset_load.py')]:require(ident['inputs'][key]['sha256']==fh(path),'Runtime source hash')
  require(fh(d/'observer.lua')==fh(tools/'unit9_song30_reset_load.lua'),'Observer copy')
  require((d/'setup.ram').read_bytes()==(source/'final.ram').read_bytes(),'Unmodified restored game state')
  require((d/'setup.spcram').read_bytes()==(source/'final.spcram').read_bytes(),'Unmodified restored audio state')
  report=case(d,name,original,accepted,transfer)
  report.update(diagnostics=16,diagnostic_addresses=re.findall(r'Uninitialized memory read[^\n]*',log),artifact_count=len(ident['artifacts']),artifact_manifest_sha256=sha(canon(ident['artifacts'])))
  runs[name]=report
  lineage[name]=dict(state_sha256=STATE_PINS[name],natural_source_identity_sha256=fh(source/'identity.json'),natural_observer_sha256=source_id['inputs']['observer.lua']['sha256'],natural_trace_sha256=fh(source/'trace.tsv'),natural_setup_writes=0,approach_state_sha256=APPROACH)
 prior=json.loads(source_path('research__evidence__UNIT9_SHERYL_COUNTER_A_2026-10-03.json').read_text())
 require(prior['private_files']['counter_position.sram']['sha256']==SRAM,'Historical saved SRAM provenance')
 paired=compare(w/'target',w/'predecessor')
 negatives=[]
 mutations=[('final_song','final.ram',0x1705),('inventory','final.ram',0x101d),('equipment','final.ram',0x45),('B8B9','final.ram',0x10f9),('context','final.ram',0x1ff04),('legacy','final.ram',0x1ff41),('position','final.ram',0x100b),('map_descriptor','final.ram',0x15e0),('pending_event','final.ram',0x180a),('SRAM','final.sram',0x8f9),('field_sequence','final.spcram',0x2050),('driver','final.spcram',0x900),('sample','final.spcram',0x4800),('native_live_stack','music_6_return.ram',0x1f1e)]
 for label,f,offset in mutations:
  data=bytearray((w/'target'/f).read_bytes());data[offset]^=1
  try:case(w/'target','target',original,accepted,transfer,{f:bytes(data)})
  except ValueError as e:negatives.append(dict(case=label,rejected=str(e)))
  else:raise ValueError('Semantic negative accepted: '+label)
 source_ids={f:dict(bytes=source_path(f).stat().st_size,sha256=fh(source_path(f)))for f in SOURCE_PINS}
 report=dict(status='BOUNDED_NATURAL_SONG30_RESET_EXISTING_SAVE_LOAD_PASS_WITH_DIAGNOSTICS',repository_ref=REF,rom_changed_bytes=0,new_allocation_bytes=0,inputs=PINS,lineage=lineage,existing_sram=dict(sha256=SRAM,source='UNIT9_SHERYL_COUNTER_A_2026-10-03.json: private_files/counter_position.sram',historical_position_fixture=prior['position_fixture'],new_modification=False),runs=runs,paired_comparison=paired,semantic_negative_guards=negatives,artifact_count=artifact_count,sources=source_ids,tools={f.name:fh(f)for f in sorted(tools.glob('*'))if f.is_file()},limits=['One natural mapAA Sheraha battle endpoint per ROM; one pre-existing slot1 B8=0/B9=D save returns to map02/42:56. No all-stage/all-slot matrix or new SAVE.','Historical save-position/checksum setup and native06CD warp/approach lineage remain artificial; this task changes no save bytes and adds no HP/equipment/progress setup.','Original console reset clears context before LOAD; not independent LOAD-only invalidation, power-cut SAVE, corrupt LOAD, live-parent failure, other party/pub, or full-story evidence.','Setup screenshots are black after savestate restoration and do not establish a displayed battle. Final field screenshot is actual rendered output.','Both processes report16 uninitialized-read diagnostics, not fixed or all-diagnostics-zero. Debugger metadata is not restored by savestates.','SPC working/unused/echo RAM may differ across prior songs and cycles. Active sequence, driver, BRR/loops/tuning/ADSR and native return verified; no new listening/PCM/two-loop claim.','Historical FF20..FF41 PoC remains; no Unit7 production conversion, Unit9-wide regression, Unit10 final architecture/layout/BPS, or runtime core source-to-binary proof.'])
 out=w/'runtime_evidence.json'
 if args.verify_only:require(json.loads(out.read_text())==report,'Saved aggregate differs')
 else:out.write_text(json.dumps(report,separators=(',',':'))+'\n')
 print(report['status'],artifact_count,'artifacts',len(negatives),'semantic negatives',len(paired['boundaries']),'paired boundaries')
if __name__=='__main__':main()
