#!/usr/bin/env python3
"""Reproduce/verify reset-to-native-LOAD abandonment and fresh reentry.

The three source states are pinned, naturally generated fixtures retained in
the private evidence package with their native-input preparation provenance.
No production ROM change is made. Seed SAVE is an isolated direct-routine
fixture; the tested LOAD always uses actual title/file/Yes input.
"""
from pathlib import Path
import argparse,hashlib,json,os,subprocess
from unit9_diamond_definition_fixture import build
from unit9_sheryl_gate_reward_fixture import build_code
from unit9_sheryl_choice_replay import rows,CORE
from unit9_sheryl_choice_fixture import POC_SHA,WSC_SHA
from unit9_sheryl_reward_connection_replay import lua

BASE='cd13bc82d01778a4798d49b728c57018c0e1cb2e'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
FIELD='7da74716332503e8b1829dcd06ef853edbccb91a130c4b78526f54065bb2bc37'
CHOICE='19c978212600e54e4c42990cd392385a17fd9733f753a0bab659b02e7ab18373'
BATTLE='be90b8227582318da075596e15c616469d9050c02f30484be484a5b6a070756d'
DIAMOND='597817401c5f76bab4ed373c1068d7d4b4b96cf29c4c35e97120f31dfc34ec6e'
STONES=(0x26,0xE0,0xE1,0xE2,0xE3,0xE6,0xE9)
CASES=[('choice',0),('battle',0),('battle',1),('battle',2),('battle',3)]
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inventory(stage):
 inv=[255]*128
 for i,sid in enumerate((*STONES,*((0xE4,)if stage else ()))):inv[i*2:i*2+2]=[sid,1]
 return bytes(inv)
