"""Run/verify Unit 7 B8 persistence, initialization and bounded consumer fixtures."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess

SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
POC='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
CORE='15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57'
RUNNER='2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743'

def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def lua(s):
    return repr(str(s)).replace('\\\\','\\').replace("'",'"')

def parse_kv(path):
    return dict(line.split('=',1) for line in Path(path).read_text().splitlines())

def parse_tsv(path):
    rows=[]
    for line in Path(path).read_text().splitlines():
        fs=line.split('\t')
        row={'tag':fs[0]}
        row.update(x.split('=',1) for x in fs[1:])
        rows.append(row)
    return rows

def build_consumer(original):
    rom=bytearray(Path(original).read_bytes())
    rom.extend(b'\xff'*(0x200000-len(rom)))
    code=bytearray(); labels={}; fix=[]
    def b(*xs): code.extend(xs)
    def label(n): labels[n]=len(code)
    def beq(n): b(0xF0,0); fix.append((len(code)-1,n,'rel'))
    def jmp(n): b(0x4C,0,0); fix.append((len(code)-2,n,'abs'))
    b(0xAF,0xF9,0x10,0x7E)
    b(0x4A,0x4A,0x4A,0x4A)
    for v,n in [(0,'zero'),(1,'one'),(2,'two'),(3,'three')]:
        b(0xC9,v); beq(n)
    b(0xA9,0xFF); jmp('stop')
    for n,v in [('zero',0),('one',1),('two',3),('three',5)]:
        label(n); b(0xA9,v); jmp('stop')
    label('stop'); b(0xEA,0x80,0xFD)
    for pos,n,kind in fix:
        if kind=='rel':
            rel=labels[n]-(pos+1)
            assert -128<=rel<=127
            code[pos]=rel&255
        else:
            addr=0x8000+labels[n]
            code[pos]=addr&255
            code[pos+1]=(addr>>8)&255
    rom[0x180000:0x180000+len(code)]=code
    return bytes(rom),0x300000+0x8000+labels['stop'],code.hex(' ')

def run_proc(runner,rom,script,env,log,timeout=25):
    e=os.environ.copy()
    e.update(env)
    e['LD_LIBRARY_PATH']=str(Path(runner).parent)
    p=subprocess.run([str(runner),str(rom),str(script),'15'],env=e,capture_output=True,text=True,timeout=timeout)
    Path(log).write_text(p.stdout+p.stderr)
    return p.returncode

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('workspace',type=Path)
    ap.add_argument('--runs',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--verify-only',action='store_true')
    args=ap.parse_args()

    root=args.workspace.resolve()
    runs=args.runs.resolve()
    tools=Path(__file__).resolve().parent
    paths={
        'original':root/'original.sfc',
        'poc':root/'private/connection_probe.sfc',
        'state':root/'private/state.mss',
        'core':root/'runtime/MesenCore.so',
        'runner':root/'runtime/mesen_headless_runner',
    }
    expected={'original':SFC,'poc':POC,'state':STATE,'core':CORE,'runner':RUNNER}
    ids={k:digest(v) for k,v in paths.items()}
    assert ids==expected,(ids,expected)

    fixture,stop,code=build_consumer(paths['original'])
    fixture_path=runs/'consumer_fixture.sfc' if args.verify_only else None
    scripts={
        'persistence':tools/'unit7_persistence_runtime_probe.lua',
        'init':tools/'unit7_init_runtime_probe.lua',
        'consumer':tools/'unit7_consumer_runtime_probe.lua',
    }
    script_hashes={k:digest(v) for k,v in scripts.items()}

    if not args.verify_only:
        if runs.exists():
            raise RuntimeError('Use a fresh --runs directory')
        runs.mkdir(parents=True)
        fixture_path=runs/'consumer_fixture.sfc'
        fixture_path.write_bytes(fixture)
        execution={}
        for b8 in range(4):
            for kind in ('original','poc'):
                d=runs/f'b8_{b8}_{kind}'
                d.mkdir()
                job=d/'job.lua'
                job.write_text(f'return {{source={lua(paths["state"])},output={lua(d)},slot=0,b8={b8},b9=13}}\n')
                ec=run_proc(paths['runner'],paths[kind],scripts['persistence'],{'RS1_UNIT7_JOB':str(job)},d/'runner.log')
                execution[d.name]=ec
                if ec:
                    raise RuntimeError(f'{d.name}: exit {ec}')
        d=runs/'init'
        d.mkdir()
        job=d/'job.lua'
        job.write_text(f'return {{source={lua(paths["state"])},output={lua(d)}}}\n')
        ec=run_proc(paths['runner'],paths['original'],scripts['init'],{'RS1_UNIT7_INIT_JOB':str(job)},d/'runner.log')
        execution['init']=ec
        if ec:
            raise RuntimeError(f'init: exit {ec}')
        for stage in (0,1,2,3,4,15):
            d=runs/f'consumer_{stage}'
            d.mkdir()
            job=d/'job.lua'
            job.write_text(f'return {{source={lua(paths["state"])},output={lua(d)},stage={stage},stop={stop}}}\n')
            ec=run_proc(paths['runner'],fixture_path,scripts['consumer'],{'RS1_UNIT7_CONSUMER_JOB':str(job)},d/'runner.log')
            execution[d.name]=ec
            if ec:
                raise RuntimeError(f'{d.name}: exit {ec}')
        (runs/'execution.json').write_text(json.dumps(execution,indent=2)+'\n')
        (runs/'environment.json').write_text(json.dumps({
            'inputs':ids,
            'scripts':script_hashes,
            'consumer_fixture_sha256':digest(fixture_path),
            'consumer_code':code,
            'consumer_stop':f'30:{stop&0xffff:04X}',
        },indent=2)+'\n')
    else:
        assert runs.exists()
        assert (runs/'consumer_fixture.sfc').read_bytes()==fixture
        env=json.loads((runs/'environment.json').read_text())
        assert env['inputs']==ids
        assert env['scripts']==script_hashes
        fixture_path=runs/'consumer_fixture.sfc'

    execution=json.loads((runs/'execution.json').read_text())
    assert all(v==0 for v in execution.values())
    cases={}
    bad_terms=('bad argument','stack traceback','assertion failed')

    for b8 in range(4):
        exp=f'{(b8<<4)|0xD:02X}'
        for kind in ('original','poc'):
            d=runs/f'b8_{b8}_{kind}'
            rows=parse_tsv(d/'trace.tsv')
            ck=parse_kv(d/'slot_check.txt')
            by={r['tag']:r for r in rows}
            assert [r['tag'] for r in rows]==['SAVE_FIXTURE','SAVE_RETURN','LOAD_FIXTURE','LOAD_RETURN']
            assert ck['slotbyte']==exp and ck['checksum_calc']==ck['checksum_stored'] and ck['term']=='CDCD'
            assert by['LOAD_FIXTURE']['flagbyte']=='E4' and by['LOAD_RETURN']['flagbyte']==exp
            assert int(by['LOAD_RETURN']['flagbyte'],16)&15==13 and by['LOAD_RETURN']['ff12']=='96'
            assert int(by['LOAD_RETURN']['a'],16)&255==255
            if kind=='poc':
                assert all(by['LOAD_RETURN'][x]=='00' for x in ('ff00','ff0f','ff10','ff11'))
            else:
                assert [by['LOAD_RETURN'][x] for x in ('ff00','ff0f','ff10','ff11')]==['40','4F','5A','03']
            log=(d/'runner.log').read_text()
            assert not any(x in log for x in bad_terms)
            cases[f'b8_{b8}_{kind}']={
                'saved_and_restored_byte':exp,
                'b9_preserved':True,
                'checksum_valid':True,
                'terminator_valid':True,
                'transient_cleared':kind=='poc',
                'return_success':True,
                'runner_mz_zip_diagnostics':log.count('mz_zip_writer_add_file() failed!'),
            }

    init_rows=parse_tsv(runs/'init/result.tsv')
    assert init_rows[0]['flagbyte']=='AD'
    assert init_rows[1]['flagbyte']=='00'
    assert init_rows[1]['pc']=='00:8FFF'

    masks={0:0,1:1,2:3,3:5,4:255,15:255}
    consumer={}
    for stage,exp in masks.items():
        row=parse_tsv(runs/f'consumer_{stage}/result.tsv')[0]
        got=int(row['mask'],16)
        assert got==exp and (int(row['flagbyte'],16)&15)==13
        consumer[str(stage)]={'mask':f'{got:02X}','expected':f'{exp:02X}','pass':True}

    report={
        'status':'PASS Unit 7 bounded runtime persistence/init/consumer validation',
        'date':'2026-10-03',
        'inputs':ids,
        'scripts':script_hashes,
        'persistent':{'flag':'B8','wram_byte':'10F9','nibble':'high','adjacent':'B9 low nibble sentinel D','cases':cases},
        'initialization':{'entry':'00:818A','injected_before':'AD','returned_after':'00','pass':True},
        'consumer_masks':{
            'bit0':'SHERYL_DONE (stage>=1)',
            'bit1':'MAGIC_RETURN_READY (stage==2)',
            'bit2':'MAGIC_DONE (stage==3)',
            'reserved':'stage4..15 fail closed as FF',
            'cases':consumer,
        },
        'transient':{
            'candidate':'7F:FF00..FF11',
            'poc_load_clears':True,
            'original_control_retains_fixture_values':True,
            'adjacent_FF12_preserved':True,
        },
        'consumer_fixture':{
            'sha256':digest(fixture_path),
            'bytes':len(fixture),
            'code':code,
            'stop':f'30:{stop&0xffff:04X}',
        },
        'limitations':[
            'Synthetic native SAVE/LOAD entries, not menu traversal',
            'Consumer helper is a bounded classifier for the selected storage semantics; full official event integration remains Unit 9',
            'Existing PoC load hook also clears legacy FF41, but Unit 7 final transient allocation does not require FF41',
            'Mesen emitted mz_zip_writer_add_file diagnostics on process shutdown in this container; target runner exits were zero and no Lua error/assertion occurred',
        ],
    }
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'persistence_pairs':8,'consumer_cases':6,'init':True}))

if __name__=='__main__':
    main()
