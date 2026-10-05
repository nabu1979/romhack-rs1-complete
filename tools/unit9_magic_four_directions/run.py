#!/usr/bin/env python3
"""Portable pinned preparation and one-shot execution. Never builds or retries a ROM."""
import argparse, hashlib, json, os, subprocess
from pathlib import Path
PINS = {
 'baseline':'dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c',
 'old_rom':'4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0',
 'original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'state':'bd8cdd63735087b3e05bba87c85d0f2b4743745f820636a179b55ae18c435d10',
 'ram':'11f590341e018223beeff83ba2d639b1cd875c2a185da9214be475ed14977962',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
}
CASES=('front','left','right')
DIRECTIONS={'front':0,'left':1,'right':3}
POSITIONS={'front':0x4a75,'left':0x4974,'right':0x4976}
FACES={'front':'up','left':'right','right':'left'}
ROUTES={'front':[],'left':[('down',0x4b75),('left',0x4b74),('left',0x4b73),('up',0x4a73),('up',0x4973),('right',0x4974)],'right':[('down',0x4b75),('right',0x4b76),('right',0x4b77),('up',0x4a77),('up',0x4977),('left',0x4976)]}
RESTORE=dict(k=0,pc=0x893b,a=1,x=0xf8,y=0x20,ps=0x20,d=0x1200,dbr=0,sp=0x1f12)
IDLE=dict(k=1,pc=0x80ce,a=0x10,x=0,y=0x49,ps=0x22,d=0x1800,dbr=1,sp=0x1f1f)
SPANS=[(0xdcdfe,0xdcfd2),(0xe2531,0xe25d4),(0xd7a58,0xd7a5f),(0xdc75a,0xdc75c),(0xd8300,0xd891c),(0xec06a,0xec0ac),(0xec5ae,0xec5b4),(0xed3f1,0xed436),(0xed455,0xed50b),(0xed719,0xed720),(0x4bc60,0x4bcc0),(0xc7702,0xc7748)]
SIDE_ROUTE_SHA='3425b904cf0f3a9676f1d072343a3ce581ef567c83be8a3d92cc04ece66e3c8c'
SIDE_STEPS=[('down',0x4b75),('left',0x4b74),('left',0x4b73),('up',0x4a73),('up',0x4973),('right',0x4974)]
STONES=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]
def need(v,m):
 if not v: raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(b):return dict(sha256=sha(b),bytes=len(b))
def limits(case):return dict(frame_cap=2100 if case=='front' else 2612,runner_seconds=600,process_seconds=620,post_return_frames=60)
def setup(case):return [[0x10f9,0x1d,0x10]]
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x) for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def validate_metadata(m,rom,expected):
 need(sha(rom)==expected and m['sha256']==expected,'explicit candidate ROM identity')
 need(m['script_end']==0xc3d7 and m['speech_start']==0xc360 and m['prefix_metadata']['transform']==0xc2b6,'script contract')
 need(m['prefix_metadata']['pump_iterations']==337 and m['exposure_cap']==344,'scene bounds')
 for names in [m['labels'],m['gateway_labels'],m['prefix_metadata']['bridge_labels'],m['prefix_metadata']['scene_labels'],m['cue_labels']]:
  need(all(isinstance(v,int) and 0x23d200<=v<=0x23ffff for v in names.values()),'owned labels within code bank')
 need(m['prefix_metadata']['scene_labels']['frame_templates']==0x23f4c0,'shifted wake templates F4C0')
 need(rom[0x114248:0x114280]==b''.join(bytes([0x40,0x19,i,0,0xff,0x1e,0x15]) for i in STONES),'eight original stone removals')
 need(rom[0x114280:0x114293]==bytes.fromhex('00ff0ff114010ff014014a0603027f7f1b0174'),'single cue and pulse, then native hide')
