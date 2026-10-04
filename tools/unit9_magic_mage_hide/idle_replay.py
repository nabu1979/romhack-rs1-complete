#!/usr/bin/env python3
"""Two60-frame read-only resumes identify post-conversation actor12 writers."""
import argparse,json,os,subprocess
from pathlib import Path
from fixture import PARENT,CORE,RUNNER,require,sha
from replay import lua
FIXED='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
def main():
    p=argparse.ArgumentParser()
    for n in('parent','core','runner','work'):p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();w=a.work.resolve();obs=Path(__file__).with_name('idle_probe.lua')
    for k,h in(('parent',PARENT),('core',CORE),('runner',RUNNER)):require(sha(getattr(a,k).read_bytes())==h,k+' pin')
    for side in('parent','fixed'):
        rom=a.parent.resolve()if side=='parent'else w/'fixed.sfc';require(sha(rom.read_bytes())==(PARENT if side=='parent'else FIXED),'rom')
        source=w/f'accept_{side}'/'npc_return.mss';d=w/f'idle_{side}';d.mkdir();(d/'home').mkdir();cfg={'output':str(d),'state':str(source),'frames':60};(d/'job.lua').write_text('return '+lua(cfg)+'\n');(d/'observer.lua').write_bytes(obs.read_bytes())
        ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in {'rom':rom,'state':source,'core':a.core,'runner':a.runner,'observer':obs,'job':d/'job.lua'}.items()}
        q=subprocess.run([str(a.runner.resolve()),str(rom),str(d/'observer.lua'),'30'],env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua')),capture_output=True,text=True,timeout=40);log=q.stdout+q.stderr;(d/'runner.log').write_text(log);ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');require(q.returncode==0 and not any(x in log for x in('LuaException','stack traceback','Script failed','assertion failed')),'runtime');print(side,(d/'trace.tsv').read_text(),flush=True)
if __name__=='__main__':main()
