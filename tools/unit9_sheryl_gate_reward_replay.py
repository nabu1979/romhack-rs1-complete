#!/usr/bin/env python3
"""Run and verify Unit 9 Sheryl gate/reward bounded cases."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, tempfile

SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
CORE='15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57'
RUNNER='2a73052887a03dd111a19f6561c2828ca6f4ee16c94f1e85200e0429d3d6a743'

def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()

def q(s): return repr(str(s))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--sfc',type=Path,required=True)
    ap.add_argument('--state',type=Path,required=True)
    ap.add_argument('--core',type=Path,required=True)
    ap.add_argument('--runner',type=Path,required=True)
    ap.add_argument('--work',type=Path,required=True)
    args=ap.parse_args()
    tools=Path(__file__).resolve().parent

    ids={'sfc':digest(args.sfc),'state':digest(args.state),
         'core':digest(args.core),'runner':digest(args.runner)}
    assert ids=={'sfc':SFC,'state':STATE,'core':CORE,'runner':RUNNER},ids

    args.work.mkdir(parents=True,exist_ok=True)
    rom=args.work/'gate_fixture.sfc'; manifest=args.work/'gate_fixture.json'
    subprocess.run([
        'python3',str(tools/'unit9_sheryl_gate_reward_fixture.py'),
        '--sfc',str(args.sfc),'--output',str(rom),'--manifest',str(manifest)
    ],check=True)
    m=json.loads(manifest.read_text())
    L=m['labels']; gate=L['gate']; reward=L['reward']
    sg=(0x30<<16)|L['stop_gate']; sr=(0x30<<16)|L['stop_reward']

    cases=[
      dict(name='inventory',mode='gate',layout='inventory',stage=0,entry=gate,stop=sg),
      dict(name='equipment',mode='gate',layout='equipment',stage=0,entry=gate,stop=sg),
      dict(name='mix',mode='gate',layout='mix',stage=0,entry=gate,stop=sg),
      dict(name='full62',mode='gate',layout='full62',stage=0,entry=gate,stop=sg),
    ]
    for missing in (0x26,0xe0,0xe1,0xe2,0xe3,0xe6,0xe9):
        cases.append(dict(name=f'missing_{missing:02X}',mode='gate',
                          layout='missing',missing=missing,stage=0,entry=gate,stop=sg))
    cases += [
      dict(name='revisit_stage1',mode='gate',layout='missing',missing=0x26,stage=1,entry=gate,stop=sg),
      dict(name='reward_free',mode='reward',layout='free',stage=0,entry=reward,stop=sr),
      dict(name='reward_full62',mode='reward',layout='full62',stage=0,entry=reward,stop=sr),
      dict(name='reward_stage1',mode='reward',layout='free',stage=1,entry=reward,stop=sr),
    ]

    def lv(v):
        if isinstance(v,str):return repr(v)
        return str(v)
    body=[]
    for c in cases: body.append('{'+','.join(f'{k}={lv(v)}' for k,v in c.items())+'}')
    job=args.work/'job.lua'; result=args.work/'result.tsv'
    job.write_text(
      "return {state="+q(args.state)+",output="+q(result)+
      f",stop_gate={sg},stop_reward={sr},cases={{"+','.join(body)+"}}}\n")

    env=os.environ.copy();env['LD_LIBRARY_PATH']=str(args.core.parent)
    env['RS1_UNIT9_JOB']=str(job)
    p=subprocess.run([str(args.runner),str(rom),
                      str(tools/'unit9_sheryl_gate_reward_probe.lua'),'15'],
                     env=env,capture_output=True,text=True,timeout=120)
    (args.work/'runner.log').write_text(p.stdout+p.stderr)
    assert p.returncode==0,p.returncode

    rows={}
    for line in result.read_text().splitlines():
        fs=line.split('\t'); row={}
        for x in fs[1:]:
            k,v=x.split('=',1);row[k]=v
        rows[fs[0]]=row

    for name in ('inventory','equipment','mix'):
        assert rows[name]['a']=='01'
        assert rows[name]['dp2a']=='A6' and rows[name]['dp2b']=='5D'
    assert rows['full62']['a']=='00'
    for sid in ('26','E0','E1','E2','E3','E6','E9'):
        assert rows['missing_'+sid]['a']=='00'
    assert rows['revisit_stage1']['a']=='02'
    assert rows['reward_free']['a']=='01'
    assert rows['reward_free']['flagbyte']=='1D'
    assert rows['reward_free']['e4']=='4:01'
    assert rows['reward_full62']['a']=='00' and rows['reward_full62']['flagbyte']=='0D'
    assert rows['reward_stage1']['a']=='00' and rows['reward_stage1']['flagbyte']=='1D'
    assert rows['full62']['slot62']=='FFFF' and rows['full62']['slot63']=='FFFF'

    report={
      'status':'PASS Unit 9 bounded Sheryl gate/reward semantics',
      'inputs':ids,
      'fixture':m,
      'stones':['26','E0','E1','E2','E3','E6','E9'],
      'diamond':'E4',
      'original_search_contract':{
        'cpu':'00:B450',
        'party_count':'$119D',
        'equipment_records_per_character':15,
        'equipment_base':'$0045 + character_index*$80',
        'common_inventory_base':'$101D',
        'common_inventory_records':62,
      },
      'results':rows,
      'boundary':'storage/inventory semantics only; dialogue choice, battle wiring and full event integration remain open'
    }
    (args.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'status':report['status'],'cases':len(rows)}))

if __name__=='__main__':
    main()