def preflight(a):
 paths={k:getattr(a,k).resolve() for k in list(PINS)+['rom','build']};data={k:p.read_bytes() for k,p in paths.items()}
 for k,h in PINS.items():need(sha(data[k])==h,k+' identity')
 m=json.loads(data['build']);validate_metadata(m,data['rom'],a.rom_sha256)
 r=data['ram'];s=data['original'];rom=data['rom'];old=data['old_rom']
 need(len(r)==0x20000,'complete reference WRAM')
 need(rom[:0x7fdc]==old[:0x7fdc] and rom[0x7fe0:0xc0000]==old[0x7fe0:0xc0000],'saved native code banks unchanged except checksum')
 need(r[0x1f13:0x1f20]==bytes.fromhex('49000000100000180122cd8001'),'saved frame native unwind')
 need(r[0x100b:0x100d]==bytes.fromhex('754a') and r[0x1133:0x1135]==bytes.fromhex('7549') and r[0x11a0]==0x14,'adjacent restored field')
 need(r[0x10f9]==0x1d and r[0x10f2]==0x2d and r[0x10f5]==2 and r[0x1125:0x1127]==bytes.fromhex('3200') and r[0x10bc]==0,'declined baseline and false catch-up')
 need(r[0x119d]==1 and r[0x101d:0x102d]==b''.join(bytes([i,1]) for i in STONES) and r[0x102d:0x1099]==b'\xff'*108,'one party eight stones')
 need(all(rom[x:y]==s[x:y] for x,y in SPANS),'unchanged native fallback closure')
 need(s[0x4bc64:0x4bc66]==bytes.fromhex('4000') and rom[0xdcf57:0xdcf5f]==bytes.fromhex('3c1900ff03f903fa'),'threshold64 and original choice2 source')
 need(r[0x129b]==r[0x1684]==0 and r[0x180a:0x180c]==r[0x18f6:0x18f8]==r[0x1ff10:0x1ff12]==bytes(2),'quiescent input and scope')
 receipt=dict(case=a.case,inputs={k:identity(b) for k,b in data.items()},restore_cpu=RESTORE,native_idle_cpu=IDLE,setup_writes=setup(a.case),limits=limits(a.case),source_spans=[dict(offset=f'{x:06X}',end=f'{y:06X}',sha256=sha(rom[x:y])) for x,y in SPANS],scope='Bounded prepared-field entry and accepted scene; not natural-story, whole Unit9, or Unit10 proof.')
 receipt['observer_revision']=dict(current=identity((Path(__file__).parent/'observe.lua').read_bytes()),change='Native Y/B refresh on old saved lineage, then bounded cardinal route; exact C361 native-layout marker; no post-setup observer writes.')
 route=[]
 for i,(key,pos) in enumerate(ROUTES[a.case],1):
  x,y=pos&255,pos>>8;layers=[]
  need(not any(r[0x1127+2*j:0x1129+2*j]==bytes([x,y]) for j in range(6,31)),'route target unoccupied')
  for buffer,expected in [(0x2000,0),(0x6000,0x4012)]:
   address=buffer+128*y+x;tile=r[address];offset=0xcd700+2*(tile&127);prop=int.from_bytes(s[offset:offset+2],'little');need(prop==expected,'route passable native property');layers.append(dict(address=address,tile=tile,descriptor_offset=offset,property=prop))
  route.append(dict(index=i,key=key,word=pos,layers=layers))
 receipt['route']=dict(direction=DIRECTIONS[a.case],position=POSITIONS[a.case],face=FACES[a.case],steps=route,per_step_frame_cap=64,final_contact_frame_cap=128,no_alternate_route=True)
 receipt['saved_state_lineage']='Old stable4f decline_fixed field state, exact saved CPU/native unwind. Only B9 one-byte setup. Y/B original menu redraw must return to field before route/contact.'
 receipt['initial_capture']='setup is a pre-redraw snapshot; missing/black initial pixels are disclosed, not a gameplay-quality gate. field_ready and all scene captures must be valid.'
 return paths,data,m,receipt

def artifacts(d,exclude=()):
 return {p.relative_to(d).as_posix():identity(p.read_bytes()) for p in sorted(d.rglob('*')) if p.is_file() and p.relative_to(d).as_posix() not in exclude}

