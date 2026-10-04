#!/usr/bin/env python3
"""Pinned native-menu replay; local private artifacts, never uploads binaries."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import PARENT,ORIGINAL,WSC,STATE,CORE,RUNNER,require,sha,build
KINDS={'e0':(0xe0,5),'e2':(0xe2,4),'e6':(0xe6,2),'e9':(0xe9,4),'bag':(0xe0,5)}
CASES=[kind+'_'+side for kind in KINDS for side in ('parent','fixed')]
def inventory(item):return [item,1,0x26,1,0xe0,1,0xe1,1,0xe2,1,0xe3,1,0xe6,1,0xe9,1,0xe5,1,0xe7,1]+[255]*108
def lua(v):
    if isinstance(v,dict):return '{'+','.join(k+'='+lua(x)for k,x in v.items())+'}'
    if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,bool):return str(v).lower()
    return str(v)
def buttons(slot,equip):
    x=[[10,12,'y'],[100,102,'up'],[130,132,'a'],[190,192,'a'],[310,312,'right'],[340,342,'right'],[370,372,'a']]
    if equip:x += [[430+15*i,432+15*i,'down'] for i in range(slot)]+[[510,512,'a'],[550,552,'a']]
    return x

def main():
    p=argparse.ArgumentParser()
    for n in ('parent','original','wsc','state','core','runner','work'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--cases',default=','.join(CASES));p.add_argument('--resume',action='store_true');a=p.parse_args();a.work=a.work.resolve()
    for k,h in [('parent',PARENT),('original',ORIGINAL),('wsc',WSC),('state',STATE),('core',CORE),('runner',RUNNER)]:require(sha(getattr(a,k).read_bytes())==h,k+' hash')
    a.work.mkdir(parents=True,exist_ok=a.resume);b,m=build(a.parent.read_bytes(),a.wsc.read_bytes());out=a.work/'fixed.sfc'
    if out.exists():require(out.read_bytes()==b,'existing output')
    else:out.write_bytes(b)
    (a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n');obs=Path(__file__).with_name('probe.lua')
    def run(name,rom,cfg):
        d=a.work/name
        if a.resume and d.exists():return d
        d.mkdir();(d/'home').mkdir();cfg={'output':str(d),**cfg};(d/'job.lua').write_text('return '+lua(cfg)+'\n');(d/'observer.lua').write_bytes(obs.read_bytes())
        ids={k:{'bytes':f.stat().st_size,'sha256':sha(f.read_bytes())}for k,f in {'rom':rom,'state':Path(cfg['state']),'core':a.core,'runner':a.runner,'observer':obs,'job':d/'job.lua'}.items()}
        env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT9_STONES_JOB=str(d/'job.lua'))
        q=subprocess.run([str(a.runner.resolve()),str(rom.resolve()),str(d/'observer.lua'),'70'],env=env,capture_output=True,text=True,timeout=90)
        log=q.stdout+q.stderr;(d/'runner.log').write_text(log);ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'))
        (d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');require(q.returncode==0,name+' exit '+str(q.returncode));require(not any(x in log for x in ('stack traceback','must be called','LuaException','Script failed')),name+' Lua error')
        print(name,(d/'result.json').read_text().strip(),flush=True);return d
    cases=a.cases.split(',');require(len(set(cases))==len(cases)and set(cases)<=set(CASES),'cases')
    for name in cases:
        item,slot=KINDS[name.split('_')[0]];inv=inventory(item);bag=name.startswith('bag');rom=out if name.endswith('fixed')else a.parent
        d=run(name,rom,dict(state=str(a.state.resolve()),mode='equip',inventory=inv,item=item,buttons=buttons(slot,not bag),frames=660,shot=490))
        if not bag:
            f=(d/'final.ram').read_bytes();require(f[0x45+slot*2:0x47+slot*2]==bytes([item,1]),name+' legal selected slot')
            run(name+'_battle',rom,dict(state=str(d/'final.mss'),mode='battle',item=item,buttons=[[t,t+2,'b']for t in (10,40,70,100,130)]+[[180,184,'down']],frames=900))
if __name__=='__main__':main()
