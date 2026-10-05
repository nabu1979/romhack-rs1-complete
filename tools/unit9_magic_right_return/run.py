#!/usr/bin/env python3
"""Compose the established observers for one pinned east/nonempty-bag return."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, subprocess, sys
sys.dont_write_bytecode=True

PINS={
 'rom':'d14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134',
 'state':'1ebd9044e8ccbbafe589d70b87c7c501c537e4b9089f525d43af373145ae3b3f',
 'reference_ram':'b0cbd6a99af5e5fc2ec75bb402279991d9535bad23af46846157f6a688c40322',
 'destination_reference':'fc7a820b4ce39cdc7d594812c009952ba6de5803cdf19bbf9cd9693a5dc03916',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'nine_observer':'ff675b9e5400c3950883a6e62cc3ed3e81afa6820c27f115a8e33e5d224bd1a7',
 'nine_build':'372d5425816b9c2a6e8505bb34c3c67e0b7f22f0652eb5a81a433b90a5d7d72e',
 'tail_build':'c863b3324dd24e06fc3a4613d2926e04ea9ccffc0a55ba16a7a4f72308c6143a',
 'tail_rom':'5bf9ac8ee48a03452281a1fb88760154df3ae1348d39fcce2df143aae35332bb',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def once(text,old,new):
 need(text.count(old)==1,'unique east splice '+old[:80]);return text.replace(old,new)
def compose(inherited,nine,tail):
 s=inherited.combine(nine,tail)
 # Same emitted return code, different actual side and preserved source bag.
 for old,new in [('0x301e','0x3042'),('0x301d','0x3043'),('0x301c','0x3044'),('0x301b','0x3045'),('0xf31','0xf41')]:s=s.replace(old,new)
 s=once(s,"need(r(0x11a0)==0xb4,'NATIVE_TERRAIN_B4')","need(r(0x11a0)==0xa4,'NATIVE_TERRAIN_A4')")
 s=once(s,'r(0x11a0)==0x34 and r(0x10fc)==0','r(0x11a0)==0x24 and r(0x10fc)==0')
 s=once(s,"source.inventory==string.rep(string.char(255),124),'ARTIFICIAL_EMPTY_BAG_LINEAGE'","source.inventory==c.input_inventory,'EXACT_NONEMPTY_BAG_LINEAGE'")
 old="for i,id in ipairs({0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9})do if not need(r(0x101d+2*(i-1))==id and r(0x101e+2*(i-1))==1,'GRANTED_ITEMS')then return end end"
 s=once(s,old,"if not need(raw(0x101d,124)==c.expected_granted,'EXACT_OLD7_PLUS_NEW9')then return end")
 old="add(function()if phase=='restore'or phase=='done'or phase=='stopping'then return end;if phase~='grant'then finish('FAIL_EARLY_OR_EXTERNAL_INVENTORY_WRITE')else grantWrites=grantWrites+1 end end,emu.callbackType.write,0x101d,0x1098,emu.cpuType.snes,emu.memType.snesWorkRam)"
 new="add(function(a,v)if phase=='restore'or phase=='done'or phase=='stopping'then return end;if phase~='grant'then finish('FAIL_EARLY_OR_EXTERNAL_INVENTORY_WRITE')else grantWrites=grantWrites+1;local wanted=c.grant_writes[grantWrites];need(wanted and(a&0x1ffff)==wanted[1]and v==wanted[2],'EXACT_NEW_RECORD_WRITE')end end,emu.callbackType.write,0x101d,0x1098,emu.cpuType.snes,emu.memType.snesWorkRam)"
 s=once(s,old,new)
 s=once(s,'r(0x1444)==6 and r(0x1463)==0x14','r(0x1444)==7 and r(0x1463)==0x14')
 s=s.replace('c.west_hold','c.east_hold').replace('c.west','c.east')
 s=once(s,"r(0x1293)==0xb and r(0x1294)==8,'NATIVE_WEST30_PLACEMENT'","r(0x1293)==4 and r(0x1294)==8,'NATIVE_EAST30_PLACEMENT'")
 s=once(s,"v==0x1b and emu.getState()['cpu.k']==1 and emu.getState()['cpu.pc']==0x8bfc","v==0x45 and emu.getState()['cpu.k']==1 and emu.getState()['cpu.pc']==0x8b71")
 for old,new in [('PREMOVE_LEFT','PREMOVE_RIGHT'),('ACTOR06_VISIBLE_LEFT_FACING','ACTOR06_VISIBLE_RIGHT_FACING'),('WEST_NATIVE_DIALOGUE_BRANCH','EAST_NATIVE_DIALOGUE_BRANCH'),('NATIVE30_B8_APPLIED','NATIVE30_48_APPLIED'),('WEST_TEXT_POSITION','EAST_TEXT_POSITION'),('FINAL_OUTWARD_LEFT','FINAL_OUTWARD_RIGHT'),("runtime_side='west'","runtime_side='east'"),('PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING','PASS_RIGHT_RETURN_VISUAL_REVIEW_PENDING')]:s=s.replace(old,new)
 # Failures retain their first tag immediately, and then use inherited exec capture.
 s=s.replace("if stopping then return end;stopping=true;local endedPhase=phase;phase='stopping'","if stopping then return end;if tag:sub(1,4)=='FAIL'then H.persistFailure(tag,phase,frames)end;stopping=true;local endedPhase=phase;phase='stopping'")
 s=s.replace("if stopping then return end;stopping=true;local ended=phase;phase='stopping'","if stopping then return end;if tag:sub(1,4)=='FAIL'then H.persistFailure(tag,phase,frame)end;stopping=true;local ended=phase;phase='stopping'")
 prelude='''local H={}
function H.persistFailure(tag,phase,frame)
 if H.firstFailure then return end;H.firstFailure=tag
 local c=dofile(assert(os.getenv('RS1_MAGIC_JOB')));local f=assert(io.open(c.output..'/FAIL.json','w'))
 f:write(string.format('{"failure":%q,"phase":%q,"frame":%d}\\n',tag,phase,frame));f:flush();f:close();io.flush()
end
local originalAddEvent=emu.addEventCallback
emu.addEventCallback=function(fn,...)
 return originalAddEvent(function(...)
  if H.firstFailure then return end
  local ok,err=pcall(fn,...)
  if not ok then H.persistFailure('LUA_EVENT_EXCEPTION_'..tostring(err),'event',-1);if H.fail then H.fail('FAIL_LUA_EVENT_EXCEPTION')else emu.stop()end end
 end,...)
end
'''
 s=once(s,'local H={}\n',prelude)
 need(s.count('emu.loadSavestate(')==1 and 'emu.write'not in s and 'emu.setState'not in s and 'emu.createSavestate'not in s,'single load/no writes/shared capture')
 return s

def main():
 ap=argparse.ArgumentParser()
 for n in [*PINS,'return_tools','out']:ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 ap.add_argument('--prepare-only',action='store_true');ap.add_argument('--execute-prepared',action='store_true');a=ap.parse_args()
 for n,h in PINS.items():need(sha(getattr(a,n).read_bytes())==h,'pin '+n)
 need(sha((a.return_tools/'run_continuous.py').read_bytes())=='85c77e7484c690b306664acb38d47a8d1daa47793dc745e0500f136e237056bd','inherited composer pin')
 n=json.loads(a.nine_build.read_text());t=json.loads(a.tail_build.read_text());rom=a.rom.read_bytes();old=a.tail_rom.read_bytes();ram=a.reference_ram.read_bytes();dest=a.destination_reference.read_bytes()
 # Every executed return edit matches the proven tail ROM; private common-dispatch
 # and historical acceptance fallbacks are deliberately handled by the current ROM.
 spans=[]
 for edit in n['edits']+t['edits']:
  at=int(edit['file_offset'],16);end=at+edit['bytes']
  if at in [0x10e100,0x10e800]:continue
  need(rom[at:end]==old[at:end],f'return span {at:06X}');spans.append({'start':f'{at:06X}','end':f'{end:06X}','sha256':sha(rom[at:end])})
 need(rom[0x10bee4:0x10bf03]==bytes.fromhex('a20000a03e00bf1d107ec9fff00fbf1e107ec900f007e8e888d0eb18603860'),'existing first-free62 helper')
 need(rom[0x8b6e:0x8b71]==bytes.fromhex('ee0b10'),'native right INC100B')
 need(rom[0x114000+t['east']-0xc000:0x114000+t['east']-0xc000+9]==bytes.fromhex('141510130c30481420'),'right text cell source')
 need(t['actor_updates']==13 and t['frame_hex']=='a55a00000000090000005aa5','shared13 update actor contract')
 inventory=ram[0x101d:0x1099];expected=bytearray(inventory);writes=[]
 for item in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]:
  slot=next(i for i in range(0,124,2)if expected[i]==255 or expected[i+1]==0)
  expected[slot:slot+2]=bytes([item,1]);writes.extend([[0x101d+slot,item],[0x101e+slot,1]])
 need(expected[:14]==inventory[:14]and writes[0][0]==0x102b and writes[-1][0]==0x103c,'preserve7/add9 shape')
 out=a.out.resolve();here=Path(__file__).parent
 if not a.execute_prepared:
  out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir()
  sys.path.insert(0,str(a.return_tools.resolve()));spec=importlib.util.spec_from_file_location('inherited_continuous',a.return_tools/'run_continuous.py');oldmod=importlib.util.module_from_spec(spec);spec.loader.exec_module(oldmod)
  obs=compose(oldmod,a.nine_observer.read_text(),(a.return_tools/'observe_tail.lua').read_text());(out/'observe.lua').write_text(obs);(out/'capture.lua').write_bytes((a.return_tools/'capture.lua').read_bytes())
  actors=n['actors'];f=bytes.fromhex(n['frame_hex'])
  for actor in actors:
   i=actor['actor']-7;actor['total_tiles']=sum(v&15 for v in actor['approach']+actor['departure']);R=int.from_bytes(f[7+3*i:9+3*i],'little');actor['update_cap']=R+16*actor['total_tiles']+len(actor['approach'])+len(actor['departure'])+7
  cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),side='candidate',bridge=n['bridge_labels'],scene=n['scene_labels'],audio=n['audio_labels'],actors=actors,scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,nine_frame_hex=n['frame_hex'],G=t['gateway_labels'],L=t['actor_labels'],east=t['east'],east_hold=t['east_end']-5,frame_hex=t['frame_hex'],destination_actor06_hex=(dest[0x1133:0x1135]+dest[0x1444:0x1445]+dest[0x1463:0x1464]+dest[0x1488:0x148a]).hex(),input_inventory_hex=inventory.hex(),expected_granted_hex=expected.hex(),grant_writes=writes)
  (out/'job.lua').write_text('local c='+oldmod.lua(cfg)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.nine_frame_bytes=bytes(c.nine_frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex);c.input_inventory=bytes(c.input_inventory_hex);c.expected_granted=bytes(c.expected_granted_hex)\nreturn c\n')
  meta={'inputs':{k:{'sha256':h,'bytes':getattr(a,k).stat().st_size}for k,h in PINS.items()},'source_spans':spans,'observer_composition':'Pinned inherited continuous nine-prefix + actor06 tail, exact east/nonempty-bag adaptations only.','preserved_inventory_sha256':sha(inventory),'expected_granted_sha256':sha(expected),'expected_grant_writes':writes,'prefix_frame_cap':128,'nine_update_cap':667,'nine_frame_cap':669,'tail_frame_cap':768,'total_frame_cap':1565,'runner_seconds':180,'process_seconds':190,'ROM_edits':0,'observer_game_writes':0,'state_loads':1,'route_rerun':False}
  meta['executed_files']={key:sha((out/key).read_bytes())for key in ['observe.lua','job.lua','capture.lua']};meta['runner_source_sha256']=sha(Path(__file__).read_bytes());(out/'prepared.json').write_text(json.dumps(meta,indent=2)+'\n')
 else:
  need(not(out/'identity.json').exists(),'no repeat prepared execution');meta=json.loads((out/'prepared.json').read_text())
  for key,h in meta['executed_files'].items():need(sha((out/key).read_bytes())==h,'prepared identity '+key)
 for name in ['observe.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(out/name)],check=True)
 if a.prepare_only:print(json.dumps({'prepared':str(out),'runtime_started':False,'cap':1565}));return
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(out/'job.lua'))
 try:
  q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(out/'observe.lua'),'180'],env=env,capture_output=True,text=True,timeout=190);stdout,stderr=q.stdout,q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  txt=lambda v:v.decode(errors='replace')if isinstance(v,bytes)else(v or'');stdout,stderr=txt(e.stdout),txt(e.stderr);meta.update(exit_code=124,timeout=True)
 meta['diagnostics']=(stdout+stderr).count('Uninitialized memory read')
 for name,data in [('runner.stdout.log',stdout),('runner.stderr.log',stderr),('identity.json',json.dumps(meta,indent=2)+'\n')]: (out/name).write_text(data)
 if not(out/'result.json').exists():
  if not(out/'FAIL.json').exists():(out/'FAIL.json').write_text(json.dumps({'failure':'PROCESS_OR_TERMINAL','exit_code':meta['exit_code']})+'\n')
  print('FAIL_MISSING_TERMINAL');return
 print((out/'result.json').read_text(),flush=True);need(sha(a.rom.read_bytes())==PINS['rom'],'unchanged input ROM')
if __name__=='__main__':main()