def main():
 ap=argparse.ArgumentParser()
 for n in ('poc','sfc','wsc','field','choice','battle','core','runner','work'):ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--resume',action='store_true');ap.add_argument('--verify-only',action='store_true')
 ap.add_argument('--cases',help='Development subset such as choice0,battle0; never full PASS')
 a=ap.parse_args();a.work=a.work.resolve();tool=Path(__file__).resolve().parent
 saved_report=json.loads((a.work/'report.json').read_text())if a.verify_only else None
 assert a.work.is_dir() if a.resume or a.verify_only else not a.work.exists()
 ids={k:dict(bytes=getattr(a,k).stat().st_size,sha256=digest(getattr(a,k)))for k in ('poc','sfc','wsc','field','choice','battle','core','runner')}
 for k,h in [('poc',POC_SHA),('sfc',SFC),('wsc',WSC_SHA),('field',FIELD),('choice',CHOICE),('battle',BATTLE),('core',CORE)]:assert ids[k]['sha256']==h,k
 rom,m=build(a.poc.read_bytes(),a.wsc.read_bytes());r2,m2=build(a.poc.read_bytes(),a.wsc.read_bytes())
 assert rom==r2 and m==m2 and hashlib.sha256(rom).hexdigest()==DIAMOND
 if not(a.resume or a.verify_only):a.work.mkdir(parents=True)
 rp=a.work/'diamond.sfc'
 if a.resume or a.verify_only:assert rp.read_bytes()==rom and json.loads((a.work/'build.json').read_text())==m
 else:rp.write_bytes(rom);(a.work/'build.json').write_text(json.dumps(m,indent=2)+'\n')
 _,labels=build_code(org=0xBE00,callable_gate=True);storage=0x210000+labels['reward']
 def run(name,rom,observer,cfg):
  d=a.work/name;cfg=dict(output=str(d),**cfg);obs=tool/observer
  job='return '+lua(cfg)+'\n'
  expected=dict(exit_code=0,observer_sha256=digest(obs),runner_sha256=ids['runner']['sha256'],core_sha256=ids['core']['sha256'],rom_sha256=digest(rom),job_sha256=hashlib.sha256(job.encode()).hexdigest(),state_sha256=digest(cfg['state']))
  if 'sram'in cfg:expected['sram_sha256']=digest(cfg['sram'])
  if a.verify_only or a.resume and d.exists():
   assert (d/'job.lua').read_text()==job and json.loads((d/'execution.json').read_text())==expected,name
  else:
   d.mkdir();(d/'job.lua').write_text(job);(d/'home').mkdir()
   env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT9_NATIVE_LOAD_JOB=str(d/'job.lua'))
   p=subprocess.run([str(a.runner.resolve()),str(Path(rom).resolve()),str(obs),'55'],env=env,capture_output=True,text=True,timeout=65)
   (d/'runner.log').write_text(p.stdout+p.stderr)
   (d/'execution.json').write_text(json.dumps(expected|dict(exit_code=p.returncode),indent=2)+'\n');assert p.returncode==0,(name,p.returncode)
  log=(d/'runner.log').read_text()
  assert not any(s in log for s in ('stack traceback','must be called','LuaException','Script failed','assertion failed')),(name,log[-1000:])
  return d
 common=run('environment_save',rp,'unit9_native_load_environment_probe.lua',dict(state=str(a.field.resolve()),mode='save'))
 reload=run('environment_reload',rp,'unit9_native_load_environment_probe.lua',dict(state=str(common/'final.mss'),mode='reload',expected=str(common/'expected.txt')))
 ct=(common/'trace.tsv').read_text();assert 'PASS_STOP'in ct and 'RELOAD_MATCH_PASS_STOP'in(reload/'trace.tsv').read_text()
 receives={int(l.split('\t')[0]):dict(x.split('=',1)for x in l.split('\t')[1:])for l in ct.splitlines()if '\t'in l}
 for f in (3,4,5):assert receives[f]['joy']=='0100'and receives[f]['dp'].startswith('0001')
 for f in (9,10,11):assert receives[f]['joy']=='0080'and receives[f]['dp'].startswith('8000')
 for f in (6,7,8,12,13,14):assert receives[f]['joy']=='0000'and receives[f]['dp'].startswith('0000')
 print('COMMON_ENVIRONMENT_PASS',flush=True)
 chosen=a.cases.split(',')if a.cases else [f'{kind}{stage}'for kind,stage in CASES]
 assert len(set(chosen))==len(chosen)and set(chosen)<={f'{k}{s}'for k,s in CASES}
 seeds={};results={};comparisons={};reentries={}
 for kind,stage in CASES:
  name=f'{kind}{stage}'
  if name not in chosen:continue
  if stage not in seeds:
   seed=run(f'save_stage{stage}',a.sfc,'unit9_native_load_seed_probe.lua',dict(state=str(a.field.resolve()),stage=stage,inventory=list(inventory(stage))))
   b=(seed/'saved.sram').read_bytes();assert len(b)==8192 and b[0x8f9]==stage*16+13 and b[0x9fe:0xa00]==b'\xcd\xcd'
   assert sum(int.from_bytes(b[i:i+2],'little')for i in range(0,0x9fc,2))&65535==int.from_bytes(b[0x9fc:0x9fe],'little')
   seeds[stage]=seed
  seed=seeds[stage];source=getattr(a,kind).resolve();bykind={}
  for variant,rompath in [('target',rp),('original',a.sfc)]:
   d=run(name+'_'+variant,rompath,'unit9_native_load_probe.lua',dict(state=str(source),sram=str(seed/'saved.sram'),storage=storage))
   rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text());by={x['tag']:x for x in rs}
   assert r['result']=='NATIVE_LOAD_FIELD_RETURN'and r['loads']==4 and r['inputs']>0
   assert r['awards']==r['stores']==r['newroots']==r['depth']==r['mode']==0 and r['scope']=='0000'
   assert by['RESTORED']['scope']==('5A01'if kind=='choice'else'5A05')and by['RESTORED']['B8B9']=='0D'
   if kind=='battle':
    assert by['RESTORED']['context'][8:14]=='A50109'and by['RESTORED']['legacy']=='5A'
    br=(d/'before_reset.ram').read_bytes()
    assert int.from_bytes(br[0x1700e:0x17010],'little')==int.from_bytes(br[0x17010:0x17012],'little')==40000
   assert by['CONSOLE_RESET_REQUEST']['frame']==10 and r['reset_clear_entries']==2
   for i in (1,2):
    reset=(d/f'reset_exit_{i}.ram').read_bytes();assert reset[0x1ff00:0x1ff42]==bytes(66)
   entries=[x for x in rs if x['tag']=='NATIVE_LOAD_ENTRY'];assert [int(x['a'],16)&255 for x in entries]==[0,1,2,0]
   assert [int(x['a'],16)for x in entries[:3]]==[0,1,2]and int(entries[3]['a'],16)==0x0e00
   ret=by['LOAD_4_RETURN'];assert ret['pc']=='00:C8B4'and ret['a']=='FFFF'and ret['B8B9']==f'{stage*16+13:02X}'
   assert not any(x['tag']in('AWARD_ENTRY','STORE_ENTRY','SHERYL_WRAPPER','BATTLE_ENTRY')for x in rs)
   clears=[x for x in rs if x['tag']=='PATCH_LOAD_CLEARED']
   assert len(clears)==(4 if variant=='target'else 0)
   for ent,clear in zip(entries,clears):assert all(ent[k]==clear[k]for k in ('a','x','y','p','d','db','sp'))
   final=(d/'final.ram').read_bytes();lr=(d/'load_4_return.ram').read_bytes();se=(seed/'saved.ram').read_bytes()
   for data in (lr,final):
    assert data[0x10f9]==stage*16+13 and data[0x101d:0x109d]==inventory(stage)and data[0x45:0x63]==se[0x45:0x63]
    assert data[0x1ff00:0x1ff42]==bytes(66)
   assert final[0x129b]==final[0x1684]==0 and final[0x100b:0x100d]==se[0x100b:0x100d]
   assert (d/'final.sram').read_bytes()==(seed/'saved.sram').read_bytes()
   legacy=[l.split('\t')for l in(d/'legacy.tsv').read_text().splitlines()]
   reads=[l for l in legacy if l[1]=='read']
   assert len(reads)==68 and all(l[4]=='00:81B0'and l[3]=='00'for l in reads),(name,variant,reads)
   extras=[l for l in legacy if l[1]=='write'and l[4]!='00:81B0']
   assert len(extras)==(4 if variant=='target'else 0)and all(l[2]=='7FFF41'and l[3]=='00'and l[4]=='21:B818'for l in extras)
   bykind[variant]=(d,rs,r)
   results[name+'_'+variant]=dict(runtime=r,actual_load_return=ret,inventory_and_progress_restored=True,sram_unchanged=True,legacy_nonreset_reads=0,native_reset_zero_reads=len(reads),legacy_accesses=len(legacy),legacy_write_pcs=sorted(set(l[4]for l in legacy if l[1]=='write')),uninitialized_diagnostics=(d/'runner.log').read_text().count('Uninitialized memory read'),native_patch_clear_calls=sum(x['tag']=='PATCH_LOAD_CLEARED'for x in rs))
   print(name,variant,'NATIVE_LOAD_PASS',r['frames'],flush=True)
  td,tr,_=bykind['target'];od,orr,_=bykind['original']
  fields=('pc','a','x','y','p','d','db','sp')
  control={}
  for index in (1,4):
   tag=f'LOAD_{index}_RETURN';t=next(x for x in tr if x['tag']==tag);o=next(x for x in orr if x['tag']==tag)
   assert all(t[k]==o[k]for k in fields),(name,tag,t,o)
   tb=(td/f'load_{index}_return.ram').read_bytes();ob=(od/f'load_{index}_return.ram').read_bytes()
   diff=[i for i,(x,y)in enumerate(zip(tb,ob))if x!=y]
   sp=int(t['sp'],16)
   assert all(0x1e00<=i<=sp for i in diff),(name,tag,diff[:30])
   assert tb[sp+1:0x2000]==ob[sp+1:0x2000]
   control[str(index)]=dict(cpu_equal=True,live_stack_equal=True,other_wram_equal=True,used_stack_differences=[dict(address=f'7E:{i:04X}',target=tb[i],original=ob[i])for i in diff])
  comparisons[name]=control
  if kind=='battle':
   d=run(f'reentry_stage{stage}',rp,'unit9_native_load_reentry_probe.lua',dict(state=str(td/'final.mss'),stage=stage,storage=storage))
   rs=rows(d/'trace.tsv');r=json.loads((d/'result.json').read_text())
   assert r['result']=='FRESH_CONVERSATION_END'and r['wrappers']==1 and r['battles']==r['stores']==0
   assert r['flagbyte']==stage*16+13 and r['scope']=='0000'and r['depth']==r['mode']==0
   assert next(x for x in rs if x['tag']=='NEW_WRAPPER')['scope']=='0000'
   assert any(x['tag']=='NEW_ROOT_'+('22:BA'if stage==0 else'22:BC')for x in rs)
   if stage==0:
    assert r['branches']==r['awards']==1 and next(x for x in rs if x['tag']=='CHOICE_BRANCH')['choice']=='01'
    ae=next(x for x in rs if x['tag']=='AWARD_ENTRY');ar=next(x for x in rs if x['tag']=='AWARD_RETURN')
    assert ae['scope']=='5A01'and ar['scope']=='5A01'and int(ar['a'],16)&255==0
   else:assert r['branches']==r['awards']==0
   setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
   assert setup[0x101d:0x109d]==final[0x101d:0x109d]==inventory(stage)and setup[0x10f9]==final[0x10f9]==stage*16+13
   assert final[0x1ff00:0x1ff12]==bytes(18)
   reentries[str(stage)]=dict(runtime=r,fresh_wrapper=True,loaded_progress_used=True,no_duplicate_reward=True,root='22:BA'if stage==0 else'22:BC')
   print('reentry',stage,'FRESH_CONVERSATION_PASS',flush=True)
 private={str(p.relative_to(a.work)):dict(bytes=p.stat().st_size,sha256=digest(p))for p in sorted(a.work.rglob('*'))if p.is_file()and'home'not in p.relative_to(a.work).parts and p.suffix!='.sfc'and p.name!='report.json'}
 report=dict(status='PASS bounded actual native reset-to-LOAD abandonment'if not a.cases else'DEVELOPMENT SUBSET; not full PASS',base_commit=BASE,inputs=ids,build=m,reproducible_builds=2,common_environment_pass=True,cases=results,original_comparisons=comparisons,fresh_reentries=reentries,private_files=private,tools={p.name:digest(p)for p in sorted(tool.glob('unit9_native_load*'))if p.is_file()},limitations=['Console reset uses emu.reset, not a demonstrated in-game soft-reset shortcut. Both reset clear and native title/file/Yes LOAD execute original CPU code.','Original reset clears the abandoned context before LOAD; this does not isolate LOAD-only clearing while an overlay caller survives.','SRAM input is generated by an isolated native SAVE routine fixture, not gameplay-menu SAVE. B8 and inventory setup are synthetic.','Source battle is native initialized, max/current enemy HP40000; no win, defeat or escape is forced or tested.','No production conversion, other interruptions, Magic Island or Song30 routing; Unit9 remains in progress.'])
 if a.verify_only:assert saved_report==report,'Recorded report or private payload identity mismatch'
 else:(a.work/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(report['status'],flush=True)
if __name__=='__main__':main()
