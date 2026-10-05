#!/usr/bin/env python3
"""One exact native A-to-delegate sample on each pinned ROM. No ROM builder."""
import argparse,hashlib,json,os,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=None
SOURCE=None
PATHS={}
PINS={'parent':'dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c','current':'4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0','state':'fe70b691352eaa6a8b4f662caddf0d198b9603f8df40c66efebb54fd3a9849b1','ram':'d1360aaad61d429f61d3b99154f9580fc43b82373c6a466a67d4cf171df22b93','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','capture':'450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'}
RESTORE=dict(k=0,pc=0xbada,a=0x117,x=0,y=0x20,ps=0x21,d=0x1200,dbr=0,sp=0x1f00)
LIMITS=dict(frames=40,runner_seconds=25,process_seconds=30)
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(b):return dict(sha256=sha(b),bytes=len(b))
def lua(v):
 if isinstance(v,dict):return '{'+','.join('['+lua(k)+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return '{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 return str(v)
def preflight():
 b={k:p.read_bytes()for k,p in PATHS.items()}
 for k,h in PINS.items():need(sha(b[k])==h,'identity '+k)
 source=json.loads((SOURCE/'preflight.json').read_text());runtime=json.loads((SOURCE/'runtime.json').read_text());need(source['inputs']['parent']['sha256']==PINS['parent']and source['setup_writes']==[],'source parent-ROM lineage')
 for key in ['state','ram']:need(runtime['artifacts'][PATHS[key].name]==ident(b[key]),'source capture identity')
 lines=(SOURCE/'boundaries.tsv').read_text().splitlines();wait=next(x for x in lines if x.startswith('CHOICE_WAIT\t'));pre=lines[:lines.index(wait)+1]
 need('frame=285\t' in wait and 'pc=00BADA\t' in wait and 'chain=0\t' in wait and 'scope=5A01\t'in wait,'authentic pre-failure choice boundary')
 need(not any(x.startswith('PRIVATE_ENTRY\t')for x in pre),'changed private dispatch not executed in prefix')
 need(b['ram'][0x1f01:0x1f20]==bytes.fromhex('54b900002000cbbab7b9af9f479369b021d9c001001801c8be0018014c8101'),'actual native caller stack')
 need(b['ram'][0x129b:0x12a1]==bytes.fromhex('0049ba2253ba')and b['ram'][0x1634:0x1638]==bytes.fromhex('00000240'),'exact pending native choice')
 spans=[(0x3ad0,0x3c00),(0x3427,0x3450),(0x20a5,0x2410),(0x113a00,0x113a53),(0x10b000,0x10dd00),(0x10dd00,0x10e000),(0x10e800,0x10e920)]
 for a,z in spans:need(b['parent'][a:z]==b['current'][a:z],'saved execution closure '+hex(a))
 need(b['current'][0x113a4a:0x113a53]==bytes.fromhex('1900ff040310151115'),'source table and end')
 receipt=dict(inputs={k:ident(v)for k,v in b.items()},source_ROM=PINS['parent'],execution_ROM_swap='The same authentic parent-generated native choice state is restored on parent and current; saved CPU/caller/VM code closure is byte-identical. Changed private23 bridge/gate/layout/template regions have not executed in the captured prefix.',source_trace_line=wait,source_lineage='Historical mapAA native06CD warp plus seeded seven-stone possession; native walking/contact and first-page A prompts naturally reached this choice. Earlier terminal coverage FAIL remains FAIL; it does not invalidate the preceding capture.',unchanged_spans=[dict(offset=a,end=z,sha256=sha(b['current'][a:z]))for a,z in spans],setup_writes=[],restore_cpu=RESTORE,limits=LIMITS,observer=ident((HERE/'observe.lua').read_bytes()))
 return b,receipt
def check(d):
 p=json.loads((d/'preflight.json').read_text());r=json.loads((d/'result.json').read_text());rt=json.loads((d/'runtime.json').read_text());need(r['result']=='PASS_SHERYL_SHARED_BOUNDARY'and not(d/'failure.json').exists(),'boundary outcome')
 need(rt['exit_code']==0 and not rt['timeout']and rt['diagnostics']==0,'clean runtime');need(22<=r['frames']<40,'fixed boundary cap')
 for n,x in p['prepared_files'].items():need(ident((d/n).read_bytes())==x,'prepared identity '+n)
 for n,x in rt['artifacts'].items():need(ident((d/n).read_bytes())==x,'artifact identity '+n)
 need(sha((d/'setup.ram').read_bytes())==PINS['ram'],'unmodified exact restored RAM')
 rows=[]
 for line in (d/'boundaries.tsv').read_text().splitlines():
  t=line.split('\t');rows.append(dict(tag=t[0],**dict(x.split('=',1)for x in t[1:])))
 expected=['RESTORED_CHOICE','CHOICE_BRANCH','PRIVATE_ENTRY','BRIDGE_ENTRY','DELEGATE_DD00','DELEGATE_D200','DELEGATE_E800','DELEGATE_BC00','PASS_SHERYL_SHARED_BOUNDARY'];need([x['tag']for x in rows]==expected,'exact boundary sequence')
 for row in rows[3:]:need(all(row[k]==rows[2][k]for k in ['frame','a','x','y','p','d','db','sp','slot','scope','live']),'delegated ABI')
 need(rows[-1]['pc']=='21BC00'and rows[-1]['slot']=='004DBA2253BA'and rows[-1]['scope']=='5A01','stop before BC00 changes phase')
 a=(d/'chain_entry.ram').read_bytes();b=(d/'final.ram').read_bytes();sp=int(rows[2]['sp'],16);diff=[dict(address=f'7E:{i:04X}',before=x,after=y)for i,(x,y)in enumerate(zip(a,b))if x!=y];need(all(sp-6<=int(x['address'][3:],16)<=sp for x in diff),'only used stack within run')
 need(r['counts']['private_entries']==1 and r['counts']['choice_branches']==1 and r['counts']['chain_stack_writes']==28 and all(r['counts']['boundary_'+str(i)]==1 for i in range(1,6)),'exact one chain')
 return dict(status='PASS_SHERYL_SHARED_BOUNDARY',variant=p['variant'],frames=r['frames'],rows=rows,used_stack_differences=diff,diagnostics=0,observer_writes=0,battle_reward_entries=0,ROM_sha256=p['inputs'][p['variant']]['sha256'])
def compare(a,b):
 x,y=check(a),check(b);need(x['frames']==y['frames'],'paired frames');need((a/'inputs.tsv').read_bytes()==(b/'inputs.tsv').read_bytes(),'paired ordinary inputs')
 for ra,rb in zip(x['rows'],y['rows']):
  ra=dict(ra);rb=dict(rb)
  if ra['tag']=='BRIDGE_ENTRY':need(ra.pop('pc')=='23E100'and rb.pop('pc')=='23FDA0','only bridge PC relocation')
  need(ra==rb,'aligned boundary equality')
 diffs={}
 for name in ['setup','chain_entry','final']:
  aa=(a/(name+'.ram')).read_bytes();bb=(b/(name+'.ram')).read_bytes();sp=int(next(t['sp']for t in x['rows']if t['tag']=={'setup':'RESTORED_CHOICE','chain_entry':'PRIVATE_ENTRY','final':'PASS_SHERYL_SHARED_BOUNDARY'}[name]),16)
  diff=[dict(address=f'7E:{i:04X}',parent=v,current=w)for i,(v,w)in enumerate(zip(aa,bb))if v!=w];need(all(0x1e00<=int(t['address'][3:],16)<=sp for t in diff),'paired nonstack/caller RAM');diffs[name]=diff
 return dict(status='PASS_PAIRED_SHERYL_SHARED_BOUNDARY',frames=x['frames'],parent=x,current=y,all_boundary_frame_CPU_slot_live_stack_equal_except_bridge_PC=True,nonstack_RAM_equal=True,paired_used_stack_differences=diffs,inputs_equal=True,stopped_before_BC00_instruction=True,battle_reward_story_claim=False)
def main():
 p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','execute','compare']);p.add_argument('--variant',choices=['parent','current']);p.add_argument('--inputs',type=Path);p.add_argument('--source-run',type=Path);p.add_argument('--work',type=Path,required=True);a=p.parse_args()
 global ROOT,SOURCE,PATHS
 ROOT=a.work.resolve()
 if a.action!='compare':
  need(a.inputs is not None and a.source_run is not None,'explicit inputs and authentic source run');SOURCE=a.source_run.resolve();PATHS={k:Path(v).resolve()for k,v in json.loads(a.inputs.read_text()).items()};PATHS['capture']=HERE.parent/'capture.lua';need(set(PATHS)==set(PINS),'explicit input manifest keys')
 if a.action=='compare':
  r=compare(ROOT/'run/parent',ROOT/'run/current');(ROOT/'pair.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:r[k]for k in ['status','frames','paired_used_stack_differences']}));return
 need(a.variant is not None,'variant');b,pf=preflight();d=ROOT/'run'/a.variant
 cfg=dict(output=str(d),state=str(PATHS['state']),reference_ram=str(PATHS['ram']),capture_helper=str(d/'capture.lua'),variant=a.variant,restore_cpu=RESTORE,bridge_entry=0x23e100 if a.variant=='parent'else 0x23fda0,forbidden=[0x028000,0x21c200,0x21be56,0x21b600,0x21e000,0x23e300,0x23ea00,0x23d200,0x23f6e0,0x23fc00]+([0x23e100,0x23fe07]if a.variant=='current'else[0x23fda0]))
 files={'probe.sfc':b[a.variant],'capture.lua':b['capture'],'observe.lua':(HERE/'observe.lua').read_bytes(),'job.lua':('return '+lua(cfg)+'\n').encode()};pf.update(variant=a.variant,prepared_files={k:ident(v)for k,v in files.items()})
 if a.action=='prepare':
  d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir()
  for n,v in files.items():(d/n).write_bytes(v)
  for n in ['capture.lua','observe.lua','job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  (d/'preflight.json').write_text(json.dumps(pf,indent=2)+'\n');print('PREPARED_NOT_LAUNCHED '+a.variant);return
 need(json.loads((d/'preflight.json').read_text())==pf,'same preparation')
 for n,v in files.items():need((d/n).read_bytes()==v,'prepared file '+n)
 need(not(ROOT/'first-failure.json').exists(),'suite already stopped')
 if a.variant=='current':check(ROOT/'run/parent')
 with(d/'launch.once').open('x')as f:f.write('One launch,40 frames/25s/30s, no retry.\n')
 env=os.environ|dict(LD_LIBRARY_PATH=str(PATHS['core'].parent),RS1_MESEN_HOME=str(d/'home'),RS1_SHARED_BOUNDARY_JOB=str(d/'job.lua'))
 try:q=subprocess.run([str(PATHS['runner']),str(d/'probe.sfc'),str(d/'observe.lua'),'25'],env=env,capture_output=True,timeout=30);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 except OSError as e:out,err,code,timed=b'',str(e).encode(),127,False
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err);rt=dict(exit_code=code,timeout=timed,diagnostics=(out+err).count(b'Uninitialized memory read'),artifacts={p.name:ident(p.read_bytes())for p in d.iterdir()if p.is_file()and p.name not in ['probe.sfc','runtime.json']});(d/'runtime.json').write_text(json.dumps(rt,indent=2)+'\n')
 try:
  need(not any(x in out+err for x in [b'LuaException',b'Script failed',b'stack traceback']),'observer exception');checked=check(d);(d/'checked.json').write_text(json.dumps(checked,indent=2)+'\n');print(json.dumps({k:checked[k]for k in ['status','variant','frames','diagnostics','used_stack_differences']}))
 except Exception as e:(ROOT/'first-failure.json').write_text(json.dumps(dict(variant=a.variant,error=str(e)),indent=2)+'\n');raise
if __name__=='__main__':main()
