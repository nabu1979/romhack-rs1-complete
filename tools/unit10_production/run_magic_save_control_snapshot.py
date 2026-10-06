"""One immutable native saved SRAM cold/title LOAD case, launch-once, 850f/150s."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def main():
    p=argparse.ArgumentParser();p.add_argument('variant',choices=['candidate','original']);a=p.parse_args();d=ROOT/a.variant
    pre=json.loads((d/'preflight.json').read_text());inp=pre['inputs']
    for k,v in inp.items():need(sha(Path(v['path']))==v['sha256'],'Input changed '+k)
    for k in ['initial_save_file','compatibility']:
        v=pre[k];need(sha(Path(v['path']))==v['sha256'],'Input changed '+k)
    need(not pre['memory_injection'] and not pre['state_restore'] and not pre['setup_mutations'],'No mutations')
    need(pre['frames_cap']==850 and pre['seconds_cap']==150 and pre['expected_B8B9']==0x30,'Fixed scope')
    expected='return {output="'+str(d)+'",mode="load",frames=850}\n'
    need((d/'job.lua').read_text()==expected,'Literal cold LOAD only job')
    need(inp['sram']['sha256']=='80ddd73d546f3c3215c32c611c12ee5c30d49a94f69e66f0c2b852f7b71e3985','Exact new saved SRAM')
    need(inp['observer']['sha256']=='00dae9630a7152f8cf7f1b142645212788f8a945813d4dff193a15d2712a9608','Unmodified source observer')
    with(d/'launch.once').open('x')as f:f.write('One cold boot/title LOAD observation, 850 frames and 150 seconds maximum.\n')
    env=os.environ|dict(LD_LIBRARY_PATH=str(Path(inp['core']['path']).parent),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT10_JOB=str(d/'job.lua'))
    start=time.monotonic()
    try:
        q=subprocess.run([inp['runner']['path'],inp['rom']['path'],str(d/'observer.lua'),'150'],env=env,capture_output=True,timeout=150)
        out,err,rc,timed=q.stdout,q.stderr,q.returncode,False
    except subprocess.TimeoutExpired as e:out,err,rc,timed=e.stdout or b'',e.stderr or b'',124,True
    elapsed=time.monotonic()-start
    (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
    addresses=re.findall(rb'Uninitialized memory read: \$([0-9A-Fa-f]{6})',out+err)
    report=dict(exit_code=rc,timeout=timed,seconds=elapsed,diagnostics=(out+err).count(b'Uninitialized memory read'),unique_diagnostic_addresses=len(set(addresses)),first_diagnostic_addresses=[x.decode()for x in addresses[:16]],initial_sram_sha256=pre['initial_save_file']['sha256'],final_save_file_sha256=sha(Path(pre['initial_save_file']['path'])),files={p.name:sha(p)for p in d.iterdir()if p.is_file()})
    (d/'runtime.json').write_text(json.dumps(report,indent=2)+'\n')
    print((d/'result.json').read_text()if(d/'result.json').exists()else'NO_RESULT')
    print(json.dumps({k:report[k]for k in ['exit_code','timeout','seconds','diagnostics','unique_diagnostic_addresses','final_save_file_sha256']}))
if __name__=='__main__':main()
