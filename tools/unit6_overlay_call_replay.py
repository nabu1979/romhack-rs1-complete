"""Unit 6 Issue 4: bounded A01A-only ROM helper with observational Lua.

One-level 0407-equivalent parent calls 041F-equivalent child. The source
registry is ROM code, not an observer-created request token. This does not
implement final hook placement, RAM layout, full content, or reentry safety.
"""
from __future__ import annotations
import argparse, hashlib, json, os, pathlib, subprocess, sys, re

ROOT=pathlib.Path.cwd()
SOURCE=pathlib.Path(__file__).resolve().parent
RUNNER=SOURCE/'mesen_windows_headless_runner.py'
OBSERVER=SOURCE/'unit6_overlay_call_probe.lua'
CORE=None
HEADER=None
WINDOWS_CORE='65f69a7bdb25c35fdca77c9c73e71ef3e8ec233380204d94cfc0179933048c74'
SETTING_TYPES='1306e63ae83878228a05de780bda0a935c61d96e8d48023be1c558a6a9ac2c15'
POC='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
PARENT=0xba80;UNREGISTERED=0xba90;CHILD=0xbb80;ORIGINAL=0xb900
HELPER=0x21be00
# A synthetic original-bank source in a 16-byte FF run. Test-only, not a claim
# that this range is unused by all original gameplay or approved for allocation.
ORIGINAL_BANK=0x1e;ORIGINAL_PTR=0xa92c;ORIGINAL_OFF=0xf292c
CASES={
 'overlay_fixed':dict(fixed=True,ptr=PARENT,bank=0x22,inactive=False,stop_delegate=False),
 'overlay_unfixed':dict(fixed=False,ptr=PARENT,bank=0x22,inactive=False,stop_delegate=True),
 'inactive_fixed':dict(fixed=True,ptr=PARENT,bank=0x22,inactive=True,stop_delegate=True),
 'inactive_unfixed':dict(fixed=False,ptr=PARENT,bank=0x22,inactive=True,stop_delegate=True),
 'unregistered_fixed':dict(fixed=True,ptr=UNREGISTERED,bank=0x22,inactive=False,stop_delegate=True),
 'unregistered_unfixed':dict(fixed=False,ptr=UNREGISTERED,bank=0x22,inactive=False,stop_delegate=True),
 'original_source_fixed':dict(fixed=True,ptr=ORIGINAL_PTR,bank=ORIGINAL_BANK,inactive=False,stop_delegate=True),
 'original_source_unfixed':dict(fixed=False,ptr=ORIGINAL_PTR,bank=ORIGINAL_BANK,inactive=False,stop_delegate=True),
 'original_child_fixed':dict(fixed=True,ptr=ORIGINAL,bank=0x22,inactive=False,stop_delegate=False),
 'original_child_unfixed':dict(fixed=False,ptr=ORIGINAL,bank=0x22,inactive=False,stop_delegate=False),
}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def json_write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def lua(v):
 if isinstance(v,bool):return 'true'if v else'false'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,dict):return '{'+','.join(f'[{lua(k)}]={lua(x)}'for k,x in v.items())+'}'
 return str(v)

