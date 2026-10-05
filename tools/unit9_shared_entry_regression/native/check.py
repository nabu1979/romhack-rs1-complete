#!/usr/bin/env python3
"""Fail-closed saved evidence checker; no emulator execution."""
import argparse,hashlib,json
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(path):
 out=[]
 for line in path.read_text().splitlines():
  parts=line.split('\t');out.append(dict(tag=parts[0],**dict(x.split('=',1)for x in parts[1:])))
 return out
def native_choice(branch):
 need(branch['pc']=='00B427'and branch['choice']=='00'and branch['slot']=='00B29E1B1E9F'and branch['scope']=='0000','exact native upper return branch')
def rejection_guard(entry,ret):
 need(entry['pc']=='21C200'and ret['pc']=='21BD04'and entry['scope']==ret['scope']=='5A01','exact rejected award guard')
 need(int(ret['a'],16)&255==0 and int(ret['sp'],16)==int(entry['sp'],16)+3,'guard A0/RTL')
 need(all(entry[k]==ret[k]for k in ['x','y','d','db']),'guard CPU retained')
 need(int(entry['p'],16)&0x7d==int(ret['p'],16)&0x7d,'guard P retained except NZ')
 need(entry['live'][6:]==ret['live'],'guard live caller stack')
def check(d):
 p=json.loads((d/'preflight.json').read_text());r=json.loads((d/'result.json').read_text());runtime=json.loads((d/'runtime.json').read_text());rs=rows(d/'boundaries.tsv')
 need(runtime['exit_code']==0 and not runtime['timeout']and runtime['uninitialized_reads']==0,'clean bounded runtime')
 need(r['result']=='PASS_BOUNDED_SHARED_ENTRY'and not(d/'failure.json').exists(),'saved outcome PASS')
 need(r['case']==p['case']and r['variant']==p['variant'],'case identity')
 need(r['frames']<=p['limits']['frame_cap']and r['frames']-r['return_frame']>=60,'frame bounds')
 need(p['setup_writes']==[]and(d/'setup_writes.tsv').read_text()=='address\tbefore\tafter\n','zero setup writes')
 need(sha((d/'probe.sfc').read_bytes())==p['inputs'][r['variant']]['sha256'],'ROM unchanged')
 for name,x in p['prepared_files'].items():need(sha((d/name).read_bytes())==x['sha256'],'prepared hash '+name)
 for name,x in runtime['artifacts'].items():need(sha((d/name).read_bytes())==x['sha256'],'runtime artifact '+name)
 n=r['counts']['chains'];need(n>0 and r['counts']['verified_chains']==n,'positive complete chains')
 chainrows=[x for x in rs if x['tag']in ['PRIVATE_ENTRY','BRIDGE_ENTRY','DELEGATE_DD00','DELEGATE_D200','DELEGATE_E800','DELEGATE_BC00']]
 need(len(chainrows)==n*6,'exact six rows per chain')
 for i in range(n):
  sub=chainrows[i*6:(i+1)*6];need([x['tag']for x in sub]==['PRIVATE_ENTRY','BRIDGE_ENTRY','DELEGATE_DD00','DELEGATE_D200','DELEGATE_E800','DELEGATE_BC00'],'ordered delegation')
  for x in sub[1:]:need(all(x[k]==sub[0][k]for k in ['frame','chain','a','x','y','p','d','db','sp','slot','scope','live']),'boundary ABI preserved')
 for name in ['setup','npc_call','chain_entry','chain_exit','npc_return','final']:
  need(all((d/(name+'.'+ext)).is_file()for ext in ['ram','png','mss']),'required capture '+name)
  need(len((d/(name+'.ram')).read_bytes())==0x20000,'full capture RAM')
 setup=(d/'setup.ram').read_bytes();end=(d/'final.ram').read_bytes()
 need(sha(setup)==p['inputs']['ram']['sha256'],'exact unmodified restore')
 for a,z in [(0x101d,0x109d),(0x45,0x63),(0x10bc,0x10fe)]:need(setup[a:z]==end[a:z],'protected progression')
 need(end[0x1ff00:0x1ff12]==bytes(18)and end[0x129b]==end[0x1684]==0,'returned scope/owner/mode')
 need(end[0x100b:0x100d]==bytes.fromhex('6205')and end[0x15e0:0x15e2]==bytes.fromhex('aa10'),'returned known position')
 if p['case']=='sheryl_decline':
  branch=[x for x in rs if x['tag']=='CHOICE_BRANCH'];need(len(branch)==1 and branch[0]['choice']=='01','native decline branch')
  need(r['counts']['sheryl_roots']==r['counts']['choice_waits']==1,'native Sheryl choice')
  need((d/'choice_wait.ram').read_bytes()[0x1ff10:0x1ff12]==bytes.fromhex('5a01'),'Sheryl scope')
  ge=[x for x in rs if x['tag']=='REJECTION_GUARD_ENTRY'];gr=[x for x in rs if x['tag']=='REJECTION_GUARD_RETURN']
  need(len(ge)==len(gr)==1,'one declined guard');rejection_guard(ge[0],gr[0])
  need(r['counts']['guard_stack_writes']==7,'guard saves seven bytes only')
 else:
  branches=[x for x in rs if x['tag']=='CHOICE_BRANCH'];need(len(branches)==1,'one native choice');native_choice(branches[0])
 return dict(status='PASS_BOUNDED_SHARED_ENTRY',case=r['case'],variant=r['variant'],frames=r['frames'],npc_call_frame=next(int(x['frame'])for x in rs if x['tag']=='NPC_CALL'),return_frame=r['return_frame'],private_chains=n,chain_stack_writes=r['counts']['chain_stack_writes'],observer_RAM_CPU_writes=0,diagnostics=0,rom_sha256=p['inputs'][r['variant']]['sha256'],counts=r['counts'])