def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','execute'])
 for k in list(PINS)+['rom','build']:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 p.add_argument('--rom-sha256',required=True);p.add_argument('--case',choices=CASES,required=True);p.add_argument('--work',type=Path,required=True);p.add_argument('--prior-run',type=Path);p.add_argument('--side-route-source',type=Path);a=p.parse_args()
 paths,data,m,receipt=preflight(a);d=a.work.resolve();here=Path(__file__).parent;observer_source=here/'observe.lua'
 if a.action=='prepare':
  d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir()
  for n,b in [('probe.sfc',data['rom']),('build.json',data['build']),('capture.lua',data['capture']),('observe.lua',observer_source.read_bytes())]:(d/n).write_bytes(b)
  cfg={k:m[k] for k in ['labels','gateway_labels','counts','publications','script_end','sentinel','speech_start','speech_wait','speech_close','queue_start','late_setter','final_sentinel','gate_labels','cue_labels','cue_sentinel','cue_dark','cue_restored']}
  cfg['counts']={int(k):v for k,v in cfg['counts'].items()}
  cfg.update(output=str(d),state=str(paths['state']),reference_ram=str(paths['ram']),capture_helper=str(d/'capture.lua'),case=a.case,frame_cap=receipt['limits']['frame_cap'],restore_cpu=RESTORE,idle_cpu=IDLE,setup=receipt['setup_writes'],party_count=1,bridge_labels=m['prefix_metadata']['bridge_labels'],prefix_labels=m['prefix_metadata']['scene_labels'],transform=m['prefix_metadata']['transform'],last_wake_source=m['prefix_metadata']['next_unregistered_sentinel'],stones=STONES)
  cfg.update(direction=DIRECTIONS[a.case],position=POSITIONS[a.case],face=FACES[a.case],route_points=[v for _,v in ROUTES[a.case]],route_keys=[k for k,_ in ROUTES[a.case]],layout_operand=m['layout_operands'][DIRECTIONS[a.case]])
  (d/'job.lua').write_text('return '+lua(cfg)+'\n')
  for n in ['job.lua','observe.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  receipt['prepared_files']={n:identity((d/n).read_bytes()) for n in ['probe.sfc','build.json','capture.lua','observe.lua','job.lua']}
  if a.case=='side_fallback':receipt['prepared_files']['side_route_source.json']=identity(data['side_route_source'])
  (d/'preflight.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(status='PREPARED_NOT_LAUNCHED',case=a.case,setup_writes=receipt['setup_writes'],limits=receipt['limits'])));return
 saved=json.loads((d/'preflight.json').read_text());need(saved['inputs']==receipt['inputs'] and saved['case']==a.case and saved['limits']==receipt['limits'] and saved['setup_writes']==receipt['setup_writes'] and saved['observer_revision']==receipt['observer_revision'],'prepared identity')
 for n,x in saved['prepared_files'].items():need(identity((d/n).read_bytes())==x,'prepared file '+n)
 need((d/'observe.lua').read_bytes()==observer_source.read_bytes(),'current observer')
 if a.case=='side_fallback':need(saved['side_route']==receipt['side_route'],'exact approved side route')
 if a.case!='front':
  need(a.prior_run is not None,'sequential case requires prior passing run')
  from check import check
  previous=check(a.prior_run, data['ram']);need(previous['case']==CASES[CASES.index(a.case)-1] and previous['rom_sha256']==a.rom_sha256,'preceding case passed on same ROM')
 with(d/'launch.once').open('x') as f:f.write('One bounded native process. No automatic retry.\n')
 env=os.environ|dict(LD_LIBRARY_PATH=str(paths['core'].parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
 bound=receipt['limits']
 try:
  q=subprocess.run([str(paths['runner']),str(d/'probe.sfc'),str(d/'observe.lua'),str(bound['runner_seconds'])],env=env,capture_output=True,timeout=bound['process_seconds']);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 except OSError as e:out,err,code,timed=b'',str(e).encode(),127,False
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 if (code or timed or not(d/'result.json').exists()) and not(d/'failure.json').exists():
  (d/'failure.json').write_text(json.dumps(dict(result='FAIL_NATIVE_PROCESS',exit_code=code,process_timeout=timed))+'\n')
 runtime=dict(exit_code=code,process_timeout=timed,diagnostics=(out+err).count(b'Uninitialized memory read'),files=artifacts(d,exclude=['runtime.json']))
 (d/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n');print((d/'result.json').read_text() if(d/'result.json').exists() else 'FAIL_NO_RESULT')
 need(code==0 and not timed and (d/'result.json').exists(),'native process failure; no retry')
 need(not any(t in out+err for t in [b'LuaException',b'stack traceback',b'Script failed',b'assertion failed']),'observer exception; no retry')
 from check import check
 result=check(d,data['ram']);(d/'checked.json').write_text(json.dumps(result,indent=2)+'\n');print(result['status'])
if __name__=='__main__':main()
