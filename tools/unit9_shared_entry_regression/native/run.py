#!/usr/bin/env python3
"""Pinned one-shot shared-entry regression. Copies existing ROMs without editing."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=None
PATHS={}
PINS={
 'parent':'dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c',
 'current':'4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0',
 'state':'0ece419c0de04622c435c7718242cf514317a9adab413a6b61135cff65c1796a',
 'ram':'989fd2ffcfe0972589e86d697799552b2d53b6fbbafd0dc7b25f8ff29a976067',
 'old_rom':'893aedc65da13209fe42df3b2289333d32dc5034245fa043b1e6a16f6b5c1608',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
}
ORDER=[('native_nearest','parent'),('native_nearest','current'),('sheryl_decline','parent'),('sheryl_decline','current')]
RESTORE=dict(k=0,pc=0x893b,a=1,x=0xfe,y=0x20,ps=0x20,d=0x1200,dbr=0,sp=0x1f12)
IDLE=dict(k=1,pc=0x80ce,a=0x10,x=0,y=7,ps=0x22,d=0x1800,dbr=1,sp=0x1f1f)
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def identity(b):return dict(bytes=len(b),sha256=sha(b))
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,(list,tuple)):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,bool):return str(v).lower()
 return str(v)
def preflight():
 b={k:p.read_bytes()for k,p in PATHS.items()}
 for k,h in PINS.items():need(sha(b[k])==h,k+' identity')
 r=b['ram'];need(len(r)==0x20000,'full reference WRAM')
 need(r[0x1f13:0x1f20]==bytes.fromhex('07000000100000180122cd8001'),'saved native unwind frame')
 need(r[0x100b:0x100d]==bytes.fromhex('6205')and r[0x15e0:0x15e2]==bytes.fromhex('aa10'),'known mapAA position')
 need(r[0x119d]==1 and r[0x10f9]==13 and r[0x129b]==r[0x1684]==0 and r[0x1ff00:0x1ff12]==bytes(18),'prepared initial progress/scope')
 need(r[0x101d:0x102b]==b''.join(bytes([x,1])for x in (0x26,0xe0,0xe1,0xe2,0xe3,0xe6,0xe9))and r[0x102b:0x109d]==bytes([255])*114,'historical seven-stone setup')
 need(r[0x1468]==0x45 and r[0x1492:0x1494]==bytes.fromhex('0602')and r[0x113d:0x113f]==bytes.fromhex('6305'),'nearest actor0B')
 need(r[0x1475]==0x48 and r[0x14ac:0x14ae]==bytes.fromhex('ff00')and r[0x1157:0x1159]==bytes.fromhex('6207'),'Sheryl actor18')
 spans=[(0x2172,0x2176),(0x201a,0x201e),(0x10dd00,0x10e000),(0x10d200,0x10db00),(0x10e800,0x10e920),(0x10bc00,0x10bd00),(0x10c500,0x10c700)]
 for a,z in spans:need(b['parent'][a:z]==b['current'][a:z],'unchanged delegate closure '+hex(a))
 for a,z in [(0x930,0x950),(0x80ce,0x8100),(0x94cc,0x94ed)]:need(b['old_rom'][a:z]==b['current'][a:z],'saved native execution closure '+hex(a))
 need(b['current'][0xd9eb2:0xd9eb7]==bytes.fromhex('1900ff00ff') and b['current'][0xd604e:0xd604f]==bytes.fromhex('1a'),'native upper choice return bytes')
 need(b['current'][0x10c200:0x10c245]==b['old_rom'][0x10c200:0x10c245] and b['current'][0x10bd00:0x10bd05]==bytes.fromhex('2200c2216b'),'unchanged rejection guard')
 need(b['parent'][0x10e100:0x10e104]==bytes.fromhex('5c00e123')and b['current'][0x10e100:0x10e104]==bytes.fromhex('5ca0fd23'),'precise changed dispatch')
 need(b['parent'][0x7fe0:0xc0000]==b['current'][0x7fe0:0xc0000]and b['parent'][:0x7fdc]==b['current'][:0x7fdc],'unchanged native code')
 for a,d in [(0x10dfa3,'5c00d221'),(0x10da90,'5c00e821'),(0x10e917,'5c00bc21')]:need(b['current'][a:a+4]==bytes.fromhex(d),'delegate edge')
 return b,dict(inputs={k:identity(v)for k,v in b.items()},restore_cpu=RESTORE,native_idle_cpu=IDLE,unchanged_spans=[dict(offset=a,end=z,sha256=sha(b['current'][a:z]))for a,z in spans],setup_writes=[],lineage='Prepared one-member mapAA pub state from historical native06CD warp request and seeded seven-stone possession, then native walking. No natural-story access claim. This regression writes zero RAM/CPU/actor/choice/result bytes.',scope='Only changed shared private dispatcher delegation, native actor0B dialogue, and Sheryl decline. No new battle/reward/full-matrix run.')
def artifacts(d):return {p.relative_to(d).as_posix():identity(p.read_bytes())for p in sorted(d.rglob('*'))if p.is_file()and'home'not in p.relative_to(d).parts and p.name!='probe.sfc'}
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','execute']);p.add_argument('--case',choices=['native_nearest'],required=True);p.add_argument('--variant',choices=['parent','current'],required=True);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args()
 global ROOT,PATHS
 ROOT=a.work.resolve();PATHS={k:Path(v).resolve()for k,v in json.loads(a.inputs.read_text()).items()};PATHS['capture']=HERE.parent/'capture.lua';need(set(PATHS)==set(PINS),'explicit input manifest keys');b,receipt=preflight();d=ROOT/'run'/(a.case+'_'+a.variant)
 limits=dict(frame_cap=600 if a.case=='native_nearest'else 700,runner_seconds=180,process_seconds=200,post_return_frames=60)
 receipt.update(case=a.case,variant=a.variant,limits=limits,observer=identity((HERE/'observe.lua').read_bytes()))
 cfg=dict(output=str(d),state=str(PATHS['state']),reference_ram=str(PATHS['ram']),capture_helper=str(d/'capture.lua'),case=a.case,variant=a.variant,frame_cap=limits['frame_cap'],restore_cpu=RESTORE,idle_cpu=IDLE,bridge_entry=0x23e100 if a.variant=='parent'else 0x23fda0,forbidden=[0x028000,0x21be56,0x21e000,0x23e300,0x23ea00,0x23d200,0x23f6e0,0x23fc00]+([0x23e100,0x23fe07]if a.variant=='current'else[0x23fda0]))
 files={'probe.sfc':b[a.variant],'capture.lua':b['capture'],'observe.lua':(HERE/'observe.lua').read_bytes(),'job.lua':('return '+lua(cfg)+'\n').encode()}
 receipt['prepared_files']={k:identity(v)for k,v in files.items()}
 if a.action=='prepare':
  d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir()
  for k,v in files.items():(d/k).write_bytes(v)
  for n in ['capture.lua','observe.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  (d/'setup_writes.tsv').write_text('address\tbefore\tafter\n')
  (d/'preflight.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(status='PREPARED_NOT_LAUNCHED',case=a.case,variant=a.variant,limits=limits)));return
 need(json.loads((d/'preflight.json').read_text())==receipt,'prepared receipt unchanged')
 for n,v in files.items():need((d/n).read_bytes()==v,'prepared bytes '+n)
 ix=ORDER.index((a.case,a.variant))
 from check import check,compare
 if a.case=='sheryl_decline':compare(ROOT/'run/native_nearest_parent',ROOT/'run/native_nearest_current')
 for case,variant in ORDER[:ix]:check(ROOT/'run'/(case+'_'+variant))
 need(not(ROOT/'first-failure.json').exists(),'suite stopped after first failure')
 with(d/'launch.once').open('x')as f:f.write('One bounded launch; no retry or extension.\n')
 env=os.environ|dict(LD_LIBRARY_PATH=str(PATHS['core'].parent),RS1_MESEN_HOME=str(d/'home'),RS1_SHARED_JOB=str(d/'job.lua'))
 try:
  q=subprocess.run([str(PATHS['runner']),str(d/'probe.sfc'),str(d/'observe.lua'),str(limits['runner_seconds'])],env=env,capture_output=True,timeout=limits['process_seconds']);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 except OSError as e:out,err,code,timed=b'',str(e).encode(),127,False
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 runtime=dict(exit_code=code,timeout=timed,uninitialized_reads=(out+err).count(b'Uninitialized memory read'),artifacts=artifacts(d));(d/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
 try:
  need(code==0 and not timed,'native process failed');need(not any(x in out+err for x in [b'LuaException',b'Script failed',b'stack traceback',b'assertion failed']),'observer runtime exception')
  checked=check(d);(d/'checked.json').write_text(json.dumps(checked,indent=2)+'\n');print(json.dumps(checked))
 except Exception as e:
  (ROOT/'first-failure.json').write_text(json.dumps(dict(case=a.case,variant=a.variant,error=str(e),result=json.loads((d/'result.json').read_text())if(d/'result.json').exists()else None),indent=2)+'\n');raise
if __name__=='__main__':main()