def helper():
 b=bytearray();fix=[];labels={}
 def p(h):b.extend(bytes.fromhex(h))
 def mark(n):labels[n]=len(b)
 def reject_unless(op):
  # True -> skip BRL; false -> long branch to exact delegate continuation.
  p(f'{op:02x} 03 82 00 00');fix.append(len(b)-2)
 p('08 C2 30 48') # PHP; REP #30; PHA (full accumulator)
 # Original M=8, X/Y=16: saved P at 3,S after the 16-bit PHA.
 p('E2 20 A3 03 29 30 C9 20');reject_unless(0xf0)
 p('C2 20 7B C9 00 12');reject_unless(0xf0) # TDC ==1200
 p('E2 20 8B 68 C9 00');reject_unless(0xf0) # PHB; PLA: DB00
 for addr,val in [(0x7fff10,0x5a),(0x7fff11,3),(0x00129b,1)]:
  p(f'AF {addr&255:02x} {(addr>>8)&255:02x} {(addr>>16)&255:02x} C9 {val:02x}');reject_unless(0xf0)
 p('E0 1F 04');reject_unless(0xf0) # target041F, not numeric-range routing
 p('C0 08 00');reject_unless(0xf0) # original child slot Y8
 for addr,val in [(0x00129c,0x83),(0x00129d,0xba),(0x00129e,0x22),(0x00129f,0x84),(0x0012a0,0xba),
                  (0x22ba80,0x1b),(0x22ba81,4),(0x22ba82,0x1f)]:
  p(f'AF {addr&255:02x} {(addr>>8)&255:02x} {(addr>>16)&255:02x} C9 {val:02x}');reject_unless(0xf0)
 # All information above naturally survives the original call. No B385 hook.
 mark('install')
 p('C2 30 68 28') # restore original full A and P
 for addr,val in [(0x129c,0x80),(0x129d,0xbb),(0x129e,0x22),(0x129f,0x81),(0x12a0,0xbb)]:
  p(f'A9 {val:02x} 99 {addr&255:02x} {addr>>8:02x}')
 p('BB 5C 70 A0 00') # TYX; original resolver RTS (A070)
 mark('delegate');p('C2 30 68 28 5C 00 B2 21') # existing PoC continuation
 for pos in fix:
  off=labels['delegate']-(pos+2);b[pos:pos+2]=(off&0xffff).to_bytes(2,'little')
 return bytes(b),{k:HELPER+v for k,v in labels.items()}

def build(base,fixed):
 b=bytearray(base);h,labels=helper()
 def put(off,data):
  assert b[off:off+len(data)]==b'\xff'*len(data),(hex(off),b[off:off+len(data)].hex())
  b[off:off+len(data)]=data
 for off,payload in [(0x113a80,bytes.fromhex('1B 04 1F 15')),(0x113a90,bytes.fromhex('1B 04 1F 15')),
                     (0x113b80,bytes.fromhex('15')),(0x113900,bytes.fromhex('1B 00 2E 15')),
                     (ORIGINAL_OFF,bytes.fromhex('1B 04 1F 15'))]:put(off,payload)
 if fixed:
  put(0x10be00,h);assert b[0x201a:0x201f]==bytes.fromhex('5C 00 B2 21 EA')
  b[0x201a:0x201f]=bytes.fromhex('5C 00 BE 21 EA')
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&0xffff
 b[0x7fdc:0x7fe0]=(cs^0xffff).to_bytes(2,'little')+cs.to_bytes(2,'little')
 # Exact unmodified call/unwind paths, not simply an assertion in prose.
 for start,end in [(0x3385,0x33a0),(0x1ff7,0x201a),(0x2154,0x216b),(0x23c6,0x23f6)]:assert b[start:end]==base[start:end]
 return bytes(b),labels

def parse(p):
 rows=[]
 for line in p.read_text().splitlines():
  c=line.split('\t');r={'frame':int(c[0]),'tag':c[1]};r.update(x.split('=',1)for x in c[2:]);rows.append(r)
 return rows
def first(rows,tag):return next(r for r in rows if r['tag']==tag)
def count(rows,tag):return sum(r['tag']==tag for r in rows)
def subseq(rows,want):
 i=0
 for r in rows:
  if i<len(want)and r['tag']==want[i]:i+=1
 assert i==len(want),(want,[r['tag']for r in rows])
