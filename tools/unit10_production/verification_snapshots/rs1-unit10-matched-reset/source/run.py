"""Launch-once bounded continuous run. Never restores emulator state."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def main():
    a=argparse.ArgumentParser();a.add_argument('variant',choices=['original','candidate']);v=a.parse_args().variant;d=ROOT/v
    pre=json.loads((d/'preflight.json').read_text());inp=pre['inputs']
    for k,x in inp.items():need(sha(Path(x['path']))==x['sha256'],'Input changed '+k)
    x=pre['initial_save_file'];need(sha(Path(x['path']))==x['sha256']==inp['sram']['sha256'],'Initial save identity')
    need(pre['frames_cap']==2400 and pre['seconds_cap']==360 and not pre['state_restore']and not pre['memory_injection']and not pre['setup_mutations'],'Fixed scope')
    if v=='candidate':
        rt=json.loads((ROOT/'original/runtime.json').read_text());r=json.loads((ROOT/'original/result.json').read_text())
        need(rt['exit_code']==0 and not rt['timeout']and r['result']=='MATCHED_COLD_SAVE_RESET_LOAD_FIELD','Stop after original failure')
    with(d/'launch.once').open('x')as f:f.write('Exactly one continuous cold boot -> actual LOAD -> menu SAVE -> console reset -> actual LOAD. Fixed 2400 frames / 360 seconds.\n')
    env=os.environ|dict(LD_LIBRARY_PATH=str(Path(inp['core']['path']).parent),RS1_MESEN_HOME=str(d/'home'),RS1_MATCHED_JOB=str(d/'job.lua'))
    start=time.monotonic()
    try:
        p=subprocess.run([inp['runner']['path'],inp['rom']['path'],str(d/'observer.lua'),'360'],env=env,capture_output=True,timeout=360)
        out,err,rc,timed=p.stdout,p.stderr,p.returncode,False
    except subprocess.TimeoutExpired as e:out,err,rc,timed=e.stdout or b'',e.stderr or b'',124,True
    (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
    addrs=re.findall(rb'Uninitialized memory read: \$([0-9A-Fa-f]{6})',out+err)
    report=dict(exit_code=rc,timeout=timed,seconds=time.monotonic()-start,diagnostics=(out+err).count(b'Uninitialized memory read'),unique_diagnostic_addresses=len(set(addrs)),first_diagnostic_addresses=[a.decode()for a in addrs[:16]],initial_sram_sha256=inp['sram']['sha256'],final_save_file_sha256=sha(Path(pre['initial_save_file']['path'])),files={p.name:sha(p)for p in d.iterdir()if p.is_file()})
    (d/'runtime.json').write_text(json.dumps(report,indent=2)+'\n')
    print((d/'result.json').read_text()if(d/'result.json').exists()else'NO_RESULT');print(json.dumps({k:report[k]for k in ['exit_code','timeout','seconds','diagnostics','unique_diagnostic_addresses','final_save_file_sha256']}))
if __name__=='__main__':main()
