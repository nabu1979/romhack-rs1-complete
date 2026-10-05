#!/usr/bin/env python3
"""Run one explicit side after offline preparation; never launch the other on failure."""
from pathlib import Path
import argparse,ctypes,ctypes.util,json,os,subprocess
from fixture import build,sha,need,SCRATCH,DELAYS
PINS={'base':'4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0','wsc':'82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412','state':'5f91c647bb7ae08951b4ccf27ca8d6bf346e6ecbe02c6347f7958d404001c97e','reference_ram':'beccbb20022ce2a3f982674b2e1ff25b762bc9a1b3a0d09bd319c95fc07052d0','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+json.dumps(str(k))+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 return str(v).lower()
def syntax(p):
 l=ctypes.CDLL(ctypes.util.find_library('lua5.4'));l.luaL_newstate.restype=ctypes.c_void_p;l.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p];l.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];l.lua_tolstring.restype=ctypes.c_char_p;l.lua_close.argtypes=[ctypes.c_void_p];s=l.luaL_newstate()
 try:
  if l.luaL_loadfilex(s,os.fsencode(p),None):raise ValueError(l.lua_tolstring(s,-1,None).decode())
 finally:l.lua_close(s)
def prepare(a):
 for k,h in PINS.items():need(sha(getattr(a,k).read_bytes())==h,k+' identity')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir();here=Path(__file__).parent
 b,m=build(a.base.read_bytes(),a.wsc.read_bytes(),a.side);rom=out/'probe.sfc';rom.write_bytes(b);(out/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 for n in ['observe.lua','capture.lua']:(out/n).write_bytes((here/n).read_bytes())
 actors=m['actors']
 for x in actors:x['total_tiles']=sum(k&15 for k in x['approach']+x['departure']);x['update_cap']=DELAYS[x['actor']-7]+16*x['total_tiles']+len(x['approach'])+len(x['departure'])+7
 cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),side=a.side,bridge=m['bridge_labels'],scene=m['scene_labels'],audio=m['audio_labels'],actors=actors,scratch=SCRATCH,update_cap=m['frame_cap_updates'],frame_hex=m['frame_hex'])
 job=out/'job.lua';job.write_text('local c='+lua(cfg)+'\nc.frame_bytes=c.frame_hex:gsub("..",function(x)return string.char(tonumber(x,16))end)\nreturn c\n')
 for p in [job,out/'observe.lua',out/'capture.lua']:syntax(p)
 files={k:getattr(a,k)for k in PINS}|{'rom':rom,'observer':out/'observe.lua','helper':out/'capture.lua','job':job}
 meta=dict(inputs={k:dict(sha256=sha(v.read_bytes()),bytes=v.stat().st_size)for k,v in files.items()},side=a.side,setup_game_writes=0,prefix_frame_cap=128,body_update_cap=667,tail_frame_cap=256,runner_seconds=120,process_seconds=130)
 (out/'prepared.json').write_text(json.dumps(meta,indent=2)+'\n');return out,rom,job,meta
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in [*PINS,'work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 p.add_argument('--side',choices=['candidate','control'],required=True);p.add_argument('--prepare-only',action='store_true');a=p.parse_args();out,rom,job,meta=prepare(a)
 if a.prepare_only:print(json.dumps({'prepared':str(out),'rom_sha256':sha(rom.read_bytes()),'runtime_started':False}));raise SystemExit(0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(out/'observe.lua'),'120'],env=env,text=True,capture_output=True,timeout=130);log=q.stdout+q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  log=txt(e.stdout)+txt(e.stderr)+'\nPROCESS_TIMEOUT\n';meta['exit_code']=124
 (out/'runner.log').write_text(log);meta['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')
 need(meta['exit_code']==0 and(out/'result.json').exists(),'process/terminal failure');r=json.loads((out/'result.json').read_text());print(json.dumps(r),flush=True);need(r['result']=='PASS_UNIFIED_NINE_RETURN_COMPONENTS','functional failure');need(sha(a.base.read_bytes())==PINS['base'],'stable base unchanged')
