#!/usr/bin/env python3
"""Prepare or execute one pinned revisit interaction. Never retries native runs."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
PINS={
 'rom':'d14ee70ab6bc235af365a2818bd96044af78b58f1bb88a33ae509e39c3e47134',
 'old_rom':'4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0',
 'original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'state':'bd8cdd63735087b3e05bba87c85d0f2b4743745f820636a179b55ae18c435d10',
 'ram':'11f590341e018223beeff83ba2d639b1cd875c2a185da9214be475ed14977962',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
 'capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7',
}
RESTORE=dict(k=0,pc=0x893b,a=1,x=0xf8,y=0x20,ps=0x20,d=0x1200,dbr=0,sp=0x1f12)
IDLE=dict(k=1,pc=0x80ce,a=0x10,x=0,y=0x49,ps=0x22,d=0x1800,dbr=1,sp=0x1f1f)
SPANS=[(0xdcdfe,0xdcfd2),(0xe2531,0xe25d4),(0xd7a58,0xd7a5f),(0xdc75a,0xdc75c),(0xd8300,0xd891c),(0xec06a,0xec0ac),(0xec5ae,0xec5b4),(0xed3f1,0xed436),(0xed455,0xed50b),(0xed719,0xed720),(0x4bc60,0x4bcc0),(0xc7702,0xc7748)]
def need(x,m):
 if not x:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def lua(x):
 if isinstance(x,dict):return '{'+','.join('['+json.dumps(k)+']='+lua(v)for k,v in x.items())+'}'
 if isinstance(x,list):return '{'+','.join(map(lua,x))+'}'
 if isinstance(x,str):return json.dumps(x)
 if isinstance(x,bool):return str(x).lower()
 return str(x)
def preflight(a):
 paths={k:getattr(a,k).resolve()for k in PINS};data={k:p.read_bytes()for k,p in paths.items()}
 for k,h in PINS.items():need(sha(data[k])==h,k+' identity')
 s,c,old,r=(data[k]for k in ['original','rom','old_rom','ram'])
 need(c[:0x7fdc]==old[:0x7fdc]and c[0x7fe0:0xc0000]==old[0x7fe0:0xc0000],'native bank00..17 code unchanged from saving ROM')
 need(r[0x1f13:0x1f20]==bytes.fromhex('49000000100000180122cd8001'),'saved native frame predicts idle CPU')
 need(r[0x100b:0x100d]==bytes.fromhex('754a')and r[0x1133:0x1135]==bytes.fromhex('7549')and r[0x11a0]==0x14,'already adjacent facing Mage')
 need(r[0x10f9]==0x1d and r[0x10f2]==0x2d and r[0x10f5]==2 and int.from_bytes(r[0x1125:0x1127],'little')==50 and r[0x10bc]==0,'known declined baseline')
 need(s[0x4bc64:0x4bc66]==bytes.fromhex('4000'),'catch-up threshold64')
 need(s[0xdcf57:0xdcf5f]==c[0xdcf57:0xdcf5f]==bytes.fromhex('3c1900ff03f903fa'),'choice2 operand CF5D=03FA')
 need(all(c[x:y]==s[x:y]for x,y in SPANS),'known original fallback closure unchanged')
 need(r[0x129b]==0 and r[0x1684]==0 and r[0x180a:0x180c]==r[0x18f6:0x18f8]==r[0x1ff10:0x1ff12]==bytes(2),'quiescent input')
 need(r[0x119d]==1,'one-member equipment geometry')
 stones=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9]
 need(r[0x101d:0x102d]==b''.join(bytes([i,1])for i in stones)and r[0x102d:0x1099]==b'\xff'*108,'eight original stones and54 free slots')
 writes=[]if a.case=='repeat_decline'else[[0x10f9,0x1d,0x3d],[0x102d,0xff,0xe8],[0x102e,0xff,1]]
 receipt=dict(case=a.case,inputs={k:dict(sha256=PINS[k],bytes=len(v))for k,v in data.items()},restore_cpu=RESTORE,native_idle_cpu=IDLE,compatibility='Same native live frame; original code banks00..17 unchanged except checksum. Future private gateways differ intentionally. No active overlay frame.',source_spans=[dict(offset=f'{x:06X}',end=f'{y:06X}',sha256=sha(c[x:y]))for x,y in SPANS],source_choice=dict(start='1B:CF57',bytes='3C1900FF03F903FA',expected_second_choice_source='1B:CF5D',fallback='03FA'),setup_writes=writes,limits=dict(frame_cap=1200,runner_seconds=120,process_seconds=130,post_return_frames=60),scope='Prepared existing-field interaction; not a fresh-map runtime or natural story proof.')
 return paths,data,receipt
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','execute'])
 for k in PINS:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 p.add_argument('--case',choices=['repeat_decline','completed_fallback'],required=True);p.add_argument('--work',type=Path,required=True);a=p.parse_args()
 paths,data,receipt=preflight(a);d=a.work.resolve();here=Path(__file__).parent
 if a.action=='prepare':
  d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir()
  for n,b in [('probe.sfc',data['rom']),('capture.lua',data['capture']),('observe.lua',(here/'observe.lua').read_bytes())]:(d/n).write_bytes(b)
  cfg=dict(output=str(d),state=str(paths['state']),reference_ram=str(paths['ram']),capture_helper=str(d/'capture.lua'),case=a.case,frame_cap=1200,restore_cpu=RESTORE,idle_cpu=IDLE,setup=receipt['setup_writes'],party_count=1)
  (d/'job.lua').write_text('return '+lua(cfg)+'\n')
  for n in ['job.lua','observe.lua','capture.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  receipt['prepared_files']={n:dict(sha256=sha((d/n).read_bytes()),bytes=(d/n).stat().st_size)for n in ['probe.sfc','capture.lua','observe.lua','job.lua']}
  (d/'preflight.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(status='PREPARED_NOT_LAUNCHED',case=a.case,setup_writes=receipt['setup_writes'])));return
 saved=json.loads((d/'preflight.json').read_text());need(saved['inputs']==receipt['inputs']and saved['case']==a.case,'prepared input identity')
 for n,m in saved['prepared_files'].items():need(sha((d/n).read_bytes())==m['sha256'],'prepared file '+n)
 need((d/'observe.lua').read_bytes()==(here/'observe.lua').read_bytes(),'current observer')
 with(d/'launch.once').open('x')as f:f.write('One bounded process. Preserve any failure; no automatic retries.\n')
 env=os.environ|dict(LD_LIBRARY_PATH=str(paths['core'].parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
 try:
  q=subprocess.run([str(paths['runner']),str(d/'probe.sfc'),str(d/'observe.lua'),'120'],env=env,capture_output=True,timeout=130);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err);runtime=dict(exit_code=code,process_timeout=timed,diagnostics=(out+err).count(b'Uninitialized memory read'),files={f.name:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for f in sorted(d.iterdir())if f.is_file()})
 (d/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n');print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT')
 need(code==0 and not timed and (d/'result.json').exists(),'native process failure; no retry')
 need(not any(t in out+err for t in [b'LuaException',b'stack traceback',b'Script failed',b'assertion failed']),'observer error; no retry')
 need(json.loads((d/'result.json').read_text())['result']=='PASS_PREPARED_REVISIT_INTERACTION','functional failure; no retry')
if __name__=='__main__':main()
