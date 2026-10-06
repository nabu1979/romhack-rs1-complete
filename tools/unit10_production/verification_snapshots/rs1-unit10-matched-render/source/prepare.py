"""Prepare only the separately confirmed bounded render followups."""
from pathlib import Path
import hashlib,json,shutil,subprocess,sys
ROOT=Path(__file__).resolve().parents[1];PARENT=ROOT.parent/'rs1-unit10-matched-reset'
sys.path.insert(0,str(PARENT/'source'));from inspect_endpoints import read_mss
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ident(p):return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
def need(x,m):
    if not x:raise ValueError(m)
def write(p,j):p.write_text(json.dumps(j,indent=2)+'\n')
def main():
    obs=ROOT/'source/observer.lua';subprocess.run(['texluac','-p',str(obs)],check=True)
    policy=dict(status='SEPARATE_RENDER_CONTINUATION_PREPARED',cases=['original','candidate'],frames_cap_each=120,seconds_cap_each=60,restores_per_case=1,input_pulses=0,game_value_writes=0,cap_extensions=0,repeats=0,stop='Observe native01:BD58; then01:80CE with exact field/fade/PPU conditions; then discard first partial-frame boundary and observe two complete rendered frames, finishing at next qualifying01:80CE.',cap_basis='Empirical prior actual LOAD+180 rendered endpoint versus preserved+95 transition endpoint leaves85-frame observed gap;35-frame allowance, not a proven worst-case.',diagnostic_scope='MSS-restored fresh-debugger histories are separate from the1940-frame continuous pair. No causal extrapolation from counts.',preserved_pair=ident(PARENT/'summary.json'))
    write(ROOT/'plan.json',policy)
    for v in policy['cases']:
        src=PARENT/v;pre=json.loads((src/'preflight.json').read_text());rt=json.loads((src/'runtime.json').read_text());d=ROOT/v;d.mkdir();(d/'home/Saves').mkdir(parents=True)
        inputs={k:pre['inputs'][k]for k in ['rom','core','runner']}
        for k,n in [('state','final.mss'),('ram','final.ram'),('sram','final.sram')]:
            p=src/n;need(sha(p)==rt['files'][n],'Preserved endpoint identity');inputs[k]=ident(p)
        f,_=read_mss(src/'final.mss');need(f['memoryManager.workRam']==(src/'final.ram').read_bytes(),'MSS/RAM exact')
        cpu={k:int.from_bytes(f['cpu.'+k],'little')for k in ['k','pc','a','x','y','ps','d','dbr','sp']}
        need(cpu['pc']==0x8488 and cpu['k']==0,'Preserved native NMI endpoint')
        shutil.copyfile(obs,d/'observer.lua');shutil.copyfile(src/'final.sram',d/'home/Saves'/(Path(inputs['rom']['path']).stem+'.srm'))
        job='return {output='+json.dumps(str(d))+',state='+json.dumps(str(src/'final.mss'))+',ram='+json.dumps(str(src/'final.ram'))+',cpu={'+','.join(k+'='+str(n)for k,n in cpu.items())+'}}\n'
        (d/'job.lua').write_text(job);subprocess.run(['texluac','-p',str(d/'job.lua')],check=True)
        inputs.update(observer=ident(d/'observer.lua'),job=ident(d/'job.lua'),plan=ident(ROOT/'plan.json'),runner_source=ident(ROOT/'source/run.py'))
        for k,x in inputs.items():need(sha(Path(x['path']))==x['sha256'],'Pinned input '+k)
        write(d/'preflight.json',dict(inputs=inputs,variant=v,exact_same_ROM=True,frames=120,seconds=60,input_pulses=0,game_value_writes=0,state_restores=1,expected_cpu=cpu))
    print(json.dumps(policy))
if __name__=='__main__':main()
