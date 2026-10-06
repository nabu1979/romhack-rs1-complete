"""Run each already-prepared render continuation once,120frames/60seconds."""
from pathlib import Path
import argparse,hashlib,json,os,re,subprocess,time
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser();p.add_argument('variant',choices=['original','candidate']);v=p.parse_args().variant;d=ROOT/v;pre=json.loads((d/'preflight.json').read_text());inp=pre['inputs']
    for k,x in inp.items():
        if sha(Path(x['path']))!=x['sha256']:raise ValueError('Input identity '+k)
    if v=='candidate':
        check=json.loads((ROOT/'original/checked.json').read_text())
        if check['status']!='ONE_RENDER_CONTINUATION_VERIFIED':raise ValueError('Original was not verified')
    with(d/'launch.once').open('x')as f:f.write('One exact matching MSS restore, released inputs,120frames/60seconds, no retries/extensions.\n')
    env=os.environ|dict(LD_LIBRARY_PATH=str(Path(inp['core']['path']).parent),RS1_MESEN_HOME=str(d/'home'),RS1_RENDER_JOB=str(d/'job.lua'));start=time.monotonic()
    try:
        q=subprocess.run([inp['runner']['path'],inp['rom']['path'],str(d/'observer.lua'),'60'],env=env,capture_output=True,timeout=60);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
    except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
    (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err);a=re.findall(rb'Uninitialized memory read: \$([0-9A-Fa-f]{6})',out+err)
    rt=dict(exit_code=code,timeout=timed,seconds=time.monotonic()-start,diagnostics=len(a),unique_diagnostic_addresses=len(set(a)),files={x.name:sha(x)for x in d.iterdir()if x.is_file()});(d/'runtime.json').write_text(json.dumps(rt,indent=2)+'\n')
    print((d/'result.json').read_text()if(d/'result.json').exists()else'NO_RESULT');print(json.dumps({k:x for k,x in rt.items()if k!='files'}))
if __name__=='__main__':main()
