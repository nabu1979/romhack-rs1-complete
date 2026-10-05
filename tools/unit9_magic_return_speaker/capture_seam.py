#!/usr/bin/env python3
"""One same-ROM candidate-only acquisition of the genuine unfetched return tail."""
from pathlib import Path
import argparse,ctypes,ctypes.util,hashlib,json,os,subprocess
PINS={'rom':'ff6b2afe936a1ed1d663d946f34fb081e3a975442958cd1876b4a04c323c85c8','state':'5f91c647bb7ae08951b4ccf27ca8d6bf346e6ecbe02c6347f7958d404001c97e','reference_ram':'beccbb20022ce2a3f982674b2e1ff25b762bc9a1b3a0d09bd319c95fc07052d0','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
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
EXTENSION='''
-- The game ROM is unchanged. Stop before the first original tail byte is fetched.
cb(0x00a0a5,function()
 if phase~='tail'or r(0x129e)~=0x22 or rw(0x129c)~=0xca41 then return end
 local s=state()
 if not need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and rw(0x129f)==0xca83 and r(0x129b)==0,'TAIL_SEAM_ABI')then return end
 if not need(rw(0x15e0)&0xfff==0xf4 and rw(0x100b)==0x301c and rw(0x112b)==0x301c and r(0x10fc)==3 and r(0x10f9)==0x2d and rw(0x1ff10)==0x215a and grantWrites==18 and raw(0x101d,124)==source.granted,'TAIL_SEAM_FIELDS')then return end
 finish('PASS_POST_NINE_UNFETCHED_TAIL_SEAM')
end)
emu.addEventCallback(function()if phase~='restore'and phase~='done'and phase~='stopping'and frames>524 then finish('FAIL_SEAM_FRAME_CAP')end end,emu.eventType.endFrame)
'''
def main():
 p=argparse.ArgumentParser()
 for n in [*PINS,'source_observer','source_build','work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args()
 for n,h in PINS.items():need(sha(getattr(a,n).read_bytes())==h,n+' identity')
 m=json.loads(a.source_build.read_text());need(m['sha256']==PINS['rom']and m['tail']==0xca41 and m['script_end']==0xca83,'run3 build seam')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir();observer=out/'observe.lua';source=a.source_observer.read_text();need(source.count('local load;load=add(function()')==1,'observer extension boundary');observer.write_text(source.replace('local load;load=add(function()',EXTENSION+'\nlocal load;load=add(function()'))
 helper=out/'capture.lua';helper.write_bytes(Path(__file__).with_name('capture.lua').read_bytes())
 actors=m['actors'];frame=bytes.fromhex(m['frame_hex'])
 for x in actors:
  i=x['actor']-7;x['total_tiles']=sum(v&15 for v in x['approach']+x['departure']);R=int.from_bytes(frame[7+3*i:9+3*i],'little');x['update_cap']=R+16*x['total_tiles']+len(x['approach'])+len(x['departure'])+7
 cfg=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(helper),side='candidate',bridge=m['bridge_labels'],scene=m['scene_labels'],audio=m['audio_labels'],actors=actors,scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,frame_hex=m['frame_hex'])
 job=out/'job.lua';job.write_text('local c='+lua(cfg)+'\nc.frame_bytes=c.frame_hex:gsub("..",function(x)return string.char(tonumber(x,16))end)\nreturn c\n')
 for f in [observer,helper,job]:syntax(f)
 files={n:getattr(a,n)for n in [*PINS,'source_observer','source_build']}|{'observer':observer,'helper':helper,'job':job};meta=dict(inputs={k:dict(bytes=v.stat().st_size,sha256=sha(v.read_bytes()))for k,v in files.items()},frame_cap=524,expected_measured_frame=516,runner_seconds=80,process_seconds=90,ROM_edits=0,setup_game_writes=0)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(a.rom.resolve()),str(observer),'80'],env=env,text=True,capture_output=True,timeout=90);log=q.stdout+q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  log=txt(e.stdout)+txt(e.stderr)+'\nPROCESS_TIMEOUT\n';meta['exit_code']=124
 (out/'runner.log').write_text(log);meta['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')
 need(meta['exit_code']==0 and meta['diagnostics']==0 and(out/'result.json').exists(),'terminal/process failure');r=json.loads((out/'result.json').read_text());print(json.dumps(r),flush=True);need(r['result']=='PASS_POST_NINE_UNFETCHED_TAIL_SEAM'and r['frames']<=524,'seam acceptance')
 for n in ['final.mss','final.ram','final.png','final.state.tsv']:need((out/n).is_file(),'complete capture '+n)
 need(sha(a.rom.read_bytes())==PINS['rom'],'same ROM unchanged')
if __name__=='__main__':main()
