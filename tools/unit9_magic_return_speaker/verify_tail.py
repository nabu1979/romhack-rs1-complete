#!/usr/bin/env python3
"""Verify saved later-actor component artifacts without launching the emulator.

The exported JSON contains identities, counters and reviewed claims, never raw
ROM, savestate, audio buffers or private input paths. All inputs are explicit.
"""
from pathlib import Path
import argparse,json
from tail_fixture import build,sha,need,BASE,WSC
from offline_tail import check
from capture_seam import syntax,PINS

def read(p):return json.loads(p.read_text())
def identity(p):return dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes()))
def word(b,a):return int.from_bytes(b[a:a+2],'little')
def main():
 p=argparse.ArgumentParser()
 for n in ['evidence','base','wsc','legacy_state','legacy_ram','destination_reference','core','runner','output']:
  p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();root=a.evidence;here=Path(__file__).parent
 base=a.base.read_bytes();wsc=a.wsc.read_bytes();need(sha(base)==BASE and sha(wsc)==WSC,'ROM identities')
 for n,key in [('legacy_state','state'),('legacy_ram','reference_ram'),('core','core'),('runner','runner')]:
  need(sha(getattr(a,n).read_bytes())==PINS[key],n+' identity')
 dest=a.destination_reference.read_bytes();need(sha(dest)=='fc7a820b4ce39cdc7d594812c009952ba6de5803cdf19bbf9cd9693a5dc03916','destination reference')
 seam=root/'seam';sr=read(seam/'result.json');si=read(seam/'identity.json')
 need(sr['result']=='PASS_POST_NINE_UNFETCHED_TAIL_SEAM' and sr['frames']==516 and sr['pumps']==480 and sr['grant_writes']==18 and sr['SPC_acceptances']==9,'seam result')
 need(si['exit_code']==0 and si['diagnostics']==0 and si['frame_cap']==524 and si['ROM_edits']==0 and si['setup_game_writes']==0,'seam process')
 ram=(seam/'final.ram').read_bytes();need(sha(ram)=='87c7ebf628c307789d1a6e36e119e3366876a04a5fca9d5719990f71e6b80d22','seam RAM')
 need(sha((seam/'final.mss').read_bytes())=='3efc62704d3a2dcc524086e4b19d39128888966af8114c8ca4744478fc781059','seam state')
 need(word(ram,0x129c)==0xca41 and word(ram,0x129f)==0xca83 and ram[0x129e]==0x22,'unfetched old bounds')
 cpu=dict(line.split('\t',1)for line in(seam/'final.state.tsv').read_text().splitlines())
 for k,v in {'cpu.k':0,'cpu.pc':0xa0a5,'cpu.sp':0x1f0d,'cpu.d':0x1200,'cpu.dbr':0}.items():need(int(cpu[k])==v,'seam '+k)
 built,m=build(base,wsc);offline=check(base,wsc,ram)
 need(offline==read(root/'offline-check-run2.json')==read(root/'offline-check-run2.optimized.json'),'saved normal/optimized offline checks')
 for n in ['observe_tail.lua','capture.lua']:need((here/n).read_bytes()==(root/'run2'/n).read_bytes(),'current executed '+n)
 helper=(here/'capture.lua').read_text();obs=(here/'observe_tail.lua').read_text()
 need(helper.count('emu.createSavestate()')==1 and 'emu.createSavestate' not in obs and "assert(depth>0,'SNES exec capture only')" in obs,'shared exec-only capture protocol')
 reports={};artifacts={}
 for name in ['seam','run1','run2']:
  d=root/name;i=read(d/'identity.json');r=read(d/'result.json')
  need(i['exit_code']==0 and i['diagnostics']==0 and i['runner_seconds']==80 and i['process_seconds']==90,name+' process/cap')
  need('Uninitialized memory read' not in(d/'runner.log').read_text(),name+' diagnostics')
  for file,key in [('observe.lua' if name=='seam' else 'observe_tail.lua','observer'),('capture.lua','helper'),('job.lua','job')]:
   need(identity(d/file)==i['inputs'][key],name+' '+key);syntax(d/file)
  files=['result.json','identity.json','trace.tsv','final.ram','final.mss','final.png','final.oam','final.state.tsv']
  if name!='seam':
   files+=['build.json','probe.sfc','actor_ready.png','actor06.oam','later_dialogue.png','visual-review.json']
   need(identity(d/'probe.sfc')==i['inputs']['rom'],name+' executed ROM')
   for key,path in [('base',a.base),('wsc',a.wsc),('state',seam/'final.mss'),('reference_ram',seam/'final.ram'),('destination_reference',a.destination_reference),('core',a.core),('runner',a.runner)]:need(identity(path)==i['inputs'][key],name+' input '+key)
   for k,v in {'frames':436,'actor_updates':13,'sweeps':13,'nmi':13,'rti':13,'native47':12,'native4a':1,'outward_calls':1,'player_coordinate_writes':1,'new86_requests':0,'record_loads':1,'oam_clears':1,'motion_initializations':1,'destination_draws':19,'map':21,'hero':0x4e42,'B8B9':0x3d,'scope':0,'setup_game_writes':0}.items():need(r[k]==v,name+' '+k)
   need(r['result']=='PASS_ACTOR06_TEXT_STEP_EXIT_VISUAL_REVIEW_PENDING' and i['total_frame_cap']==768,name+' functional acceptance')
   final=(d/'final.ram').read_bytes();need(len(final)==0x20000 and final[0x101d:0x1099]==ram[0x101d:0x1099],'inventory preserved')
   for address,count in [(0x1133,2),(0x1444,1),(0x1463,1),(0x1488,2),(0x1702,2),(0x1706,2)]:need(final[address:address+count]==dest[address:address+count],'native destination fields')
   v=read(d/'visual-review.json');need(v['image_sha256']==sha((d/'later_dialogue.png').read_bytes()),'reviewed image identity')
   need(v['result']==('FAIL_VISUAL_SPEAKER_TARGET' if name=='run1' else 'PASS_WEST_SPEAKER_TARGET_AND_READABLE_TEXT'),'visual result retained')
   reports[name]=dict(functional=r,visual=v,process_exit=i['exit_code'],diagnostics=i['diagnostics'])
  artifacts[name]={f:identity(d/f)for f in files}
 need((root/'run2/probe.sfc').read_bytes()==built,'exact rebuilt corrected ROM')
 trace=(root/'run2/trace.tsv').read_text();tags=['RESTORED_COMPATIBLE_POST_NINE_SEAM','CPU_TRANSITION_FROM_UNFETCHED_SEAM','ACTOR06_NATIVE_RECORD_READY','ACTOR06_VISIBLE_LEFT_FACING','NATIVE30_B8_APPLIED','LATER_DIALOGUE_TIMED_HOLD','LATER_DIALOGUE_IMAGE','NATIVE_FINAL_OUTWARD_STEP','OUTWARD_FINISHED_BEFORE0072','PASS_ACTOR06_TEXT_STEP_EXIT_VISUAL_REVIEW_PENDING']
 positions=[trace.index(t)for t in tags];need(positions==sorted(positions) and 'FAIL_' not in trace,'phase order')
 result=dict(status='PASS_WEST_LATER_ACTOR06_COMPONENT_WITH_RETAINED_RUN1_VISUAL_FAILURE',input_lineage='Artificial historical B8=2/empty-inventory legacy boat-contact entry; unchanged nine-run3 candidate acquired a real post-grant CA41 seam. Tail uses guarded CPU-side slot transition from that seam, with zero observer game writes.',seam=dict(result=sr['result'],frames=516,nine_updates=480,grant_writes=18,accepted86=9,frame_cap=524),runs=reports,offline=offline,source_facts=read(root/'source-facts.json'),artifacts=artifacts,inputs={n:identity(getattr(a,n))for n in ['base','wsc','legacy_state','legacy_ram','destination_reference','core','runner']},tools={f.name:identity(f)for f in sorted(here.iterdir())if f.suffix in ['.py','.lua']},limits=['West-side component only; no own-ROM full story/prefix proof and no east runtime.','Exact WSC pointer pixels, audio waveform and complete device-state identity are not claimed.','Separate EF/flash and blue particles remain intentionally unadopted.','No new common hook/persistent RAM, stable adoption, Unit7/refusal/B8 change, or Unit10 work.'])
 a.output.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':result['status'],'sha256':sha(a.output.read_bytes())}))
if __name__=='__main__':main()
