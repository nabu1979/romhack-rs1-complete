"""Bounded Unit 6 direct-jump provenance fixture."""
from __future__ import annotations
import argparse,hashlib,json,os,subprocess
from pathlib import Path
POC='b2f9c35cdc5dc450c81a39d114d2b946554183dd52771eaca86d0315aff1f749'
STATE='d49fd9394cb9b095ab6447ed70b6f6cbcb5695814107e89446759692a2664839'
CORE='15df6e4492d2a3de7ca8966ef8129bf45b854a6813e0ad7154fb247f3eccaf57'
# WSC-style direct-jump bytes. 00FF is a required original target; 0412 is a
# required overlay target in the Sheryl postbattle position branch.
ORIGINAL_SRC=0xBA00; OVERLAY_SRC=0xBA20; OVERLAY_TARGET=0xBD00
CASES={
 'original_active':dict(rom='base',ptr=ORIGINAL_SRC,finish=ORIGINAL_SRC+2,scope_control=False,stop_at_native=False),
 'original_inactive':dict(rom='base',ptr=ORIGINAL_SRC,finish=ORIGINAL_SRC+2,scope_control=True,stop_at_native=False),
 'overlay_unfixed':dict(rom='base',ptr=OVERLAY_SRC,finish=OVERLAY_SRC+2,scope_control=False,stop_at_native=True),
 'overlay_fixed':dict(rom='fixed',ptr=OVERLAY_SRC,finish=OVERLAY_SRC+2,scope_control=False,stop_at_native=False),
 'overlay_fixed_inactive':dict(rom='fixed',ptr=OVERLAY_SRC,finish=OVERLAY_SRC+2,scope_control=True,stop_at_native=True),
}
def digest(p:Path):return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
 if isinstance(v,bool):return 'true' if v else 'false'
 if isinstance(v,str):return json.dumps(v)
 if isinstance(v,dict):return '{'+','.join(f'[{lua(k)}]={lua(x)}' for k,x in v.items())+'}'
 return str(v)
def parse(p:Path):
 rows=[]
 for line in p.read_text().splitlines():
  c=line.split('\t');r={'frame':int(c[0]),'tag':c[1]};r.update(x.split('=',1) for x in c[2:]);rows.append(r)
 return rows
def branch(b,op,label,fix,labels):
 # BNE/F0 style short branch; op is raw opcode.
 b.append(op);b.append(0);fix.append((len(b)-1,label))
def helper():
 b=bytearray();labels={};fix=[]
 def p(h):b.extend(bytes.fromhex(h))
 def mark(x):labels[x]=len(b)
 # Preserve caller P/A while checking the bounded source context.
 p('08 48')                         # PHP; PHA
 p('AF10FF7F C95A');branch(b,0xD0,'delegate',fix,labels) # scope marker
 p('AD9E12 C922');branch(b,0xD0,'delegate',fix,labels)   # bank22
 p('AD9C12 C920');branch(b,0xD0,'delegate',fix,labels)   # source low BA20
 p('AD9D12 C9BA');branch(b,0xD0,'delegate',fix,labels)   # source high
 # Source metadata says this exact instruction is overlay jump WSC0412.
 # Replace logical identity in-place (no call depth increment) with registered target 22:BD00..BD01.
 p('A900 8D9C12 A9BD 8D9D12 A922 8D9E12 A901 8D9F12 A9BD 8DA012 68 28 5CA5A000')
 mark('delegate')
 p('68 28 C904')                    # restore A/P; original CMP #04
 branch(b,0x90,'low',fix,labels)    # BCC original event-jump side
 p('5C76A100')                      # native side begins with STA $15F1
 mark('low');p('5C90A100')          # original event-jump side
 for pos,label in fix:
  off=labels[label]-(pos+1)
  assert -128<=off<=127;(b.__setitem__(pos,off&0xff))
 return bytes(b)
