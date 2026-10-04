#!/usr/bin/env python3
"""Four paired prepared-endpoint native input runs, no post-setup writes."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import PARENT,ORIGINAL,WSC,STATE,CORE,RUNNER,STONES,build,require,sha
CASES=('accept_parent','accept_fixed','decline_parent','decline_fixed')
def lua(v):
    if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
    if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,bool):return str(v).lower()
    return str(v)
def setup(source,park):
    require(source[0x100b:0x100d]==bytes.fromhex('7555')and source[0x15e0]==0xf9,'prepared source')
    require(source[0x180a:0x180c]==source[0x18f6:0x18f8]==source[0x1ff10:0x1ff12]==bytes(2)and source[0x1ff20:0x1ff42]==bytes(34),'source quiescent')
    require(park==bytes.fromhex('e5061d30'),'authentic parked record')
    bag=sum(([i,1]for i in STONES),[])+[255]*108
    return [[0x10f2,source[0x10f2]&15],[0x10f9,0x1d]]+[[0x101d+i,v]for i,v in enumerate(bag)]+[[0x1015+i,v]for i,v in enumerate(park)]
def config(d,state,source,park,m,accept,fixed):
    marks={'hide':int(m['hide_dispatch'][3:],16),'child':int(m['child_dispatch'][3:],16),'loss':int(m['loss_dispatch'][3:],16),'wake':int(m['wake_dispatch'][3:],16)}if fixed else {'loss':int(m['loss_dispatch'][3:],16)-9,'wake':int(m['wake_dispatch'][3:],16)-9}
    return dict(output=str(d),state=str(state),frames=1800,inputs=[[30,208,'up']],dialogue=True,choices=[2,1 if accept else 2],stop_return=True,setup=setup(source,park),event_snap=True,marks=marks)
def main():
    p=argparse.ArgumentParser()
    for n in('parent','original','wsc','state','park','core','runner','work'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--cases',default=','.join(CASES));p.add_argument('--resume',action='store_true');a=p.parse_args();a.work=a.work.resolve()
    for k,h in(('parent',PARENT),('original',ORIGINAL),('wsc',WSC),('state',STATE),('core',CORE),('runner',RUNNER)):require(sha(getattr(a,k).read_bytes())==h,k+' pin')
    a.work.mkdir(parents=True,exist_ok=a.resume);b,m=build(a.parent.read_bytes(),a.original.read_bytes(),a.wsc.read_bytes());target=a.work/'fixed.sfc'
    if target.exists():require(target.read_bytes()==b,'existing candidate')
    else:target.write_bytes(b)
    (a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n');obs=Path(__file__).with_name('probe.lua');source=a.state.with_suffix('.ram').read_bytes();park=a.park.read_bytes()[0x1015:0x1019]
    cases=a.cases.split(',');require(set(cases)<=set(CASES)and len(cases)==len(set(cases)),'cases')
    for name in cases:
        d=a.work/name
        if a.resume and d.exists():continue
        d.mkdir();(d/'home').mkdir();fixed=name.endswith('fixed');rom=target if fixed else a.parent.resolve();cfg=config(d,a.state.resolve(),source,park,m,name.startswith('accept'),fixed)
        (d/'job.lua').write_text('return '+lua(cfg)+'\n');(d/'observer.lua').write_bytes(obs.read_bytes())
        ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in {'rom':rom,'state':a.state,'state_ram':a.state.with_suffix('.ram'),'park_source':a.park,'core':a.core,'runner':a.runner,'observer':obs,'job':d/'job.lua'}.items()}
        env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'))
        q=subprocess.run([str(a.runner.resolve()),str(rom),str(d/'observer.lua'),'100'],env=env,capture_output=True,text=True,timeout=120)
        log=q.stdout+q.stderr;(d/'runner.log').write_text(log);ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n')
        require(q.returncode==0,name+' process exit');require(not any(x in log for x in('LuaException','stack traceback','Script failed','assertion failed')),name+' Lua error');print(name,(d/'result.json').read_text().strip(),flush=True)
if __name__=='__main__':main()