def diffs(a,b):return [{'address':f'{0x7e0000+i:06X}','fixed':x,'unfixed':y}for i,(x,y)in enumerate(zip(a,b))if x!=y]
def result_text(p):return dict(line.split('=',1)for line in p.read_text().splitlines())
def verify(runs):
 execution=json.loads((runs/'execution.json').read_text())
 assert set(execution)==set(CASES)and all(v.get('exit_code')==0 for v in execution.values()),execution
 rows={n:parse(runs/n/'trace.tsv')for n in CASES}
 checks={};boundaries={}
 for n,rs in rows.items():
  result=result_text(runs/n/'result.txt');expected='DELEGATED'if CASES[n]['stop_delegate']else'FINISH'
  assert result['termination']==expected,(n,result)
  assert count(rs,'CALL_BEGIN')==count(rs,'A01A')==1,(n,'call counts')
  expected_install=1 if n=='overlay_fixed'else 0
  assert count(rs,'INSTALL_BEGIN')==expected_install
  b=first(rs,'CALL_BEGIN');created=first(rs,'CALL_CHILD_CREATED');a=first(rs,'A01A')
  bank=CASES[n]['bank'];ptr=CASES[n]['ptr'];target=0x2e if ptr==ORIGINAL else 0x41f
  start=f'{bank:02X}:{ptr:04X}-{ptr+4:04X}';advanced=f'{bank:02X}:{ptr+3:04X}-{ptr+4:04X}'
  assert b['depth']=='00'and b['parent']==start
  assert created['depth']=='01'and created['parent']==advanced
  assert a['depth']=='01'and a['parent']==advanced and a['x']==f'{target:04X}'and a['y']=='0008'
  assert a['dp1f']==f'{target*2:04X}'and a['d']=='1200'and a['db']=='00'
  assert a['scope']==('0000'if CASES[n]['inactive']else'5A03')
  source_begin=result_text(runs/n/'CALL_BEGIN_source.txt');source_resolver=result_text(runs/n/'A01A_source.txt')
  assert source_begin==source_resolver,('source reconstruction differs',n)
  assert source_begin['observed_source']==f'{bank:02X}{ptr:04X}'and source_begin['observed_bytes']==f'1B{target:04X}'
  # Observer exceptions/timeouts do not turn into a mechanism FAIL.
  log=(runs/n/'runner.log').read_text(errors='replace')
  lines=[s for s in log.splitlines()if s.strip()]
  bad=[s for s in lines if not re.fullmatch(r'\[CPU\] Uninitialized memory read: \$[0-9A-Fa-f]{6}',s)and s not in ['Loading script...','Script loaded successfully.']]
  assert not bad,(n,'unrecognized runner diagnostics',bad)
  checks[n]={'termination':expected,'calls':1,'a01a':1,'overlay_installs':expected_install,
             'uninitialized_read_diagnostics':sum('Uninitialized memory read' in s for s in lines)}
  boundaries[n]={tag:first(rs,tag)for tag in ['CALL_BEGIN','CURSOR_ADVANCED','CALL_CHILD_CREATED','RESOLVE_ENTRY','A01A']}
 a=rows['overlay_fixed']
 subseq(a,['CALL_BEGIN','CALL_CHILD_CREATED','RESOLVE_ENTRY','A01A','HELPER_ENTRY','INSTALL_BEGIN','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','PARENT_RESUMED','EVENT_EXIT','ROOT_CLEAR_DONE','FINISH'])
 for tag in ['RETURN_UNWIND','RETURN_PARENT','PARENT_RESUMED']:assert count(a,tag)==1
 assert count(a,'EXISTING_RESOLVER')==count(a,'ORIGINAL_FORWARD')==0
 rd=first(a,'RESOLVE_DONE');unwind=first(a,'RETURN_UNWIND');rp=first(a,'RETURN_PARENT');resume=first(a,'PARENT_RESUMED')
 assert rd['current']=='22:BB80-BB81'and rd['depth']=='01'and rd['parent']=='22:BA83-BA84'
 assert unwind['current']=='22:BB81-BB81'and unwind['depth']=='01'
 assert rp['current']==resume['current']=='22:BA83-BA84'and resume['scope']=='5A03'and resume['depth']=='00'
 assert first(a,'EVENT_EXIT')['current']=='22:BA84-BA84'
 # Until the parent resumes, every boundary preserves the exact 8-byte parent slot.
 parent_bytes=(runs/'overlay_fixed/CALL_CHILD_CREATED.ram').read_bytes()[0x129c:0x12a4]
 for tag in ['A01A','HELPER_ENTRY','INSTALL_BEGIN','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','PARENT_RESUMED']:
  assert (runs/f'overlay_fixed/{tag}.ram').read_bytes()[0x129c:0x12a4]==parent_bytes,tag
 # Verify observed helper writes are limited to the five child slot bytes.
 _,labels=helper();slot_writes=[]
 for line in (runs/'overlay_fixed/slot_writes.tsv').read_text().splitlines():
  frame,pc,addr,value=line.split('\t');bank,offset=pc.split(':')
  if bank=='21'and labels['install']<=int(bank+offset,16)<labels['delegate']:
   slot_writes.append((int(addr,16),int(value,16)))
 assert slot_writes==[(0x12a4,0x80),(0x12a5,0xbb),(0x12a6,0x22),(0x12a7,0x81),(0x12a8,0xbb)],slot_writes
 comparisons={}
 for stem in ['inactive','unregistered','original_source']:
  f=first(rows[stem+'_fixed'],'EXISTING_RESOLVER');u=first(rows[stem+'_unfixed'],'EXISTING_RESOLVER')
  for k in f:
   assert f[k]==u[k],(stem,k,f[k],u[k])
  fr=(runs/f'{stem}_fixed/EXISTING_RESOLVER.ram').read_bytes();ur=(runs/f'{stem}_unfixed/EXISTING_RESOLVER.ram').read_bytes()
  sp=int(f['sp'],16);assert fr[sp+1:0x2000]==ur[sp+1:0x2000]
  delta=diffs(fr,ur)
  # Only helper's popped stack space can differ at original dispatch entry.
  assert all(0x7e0000+sp-8<=int(d['address'],16)<=0x7e0000+sp for d in delta),delta
  comparisons[stem]={'boundary_cpu_and_context_equal':True,'live_stack_equal':True,'full_wram_equal':not delta,'full_wram_differences':delta,'stop':'21:B200 before original out-of-range resolution'}
 f=rows['original_child_fixed'];u=rows['original_child_unfixed'];original_differences={}
 for tag in ['A01A','EXISTING_RESOLVER','ORIGINAL_FORWARD','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','PARENT_RESUMED','EVENT_EXIT','ROOT_CLEAR_DONE']:
  fr=first(f,tag);ur=first(u,tag)
  for k in fr:assert fr[k]==ur[k],('original_child',tag,k)
  fb=(runs/f'original_child_fixed/{tag}.ram').read_bytes();ub=(runs/f'original_child_unfixed/{tag}.ram').read_bytes()
  sp=int(fr['sp'],16);assert fb[sp+1:0x2000]==ub[sp+1:0x2000]
  original_differences[tag]=diffs(fb,ub)
  assert all(0x7e0000+sp-8<=int(d['address'],16)<=0x7e0000+sp for d in original_differences[tag]),(tag,original_differences[tag])
 assert (runs/'original_child_fixed/FINISH.ram').read_bytes()==(runs/'original_child_unfixed/FINISH.ram').read_bytes()
 assert first(f,'RETURN_UNWIND')['current']=='1A:90E1-90E1'
 comparisons['original_child']={'all_sampled_cpu_and_context_equal':True,'all_sampled_live_stack_equal':True,'final_full_wram_equal':True,'target':'002E original resolver','sampled_full_wram_differences':original_differences}
 boundaries['overlay_fixed'].update({tag:first(a,tag)for tag in ['INSTALL_BEGIN','RESOLVE_DONE','RETURN_UNWIND','RETURN_PARENT','PARENT_RESUMED','EVENT_EXIT','ROOT_CLEAR_DONE']})
 return {'status':'PASS bounded A01A-only overlay-child resolution and original one-level return',
         'issue4_bounded_outcome':'A','cases':checks,'controls':comparisons,'boundaries':boundaries,
         'source_information_survives':{'parent_slot':'22:BA83..BA84','source_instruction':'registered 22:BA80 (saved cursor -3)','target':'X041F / DP1F083E','depth_and_slot':'depth1 / Y8','scope':'existing 5A03','metadata':'exact ROM source+end+opcode/operand registration'},
         'new_call_path_hook':False,'new_return_hook':False,'observer_injects_source_at_a01a':False,
         'helper_child_slot_writes':slot_writes,
         'limits':['One synthetic single-bank one-level call; not full Magic Island content.','Exact metadata entry, not global WSC04xx routing.','Negative high-target controls stop before unsafe original table dereference; not downstream behavior proof.','Preexisting scope and initial slot redirection assume authorized entry; no forged/stale context, arbitrary origin, reentry, or final layout proof.','Official Windows core and Python runner are distinct from historical Linux binaries.']}

