#!/usr/bin/env python3
"""Verify saved interaction evidence only. This tool never launches an emulator."""
import argparse,hashlib,json
from pathlib import Path
from run import PINS,need
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text())
def fields(b):
 count=b[0x119d]
 return dict(bag=b[0x101d:0x1099].hex(),equipment=[b[0x45+128*i:0x63+128*i].hex()for i in range(count)],party_count=count,B8B9=b[0x10f9],AAAB=b[0x10f2],flag3E3F=b[0x10bc],index10F5=b[0x10f5],counter1125=int.from_bytes(b[0x1125:0x1127],'little'),flags40to9F=b[0x10bd:0x10ed].hex())
def rows(p):
 lines=p.read_text().splitlines();keys=lines[0].split('\t');return[dict(zip(keys,l.split('\t')))for l in lines[1:]]
def check(d,reference):
 pre=read(d/'preflight.json');run=read(d/'runtime.json');res=read(d/'result.json')
 need(res['result']=='PASS_PREPARED_REVISIT_INTERACTION'and run['exit_code']==0 and not run['process_timeout'],'successful bounded terminal')
 need(not(d/'failure.json').exists(),'preserve and reject any failure artifact')
 for n,m in pre['prepared_files'].items():need(sha((d/n).read_bytes())==m['sha256'],'prepared identity '+n)
 for n,m in run['files'].items():need(sha((d/n).read_bytes())==m['sha256'],'saved runtime identity '+n)
 need(pre['inputs']['state']['sha256']==PINS['state']and pre['inputs']['ram']['sha256']==sha(reference),'input lineage')
 need(pre['limits']==dict(frame_cap=1200,runner_seconds=120,process_seconds=130,post_return_frames=60),'unchanged finite bounds')
 before=bytearray(reference);expected=pre['setup_writes']
 for address,old,new in expected:need(before[address]==old,'setup old value');before[address]=new
 setup=(d/'setup.ram').read_bytes();final=(d/'final.ram').read_bytes()
 need(setup==bytes(before),'full setup exactly reference plus declared writes')
 need(fields(setup)==fields(final),'bag/equipment/state/native progression invariants')
 need(res['setup_writes']==len(expected)and res['npc_calls']==res['npc_returns']==res['gate_entries']==1,'one native interaction')
 need(res['common15']==res['item_writes']==0,'no confiscation or reward')
 need(res['frames']-res['returned_frame']>=60 and res['frames']<=1200 and res['post_return_idle_hits']>0,'post-return native field60')
 need(final[0x180a:0x180c]==final[0x18f6:0x18f8]==final[0x1ff10:0x1ff12]==bytes(2),'no active request/scope')
 need(final[0x129b]==final[0x1684]==0 and int.from_bytes(final[0x15e0:0x15e2],'little')&0xfff==0xf9 and final[0x100b:0x100d]==bytes.fromhex('754a'),'native field domain')
 tr=rows(d/'trace.tsv');by={}
 for r in tr:by.setdefault(r['tag'],[]).append(r)
 need(len(by.get('MAGIC_GATE',[]))==1 and by['MAGIC_GATE'][0]['slot']=='1B:CF5D-CFD2','second choice exact source')
 need('RESOLVE_03F9'not in by and 'COMMON_15'not in by,'no wrong branch or common15')
 if pre['case']=='repeat_decline':
  need(expected==[]and res['waits']==2 and res['proposal_entries']==1 and res['fallback03FA']==0,'repeat refusal behavior')
  need('PROPOSAL_ENTRY'in by and 'RESOLVE_03FA'not in by,'proposal replaces03FA')
  need(final[0x1133:0x1135]==setup[0x1133:0x1135]==bytes.fromhex('7549'),'refusal keeps mage in this prepared field')
 else:
  need(expected==[[0x10f9,0x1d,0x3d],[0x102d,0xff,0xe8],[0x102e,0xff,1]],'only completed-state three writes')
  need(res['waits']==1 and res['proposal_entries']==0 and res['fallback03FA']==1,'completed fallback behavior')
  need(len(by.get('RESOLVE_03FA',[]))==1 and 'PROPOSAL_ENTRY'not in by,'exact native03FA')
 writes=rows(d/'writes.tsv')
 for w in writes:
  a=int(w['address'],16);need(not 0x101d<=a<0x1099 and not 0x45<=a<0x63,'no logged item writes')
  need(int(w['value'],16)==setup[a],'watched writes retain preinteraction value')
 artifacts={f.name:dict(sha256=sha(f.read_bytes()),bytes=f.stat().st_size)for f in sorted(d.iterdir())if f.is_file()and f.name not in ['job.lua','runtime.json','preflight.json']}
 return dict(case=pre['case'],result=res,diagnostics=run['diagnostics'],before=fields(setup),after=fields(final),mage_before=setup[0x1133:0x1135].hex(),mage_after=final[0x1133:0x1135].hex(),native_catchup=dict(index=2,counter=50,threshold=64,condition=False),source_spans=pre['source_spans'],choice=pre['source_choice'],setup_writes=expected,artifacts=artifacts,scope=pre['scope'],write_journal_limit='Selected WRAM callbacks only; this is not an all-mirror write audit.')
def main():
 p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--reference-ram',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 reference=a.reference_ram.read_bytes();need(sha(reference)==PINS['ram'],'reference RAM pin');m=check(a.run,reference)
 a.output.write_text(json.dumps(m,indent=2)+'\n');print(m['case'],m['result']['result'],'diagnostics',m['diagnostics'])
if __name__=='__main__':main()
