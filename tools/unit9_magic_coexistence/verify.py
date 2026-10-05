#!/usr/bin/env python3
"""Saved coexistence evidence; exact reproducibility and inherited semantic AC."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
import integrate
from fixture import need,sha
import check as accepted

def read(p):return json.loads(p.read_text())
def main():
 p=argparse.ArgumentParser()
 for k in ['stable','original','base','wsc','work','acceptance_reference','return_reference','output']:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 a=p.parse_args();s,o,b,w=(getattr(a,k).read_bytes()for k in ['stable','original','base','wsc']);rom,m=integrate.build(s,o,b,w);need(sha(rom)=='2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802','exact candidate')
 d=a.work/'acceptance';r=a.work/'return'
 accepted.build=lambda stable,original,side:integrate.build(stable,original,b,w)
 av=accepted.validate(s,o,w,d)
 comparisons={}
 for f in ['wake_entry.png','speech.png','formation.png','all_hidden.png','final.png']:
  same=(d/f).read_bytes()==(a.acceptance_reference/f).read_bytes();comparisons['acceptance/'+f]=same;need(same,'acceptance visual unchanged '+f)
 need((r/'probe.sfc').read_bytes()==rom,'same candidate return')
 ri=read(r/'identity.json');n=read(r/'prefix-result.json');t=read(r/'result.json')
 need(ri['exit_code']==ri['diagnostic_count']==0 and ri['runner_seconds']==180 and ri['process_seconds']==190,'return process')
 for key,expected in ri['executed_files'].items():need(sha((r/key).read_bytes())==expected,'executed return '+key)
 log=(r/'runner.log').read_text();need(not any(x in log for x in ['Uninitialized memory read','LuaException','stack traceback','Script failed','assertion failed','DELEGATION_']),'return diagnostics')
 need(n==read(a.return_reference/'prefix-result.json')and t==read(a.return_reference/'result.json'),'all inherited return semantic counters unchanged')
 need(n['frames']==516 and n['pumps']==480 and n['sound_requests']==9 and n['SPC_acceptances']==9 and n['grant_writes']==18 and t['total_frames']==952 and t['actor_updates']==13 and t['continuous'],'continuous return finite counters')
 for f in ['actor_ready.png','later_dialogue.png','final.png','final.oam']:
  same=(r/f).read_bytes()==(a.return_reference/f).read_bytes();comparisons['return/'+f]=same;need(same,'return visual/OAM unchanged '+f)
 # Compare all128KiB; no stack or gameplay exemption.
 rr=(r/'final.ram').read_bytes();ref=(a.return_reference/'final.ram').read_bytes();diff=[i for i,(x,y)in enumerate(zip(rr,ref))if x!=y];need(not diff,'exact final128KiB WRAM unchanged')
 delegation=(r/'delegation.tsv').read_text().splitlines();need(len(delegation)>0 and all(x.split('\t')[0]=='1F0D'for x in delegation),'actual acceptance miss restores caller frame')
 artifacts={}
 for side,dd in [('acceptance',d),('return',r)]:
  artifacts[side]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in dd.iterdir()if f.is_file()and f.suffix not in ['.sfc']}
 result=dict(status='PASS_BOUNDED_MAGIC_SCENE_COEXISTENCE',rom_sha256=sha(rom),acceptance=av,return_prefix=n,return_tail=t,return_dead_stack_residual_offsets=diff,identical_images_and_oam=comparisons,delegation=dict(count=len(delegation),restored_SP='1F0D',checks=['A','X','Y','P','D','DB','SP','emulationMode','caller live stack exact','event slot six bytes exact'],cursors=[x.split('\t')[1]for x in delegation]),build=m,artifacts=artifacts,source_hashes={f.name:sha(f.read_bytes())for f in Path(__file__).parent.iterdir()if f.suffix in ['.py','.lua']},limits=['Separate acceptance and west-return executions on the same candidate, not one natural-story traversal.','Acceptance uses established130 WRAM setup writes plus native Y/B graphics refresh.','Return uses historical artificial B8=2/B9=D empty-bag NPC_CALL input; one initial state load, no intermediate reload or game writes.','No ordinary mapload art proof, east runtime, interruption/revisit/refusal, stable adoption, Unit9 whole PASS or Unit10 production.'])
 a.output.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n');print(json.dumps({'status':result['status'],'sha256':sha(a.output.read_bytes()),'return_dead_stack':diff,'delegation_checks':len(delegation)}))
if __name__=='__main__':main()
