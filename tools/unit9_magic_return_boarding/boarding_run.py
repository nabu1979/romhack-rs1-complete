#!/usr/bin/env python3
"""One bounded native boarding primitive from an explicit legacy NPC_CALL state."""
from pathlib import Path
import argparse,ctypes,ctypes.util,hashlib,json,os,subprocess
PINS={'base':'4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0','state':'5f91c647bb7ae08951b4ccf27ca8d6bf346e6ecbe02c6347f7958d404001c97e','reference_ram':'beccbb20022ce2a3f982674b2e1ff25b762bc9a1b3a0d09bd319c95fc07052d0','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+json.dumps(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 return str(v).lower()
def syntax(p):
 lib=ctypes.CDLL(ctypes.util.find_library('lua5.4'));lib.luaL_newstate.restype=ctypes.c_void_p
 lib.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p];lib.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];lib.lua_tolstring.restype=ctypes.c_char_p;lib.lua_close.argtypes=[ctypes.c_void_p]
 s=lib.luaL_newstate()
 try:
  if lib.luaL_loadfilex(s,os.fsencode(p),None):raise ValueError(lib.lua_tolstring(s,-1,None).decode())
 finally:lib.lua_close(s)
def build(base):
 need(sha(base)==PINS['base'],'base identity');q=base[0x10e400:0x10e558];first=bytes.fromhex('a9269f1d107ea9019f1e107e');need(q.count(first)==1,'first insertion')
 at=q.index(first)-3;call=q[at:at+3];need(call[0]==0x20,'native free-slot call')
 block=b''.join(call+bytes([0xa9,s])+bytes.fromhex('9f1d107ea9019f1e107e')for s in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]);need(q[at:at+len(block)]==block and len(block)==135,'nine insertion block')
 script=bytes.fromhex('0f93140200ff');edits=[(0x10e400+at,bytes([0xea])*len(block)),(0x114400,script)];b=bytearray(base)
 for a,d in edits:b[a:a+len(d)]=d
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 diff=[i for i,(a,z)in enumerate(zip(base,b))if a!=z];allowed=set(range(0x7fdc,0x7fe0))
 for a,d in edits:allowed.update(range(a,a+len(d)))
 need(set(diff)<=allowed and b[0x2172:0x2176]==base[0x2172:0x2176]and b[0x201a:0x201e]==base[0x201a:0x201e],'private edits only')
 return bytes(b),dict(status='UNVERIFIED_BOARDING_PRIMITIVE',base_sha256=sha(base),sha256=sha(b),changed_offsets=diff,edits=[dict(offset=f'{a:06X}',bytes=len(d))for a,d in edits],early_grants_removed=9,script='0F93 1402 00FF',stop_before='22:C404',native_boarding='01:C056/C07D',new_persistent_RAM=0,new_common_hook=False,limits=['Compatible legacy NPC_CALL primitive; historical artificial B8=2/B9=D and empty inventory lineage.','No additional WSC directional movement, birds, return dialogue, grant or map exit.'])
def main():
 ap=argparse.ArgumentParser()
 for n in [*PINS,'work']:ap.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=ap.parse_args()
 for n,h in PINS.items():need(sha(getattr(a,n).read_bytes())==h,n+' identity')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir();here=Path(__file__).parent
 data,m=build(a.base.read_bytes());rom=out/'probe.sfc';rom.write_bytes(data);(out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 for n in ['boarding.lua','capture.lua']:(out/n).write_bytes((here/n).read_bytes())
 cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),frame_cap=128)
 job=out/'job.lua';job.write_text('return '+lua(cfg)+'\n')
 for f in [job,out/'boarding.lua',out/'capture.lua']:syntax(f)
 files={n:getattr(a,n)for n in PINS}|{'rom':rom,'observer':out/'boarding.lua','helper':out/'capture.lua','job':job}
 meta=dict(inputs={n:dict(sha256=sha(p.read_bytes()),bytes=p.stat().st_size)for n,p in files.items()},frame_cap=128,runner_seconds=60,setup_game_writes=0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:
  q=subprocess.run([str(a.runner.resolve()),str(rom),str(out/'boarding.lua'),'60'],env=env,text=True,capture_output=True,timeout=65);log=q.stdout+q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def text(x):return x.decode(errors='replace')if isinstance(x,bytes)else(x or'')
  log=text(e.stdout)+text(e.stderr)+'\nPROCESS_TIMEOUT\n';meta['exit_code']=124
 (out/'runner.log').write_text(log);meta['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')
 need(meta['exit_code']==0,'process failure');need((out/'result.json').exists(),'missing terminal result');r=json.loads((out/'result.json').read_text());print(json.dumps(r),flush=True);need(r['result']=='PASS_NATIVE_BOARDING_DISPLAY','functional failure')
 need((out/'final.ram').read_bytes()[0x101d:0x1099]==a.reference_ram.read_bytes()[0x101d:0x1099],'inventory postcheck');need(sha(a.base.read_bytes())==PINS['base'],'stable base unchanged')
if __name__=='__main__':main()