def build(base:bytes,fixed:bool):
 b=bytearray(base)
 def put(off,data):assert b[off:off+len(data)]==b'\xff'*len(data),(hex(off),b[off:off+len(data)].hex());b[off:off+len(data)]=data
 put(0x113A00,bytes.fromhex('00 FF'))
 put(0x113A20,bytes.fromhex('04 12'))
 if fixed:
  h=helper();put(0x10BC00,h);put(0x10BD00,bytes.fromhex('15'))
  assert b[0x2172:0x2176]==bytes.fromhex('C9 04 90 1A')
  b[0x2172:0x2176]=bytes.fromhex('5C 00 BC 21')
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&0xffff;b[0x7fdc:0x7fe0]=(cs^0xffff).to_bytes(2,'little')+cs.to_bytes(2,'little')
 return bytes(b)
def first(rows,tag):return next(r for r in rows if r['tag']==tag)
def verify(runs:Path):
 rows={n:parse(runs/n/'trace.tsv') for n in CASES};tags={n:[r['tag'] for r in rs] for n,rs in rows.items()}
 # Required overlay->original low-ID jump already follows original resolver without depth growth.
 for n in ('original_active','original_inactive'):
  assert 'EVENT_JUMP_BRANCH' in tags[n] and 'EVENT_JUMP_RESOLVE' in tags[n] and 'RESOLVE_CORE' in tags[n]
  assert 'NATIVE_JSL' not in tags[n]
  rc=first(rows[n],'RESOLVE_CORE');assert rc['x']=='00FF' and rc['depth']=='00'
  rd=first(rows[n],'RESOLVE_DONE');assert rd['current']=='1A:E04E-E04F' and rd['depth']=='00'
 assert (runs/'original_active'/'final.ram').read_bytes()==(runs/'original_inactive'/'final.ram').read_bytes()
 # Active 04xx direct jump is misclassified as native before candidate hook.
 u=rows['overlay_unfixed'];assert 'JUMP_CLASSIFY' in tags['overlay_unfixed'] and 'NATIVE_BRANCH' in tags['overlay_unfixed'] and 'NATIVE_JSL' in tags['overlay_unfixed'];assert 'JUMP_TARGET' not in tags['overlay_unfixed'];assert first(u,'NATIVE_JSL')['depth']=='00'
 # Fixed active case consumes exact source metadata, does not increment depth, and executes overlay target.
 f=rows['overlay_fixed'];assert 'JUMP_HELPER' in tags['overlay_fixed'];assert 'NATIVE_JSL' not in tags['overlay_fixed'];dispatch=[r for r in f if r['tag']=='HOOK_A0A5' and r['current']=='22:BD00-BD01'];assert dispatch and dispatch[0]['depth']=='00' and dispatch[0]['scope']=='5A03';assert first(f,'EVENT_EXIT')['current']=='22:BD01-BD01';assert first(f,'WRAPPER_CLEAR_DONE')['scope']=='0000'
 # With scope inactive, the same patched ROM delegates to the exact original native boundary.
 c=rows['overlay_fixed_inactive'];assert 'JUMP_HELPER' in tags['overlay_fixed_inactive'] and 'NATIVE_JSL' in tags['overlay_fixed_inactive']
 ub=first(u,'NATIVE_JSL');cb=first(c,'NATIVE_JSL')
 for k in ('pc','a','x','y','p','d','db','sp','depth','current','mode'):
  assert ub[k]==cb[k],(k,ub[k],cb[k])
 return {
  'status':'PASS bounded required direct-jump provenance contract',
  'required_wsc_examples':{
   'overlay_to_original':['0406->03FA','040E/041E->0072','multiple ->00FF'],
   'overlay_to_overlay':['0405->0412/0413/0414','0406->0407','040B->040C']},
  'original_low_id_jump_00ff_active_scope_uses_original_resolver':True,
  'original_low_id_jump_depth_unchanged':True,
  'original_low_id_jump_final_full_wram_equal_scope_inactive_control':True,
  'unfixed_overlay_0412_is_misclassified_as_native':True,
  'fixed_source_authorized_overlay_jump_replaces_identity_without_depth_increment':True,
  'fixed_overlay_target':'22:BD00..BD01',
  'scope_inactive_fixed_rom_delegates_to_original_native_boundary':True,
  'scope_inactive_native_boundary_cpu_equal_to_unfixed':True,
  'repeated_or_multilevel_unwind_fixture_required_by_reviewed_target_graph':False,
  'limitations':[
   '0412 is represented by a private source-offset metadata fixture; this does not allocate WSC0412 as an SFC global event ID.',
   'The candidate helper is a bounded proof at A172 and temporary expansion ROM addresses, not final hook placement or Unit 7 RAM allocation.',
   'The inactive control stops at A184 before executing native command0412, so it proves delegation/boundary ABI rather than the downstream native command effect.',
   'The target-graph conclusion is limited to reviewed Sheryl/Sheraha and normal Magic Island official-addition paths; new required paths could change the unwind requirement.',
   'Interrupt/reentry and failed-load live-caller lifetime remain open.'
  ]}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('--runs',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--verify-only',action='store_true');a=ap.parse_args();root=a.workspace.resolve();runs=a.runs.resolve();poc=root/'analysis/work/sheryl_event/connection_probe.sfc';state=root/'analysis/work/sheryl_event/ui_fixed_return/state.mss';core=root/'recovery/runtime/base/analysis_wsc/tools/mesen-src/InteropDLL/obj.linux-x64/MesenCore.so';runner=root/'analysis/work/runtime_restored/runner';obs=Path(__file__).with_name('unit6_direct_jump_probe.lua').resolve();assert digest(poc)==POC and digest(state)==STATE and digest(core)==CORE
 env={'poc_rom':POC,'source_state':STATE,'core':CORE,'runner':digest(runner),'observer':digest(obs),'replay':digest(Path(__file__).resolve())}
 if not a.verify_only:
  runs.mkdir(parents=True,exist_ok=True)
  if (runs/'environment.json').exists():raise RuntimeError('Use fresh --runs')
  (runs/'environment.json').write_text(json.dumps(env,indent=2)+'\n');base=build(poc.read_bytes(),False);fixed=build(poc.read_bytes(),True);(runs/'direct_base.sfc').write_bytes(base);(runs/'direct_fixed.sfc').write_bytes(fixed);(runs/'rom.json').write_text(json.dumps({'base':digest(runs/'direct_base.sfc'),'fixed':digest(runs/'direct_fixed.sfc'),'helper_bytes':len(helper())},indent=2)+'\n');exe={}
  for n,cfg in CASES.items():
   d=runs/n;d.mkdir();job={'source':str(state),'output':str(d),'ptr':cfg['ptr'],'finish':cfg['finish'],'scope_control':cfg['scope_control'],'stop_at_native':cfg['stop_at_native']};(d/'job.lua').write_text('return '+lua(job)+'\n');rom=runs/('direct_fixed.sfc' if cfg['rom']=='fixed' else 'direct_base.sfc')
   with (d/'runner.log').open('w') as log:p=subprocess.run([str(runner),str(rom),str(obs),'20'],cwd=root,env=os.environ|{'RS1_UNIT6_DIRECT_JUMP_JOB':str(d/'job.lua')},stdout=log,stderr=subprocess.STDOUT,timeout=30)
   exe[n]={'exit_code':p.returncode};(runs/'execution.json').write_text(json.dumps(exe,indent=2)+'\n');
   if p.returncode:raise RuntimeError(f'{n}: exit {p.returncode}')
 assert json.loads((runs/'environment.json').read_text())==env;report=verify(runs);report['identities']=env;report['probe_roms']=json.loads((runs/'rom.json').read_text());report['files']={}
 for n in CASES:
  for f in ('trace.tsv','result.txt','restored.ram','injected.ram','final.ram','runner.log','job.lua'):
   p=runs/n/f;report['files'][f'{n}/{f}']={'sha256':digest(p),'bytes':p.stat().st_size}
 a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':report['status'],'cases':len(CASES)},ensure_ascii=False))
if __name__=='__main__':main()
