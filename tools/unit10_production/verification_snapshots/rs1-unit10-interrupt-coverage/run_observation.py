#!/usr/bin/env python3
"""One named isolated observation only; no retries or canonical-file writes."""
import argparse,hashlib,json,os,shutil,subprocess
from pathlib import Path
from analyze_windows import ROOT,CAND,SHA,need

HERE=Path(__file__).resolve().parent
PRIVATE=Path('/workspace/shared/rs1-private-continuation/RS1_PRIVATE_HANDOFF_DOTS_2026-10-04')
CORE=PRIVATE/'runtime/MesenCore.so';RUNNER=PRIVATE/'runtime/mesen_sfc_input_runner'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
    if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
    if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
    if isinstance(v,str):return json.dumps(v)
    if isinstance(v,bool):return str(v).lower()
    if v is None:return 'nil'
    return str(v)
def restore_cpu(path):
    values={}
    for line in path.read_text().splitlines():
        k,v=line.split('\t',1)
        if k in ['cpu.'+x for x in ['a','x','y','ps','d','dbr','sp','k','pc','emulationMode']]:values[k[4:]]=(v=='true'if v in ['true','false']else int(v))
    return values
def config(name,plan):
    fixtures=plan['fixtures'];cfg={'name':name,'kind':'NATURAL_NO_STATE_WRITES'}
    if name=='prepare_cleanup':
        f=fixtures['cleanup']['prepare'];cfg.update(prepare=True,input_mode='victory',absolute_frame=1026,state=f['state']['path'],ram=f['ram']['path'],frame_cap=f['frame_cap'],stop_before_pc=int(f['stop_before_pc'],16))
        # Bound from the preserved first frame0 read-only attempt; exact source
        # RAM matches, no CPU repair. Entry is original LDA $1206, M8/DB00.
        cfg['expected_cpu']=dict(k=0,pc=0x893b,a=1,x=0xfe,y=0x1c20,ps=0x20,d=0x1200,dbr=0,sp=0x1ec5,emulationMode=False)
    elif name=='prepare_load':cfg.update(prepare=True,input_mode='boot',frame_cap=340,stop_before_pc=0x208600)
    else:
        row=next((x for x in plan['simulated_cases']+plan['natural_controls']+[plan['noop_control']]if x['name']==name),None);need(row is not None,'Unknown finite case')
        cfg.update(row);f=fixtures[row['fixture']]
        cfg.update(frame_cap=f['frame_cap'],stop_before_pc=int(f['stop_before_pc'],16))
        if row['fixture']in ('prefix','post'):
            cfg.update(state=f['state']['path'],ram=f['ram']['path'],expected_first_pc=int(f['expected_entry'],16))
            if row['fixture']=='prefix':cfg.update(expected_cpu=dict(k=0x21,pc=0xb09b,a=0xffff,x=0x1ce,y=0x20,ps=0x21,d=0x1200,dbr=0,sp=0x1f11,emulationMode=False))
            else:cfg.update(input_mode='post',absolute_frame=2092,expected_cpu=dict(k=0x21,pc=0xb0f9,a=0x4702,x=0x40,y=0x5f,ps=0x23,d=0x1200,dbr=0,sp=0x1f07,emulationMode=False))
        else:
            source_name={'cleanup':'prepare_cleanup_entry_correction','load':'prepare_load'}[row['fixture']]
            d=HERE/'runs'/source_name;result=json.loads((d/'result.json').read_text());need(result['status']=='PREPARED_CAPTURE','Preparation not complete')
            cfg.update(state=str(d/'final.mss'),ram=str(d/'final.ram'),expected_cpu=restore_cpu(d/'final.state.tsv'),expected_first_pc=int(f['expected_entry'],16))
        for k in ['force_before_pc','expected_stacked_return_pc']:
            if k in cfg:cfg[k]=int(cfg[k],16)
    return cfg
def main():
    p=argparse.ArgumentParser();p.add_argument('case');p.add_argument('--output-name');a=p.parse_args()
    plan=json.loads((HERE/'finite-plan.json').read_text());cfg=config(a.case,plan)
    need(sha(CAND)==SHA,'Candidate identity')
    need(sha(CORE)=='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','Core identity')
    need(sha(RUNNER)=='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','Runner identity')
    d=HERE/'runs'/(a.output_name or a.case);d.mkdir(parents=True,exist_ok=False);home=d/'home';(home/'Saves').mkdir(parents=True)
    sram=Path(plan['fixtures']['load']['prepare']['cold_boot_sram']['path']);need(sha(sram)==plan['fixtures']['load']['prepare']['cold_boot_sram']['sha256'],'SRAM identity')
    shutil.copyfile(sram,home/'Saves/candidate.srm');cfg['output']=str(d)
    observer=d/'observer.lua';shutil.copyfile(HERE/'observer.lua',observer)
    job=d/'job.lua';job.write_text('return '+lua(cfg)+'\n')
    inputs={'rom':CAND,'core':CORE,'runner':RUNNER,'sram':sram,'observer':observer,'job':job}
    if cfg.get('state'):inputs.update(state=Path(cfg['state']),ram=Path(cfg['ram']))
    metadata=dict(case=a.case,config=cfg,inputs={k:dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)for k,p in inputs.items()},declared_intervention=('cpu.needNmi false->true once'if cfg['kind']=='SIMULATED_PENDING_NMI_NOT_NATURAL'else'cpu.needNmi false->false once'if cfg['kind']=='NOOP_PENDING_FLAG_FALSE_TO_FALSE'else'none'),canonical_writes=False)
    (d/'preflight.json').write_text(json.dumps(metadata,indent=2)+'\n')
    subprocess.run(['texluac','-p',str(observer)],check=True)
    env=os.environ|dict(LD_LIBRARY_PATH=str(CORE.parent),RS1_MESEN_HOME=str(home),RS1_INTERRUPT_JOB=str(job))
    try:
        proc=subprocess.run([str(RUNNER),str(CAND),str(observer),'180'],env=env,capture_output=True,timeout=195)
        rc,out,err,timed=proc.returncode,proc.stdout,proc.stderr,False
    except subprocess.TimeoutExpired as e:rc,out,err,timed=124,e.stdout or b'',e.stderr or b'',True
    (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
    runtime=dict(exit_code=rc,timeout=timed,diagnostics=(out+err).count(b'Uninitialized memory read'),files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p))for p in d.iterdir()if p.is_file()})
    (d/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
    print((d/'result.json').read_text()if(d/'result.json').exists()else'NO_RESULT')
    print(json.dumps({k:runtime[k]for k in ['exit_code','timeout','diagnostics']}))
if __name__=='__main__':main()