def identities():
 paths={'poc_rom':ROOT/'handoff/private/probe/connection_probe.sfc',
        'state':ROOT/'handoff/private/state/ui_fixed_return_state.mss',
        'core':CORE,'setting_types':HEADER,'runner':RUNNER,'observer':OBSERVER,
        'replay':SOURCE/'unit6_overlay_call_replay.py'}
 return {name:{'sha256':digest(p),'bytes':p.stat().st_size}for name,p in paths.items()}

def main():
 global ROOT, RUNNER, CORE, HEADER
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('workspace',type=pathlib.Path,help='private root containing handoff/private and runtime')
 ap.add_argument('--runs',type=pathlib.Path,required=True)
 ap.add_argument('--core',type=pathlib.Path)
 ap.add_argument('--runner',type=pathlib.Path,default=RUNNER)
 ap.add_argument('--setting-types',type=pathlib.Path)
 ap.add_argument('--verify-only',action='store_true')
 a=ap.parse_args();ROOT=a.workspace.resolve();runs=a.runs.resolve()
 RUNNER=a.runner.resolve()
 CORE=(a.core or ROOT/'runtime/official/MesenCore.dll').resolve()
 HEADER=(a.setting_types or ROOT/'runtime/mesen_2.1.1_source/Core/Shared/SettingTypes.h').resolve()
 assert digest(CORE)==WINDOWS_CORE,'This replay is validated with the recorded official Windows x64 core.'
 assert digest(HEADER)==SETTING_TYPES,'Mesen config ABI source differs from the recorded source.'
 if not a.verify_only and os.name!='nt':raise RuntimeError('Execution needs the validated Windows host; verify-only is portable.')
 assert digest(ROOT/'handoff/private/probe/connection_probe.sfc')==POC
 assert digest(ROOT/'handoff/private/state/ui_fixed_return_state.mss')==STATE
 env=identities()
 if not a.verify_only:
  runs.mkdir(parents=True);json_write(runs/'environment.json',env)
  base=(ROOT/'handoff/private/probe/connection_probe.sfc').read_bytes();roms={};execution={}
  for fixed in [False,True]:
   data,labels=build(base,fixed);p=runs/('fixed.sfc'if fixed else'baseline.sfc');p.write_bytes(data);roms[str(fixed)]=p
  h,labels=helper();(runs/'helper.bin').write_bytes(h)
  json_write(runs/'rom.json',{'baseline':digest(roms['False']),'fixed':digest(roms['True']),'helper_bytes':len(h),'labels':labels,'registered_source':'22:BA80 opcode1B041F; saved parent22:BA83..BA84; child22:BB80..BB81'})
  for name,cfg in CASES.items():
   d=runs/name;d.mkdir();job=cfg|{'source':(ROOT/'handoff/private/state/ui_fixed_return_state.mss').as_posix(),'output':d.as_posix(),'finish':cfg['ptr']+4,**labels}
   (d/'job.lua').write_text('return '+lua(job)+'\n')
   with (d/'runner.log').open('w',encoding='utf-8')as log:
    try:
     p=subprocess.run([sys.executable,str(RUNNER),str(roms[str(cfg['fixed'])]),str(OBSERVER),'20'],env=os.environ|{'RS1_ISSUE4_JOB':str(d/'job.lua'),'RS1_MESEN_CORE':str(CORE),'RS1_MESEN_SETTING_TYPES':str(HEADER),'RS1_MESEN_HOME':str(ROOT/'runtime/home')},stdout=log,stderr=subprocess.STDOUT,timeout=30)
     execution[name]={'exit_code':p.returncode}
    except subprocess.TimeoutExpired:
     execution[name]={'status':'INDETERMINATE process timeout'};json_write(runs/'execution.json',execution);raise
   json_write(runs/'execution.json',execution)
   if p.returncode:raise RuntimeError(f'{name}: INDETERMINATE runner exit {p.returncode}')
   print(name+': executed',flush=True)
 assert json.loads((runs/'environment.json').read_text())==env,'input/script identity changed'
 if a.verify_only:
  recorded=json.loads((runs/'result.json').read_text())
  for name,identity in recorded['files'].items():
   p=runs/name;assert p.stat().st_size==identity['bytes']and digest(p)==identity['sha256'],name
 report=verify(runs);report['identities']=env;report['roms']=json.loads((runs/'rom.json').read_text())
 report['files']={str(p.relative_to(runs)):{'bytes':p.stat().st_size,'sha256':digest(p)}for p in runs.rglob('*')if p.is_file()and p.name!='result.json'}
 if a.verify_only:
  assert json.loads(json.dumps(report))==recorded,'checker report differs from frozen evidence'
 else:json_write(runs/'result.json',report)
 print(report['status'])
if __name__=='__main__':main()