def compare(a,b):
 ca,cb=check(a),check(b);need(ca['case']==cb['case']and ca['variant']=='parent'and cb['variant']=='current','paired same input case')
 ar,br=rows(a/'boundaries.tsv'),rows(b/'boundaries.tsv');need(len(ar)==len(br),'paired boundary count')
 for i,(x,y)in enumerate(zip(ar,br)):
  xx=dict(x);yy=dict(y)
  if x['tag']=='BRIDGE_ENTRY':need(x['pc']=='23E100'and y['pc']=='23FDA0','exact bridge relocation');xx.pop('pc');yy.pop('pc')
  need(xx==yy,'paired aligned boundary '+str(i)+' '+x['tag'])
 need((a/'inputs.tsv').read_bytes()==(b/'inputs.tsv').read_bytes(),'paired inputs identical')
 differences={}
 names=sorted(x.stem for x in a.glob('*.ram'));need(names==sorted(x.stem for x in b.glob('*.ram')),'paired same snapshots')
 tag={'setup':'RESTORED','npc_call':'NPC_CALL','native_dialogue':'NATIVE_DIALOGUE','chain_entry':'PRIVATE_ENTRY','chain_exit':'DELEGATE_BC00','npc_return':'NPC_RETURN','final':'PASS_BOUNDED_SHARED_ENTRY','sheryl_root':'SHERYL_ROOT','choice_wait':'CHOICE_WAIT'}
 for name in names:
  x=(a/(name+'.ram')).read_bytes();y=(b/(name+'.ram')).read_bytes();sp=int(next(z['sp']for z in ar if z['tag']==tag[name]),16)
  diff=[dict(address=f'7E:{i:04X}',parent=v,current=w)for i,(v,w)in enumerate(zip(x,y))if v!=w]
  need(all(0x1e00<=int(z['address'][3:],16)<=sp for z in diff),'paired non-used-stack RAM '+name)
  need(x[sp+1:0x2000]==y[sp+1:0x2000],'paired live caller stack '+name)
  differences[name]=diff
 return dict(status='PASS_PAIRED_SHARED_ENTRY',case=ca['case'],parent=ca,current=cb,boundaries=len(ar),all_boundary_frame_CPU_slot_live_stack_equal_except_declared_bridge_PC=True,non_stack_RAM_equal=True,used_stack_differences=differences,input_bytes_equal=True,claim='Bounded shared dispatch/delegation and native dialogue return, not whole Unit9 or battle validation.')
def main():
 p=argparse.ArgumentParser();p.add_argument('path',type=Path);p.add_argument('--other',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();r=compare(a.path,a.other)if a.other else check(a.path);s=json.dumps(r,indent=2)+'\n'
 if a.output:a.output.write_text(s)
 print(s)
if __name__=='__main__':main()
