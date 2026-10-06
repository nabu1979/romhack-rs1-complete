#!/usr/bin/env python3
"""Read-only validation of already saved isolated interrupt observations."""
import argparse,collections,hashlib,json
from pathlib import Path
from analyze_windows import CAND,SHA,need,span
HERE=Path(__file__).resolve().parent
PROTECTED=[(0x101d,0x10fc),(0x126f,0x1271),(0x129b,0x12bb),(0x15f0,0x15f3),(0x1658,0x16b3),(0x1700,0x1702),(0x1ff00,0x1ff11)]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fields(c):return dict(x.split('=',1)for x in c if '='in x)
def run(name):
 d=HERE/'runs'/name;meta=json.loads((d/'preflight.json').read_text());runtime=json.loads((d/'runtime.json').read_text());result=json.loads((d/'result.json').read_text())
 need(runtime['exit_code']==0 and not runtime['timeout'],'Runtime failed '+name)
 for n,v in runtime['files'].items():need((d/n).stat().st_size==v['bytes']and sha(d/n)==v['sha256'],'Frozen file changed '+name+'/'+n)
 for key,v in meta['inputs'].items():need(sha(Path(v['path']))==v['sha256'],'Input changed '+key)
 need(meta['inputs']['rom']['sha256']==SHA,'Wrong candidate')
 need(result['status']=='NATURAL_OR_SIMULATED_LOCAL_RETURN','Not a completed observation '+name)
 cfg=meta['config'];rows=[]
 for line in(d/'events.tsv').read_text().splitlines():
  c=line.split('\t');rows.append(dict(fields(c[2:]),event_frame=int(c[0]),tag=c[1]))
 vectors={r['id']:r for r in rows if r['tag']=='VECTOR'};returns={r['id']:r for r in rows if r['tag']=='IRQ_RETURN'}
 need(set(vectors)==set(returns),'Unpaired interrupts')
 for k,v in vectors.items():
  q=returns[k];need(v['kind']=='NMI','Unexpected IRQ observation')
  need(all(v[x]==q[x]for x in ['a','x','y','d','db','E','context','slot','vm','command','B8B9']),'Interrupt projection differs')
  need(q['pc']==v['return_pc']and q['p']==v['return_p']and q['sp']==v['return_sp'],'RTI metadata differs')
  need(q['needNmi']=='false'and q['irqSource']=='0','Pending interrupt after RTI')
 windows=[r for r in rows if r['tag']=='WINDOW']
 need(windows and all(r['hirq']==r['virq']=='false'and r['irqSource']=='0'for r in windows),'Window IRQ ownership not excluded')
 need(sum(r['tag']=='RESTORE_FIRST_POSTCONDITION_OK'for r in rows)==1,'Restore instruction unverified')
 rom=CAND.read_bytes();pcs=set();by_id=collections.defaultdict(list)
 for line in(d/'interrupt_code.tsv').read_text().splitlines():
  k,p,h=line.split('\t');pc=int(p,16);need(span(rom,pc,4)==bytes.fromhex(h),'Instruction bytes differ');pcs.add(p);by_id[k].append(p)
 need(set(by_id)==set(vectors),'Code/vector identities differ')
 need(all(a[0]=='008488'and a[-1]=='0084AB'for a in by_id.values()),'Native NMI entry/RTI differs')
 access=collections.Counter();oam=collections.Counter();max_address=0
 for line in(d/'interrupt_access.tsv').read_text().splitlines():
  k,kind,a,v,pc=line.split('\t')[:5];a=int(a,16)
  if 0x7e0000<=a<=0x7fffff:a-=0x7e0000
  need(k in vectors,'Access outside interrupt ledger')
  need(not any(lo<=a<=hi for lo,hi in PROTECTED),'Protected CPU/DMA access')
  access[k,kind]+=1;max_address=max(a,max_address)
  if kind=='read'and 0x1a00<=a<=0x1c1f:oam[k]+=1
 for k in vectors:need(access[k,'read']>0 and access[k,'write']>0 and oam[k]==544,'Missing positive handler/DMA control')
 mdmas=[];hdmas=[];writes4200=[]
 for line in(d/'hardware.tsv').read_text().splitlines():
  c=line.split('\t')
  if c[1]=='WRITE'and(int(c[2],16)&65535)==0x4200:writes4200.append(c)
  if c[1]!='DMA' or c[2]not in ['MDMA_START','HDMA_ENABLE']:continue
  f=fields(c[3:]);regs=bytes.fromhex(f['regs']);control,dest=regs[:2];mode=control&7
  # All observed selected B-bus targets are graphics registers; no WRAM port.
  offsets={0:[0],1:[0,1],2:[0],3:[0,1],4:[0,1,2,3],5:[0,1],6:[0],7:[0,1]}[mode]
  need(not any(((dest+x)&255)==0x80 for x in offsets),'DMA B-bus WRAM port')
  need(control&0x80==0,'Reverse DMA outside this observed contract')
  row=dict(frame=int(c[0]),interrupt=f['irq'],channel=int(f['channel']),control=control,destination=dest,source_bank=regs[4],source=int.from_bytes(regs[2:4],'little'),raw_count=int.from_bytes(regs[5:7],'little'))
  if c[2]=='MDMA_START':
   count=row['raw_count']or 65536;step=0 if control&8 else(-1 if control&16 else 1)
   if regs[4]in (0x7e,0x7f):
    for i in range(count):
     a=(regs[4]-0x7e)*0x10000+((row['source']+step*i)&65535)
     need(not any(lo<=a<=hi for lo,hi in PROTECTED),'Selected MDMA source touches protected projection')
   mdmas.append(row)
  else:hdmas.append(row)
 # Semantic endpoints are source-bound, independent of interrupt counts.
 final=(d/'final.ram').read_bytes();initial=(d/'restored.ram').read_bytes()
 fixture=cfg['fixture']
 if fixture=='prefix':
  need(final[0x1ff00:0x1ff08]==bytes.fromhex('01000009a5010900')and final[0x1ff10:0x1ff12]==b'\0\0','Startup identity')
  need(final[0x101d:0x1099]==initial[0x101d:0x1099]and final[0x10f9]==initial[0x10f9],'Prebattle bag/B8B9 changed')
 elif fixture=='post':
  need(final[0x1ff00:0x1ff12]==bytes(18)and final[0x10f9]==0x1d,'Post endpoint')
  changes=[i for i in range(0x101d,0x10f9)if final[i]!=initial[i]]
  need(changes==[0x102b,0x102c]and final[0x102b:0x102d]==bytes.fromhex('e401'),'One reward at record7')
 elif fixture in ('cleanup','load'):need(final[0x1ff00:0x1ff10]==bytes(16),'Clear endpoint')
 forced=cfg['kind']=='SIMULATED_PENDING_NMI_NOT_NATURAL'
 intervened=cfg['kind']in ('SIMULATED_PENDING_NMI_NOT_NATURAL','NOOP_PENDING_FLAG_FALSE_TO_FALSE')
 if intervened:
  need((d/'intervention_before.ram').read_bytes()==(d/'intervention_after.ram').read_bytes(),'Intervention altered game RAM')
  before=dict(x.split('\t',1)for x in(d/'intervention_before.state.tsv').read_text().splitlines());after=dict(x.split('\t',1)for x in(d/'intervention_after.state.tsv').read_text().splitlines())
  changed=[k for k in before if before[k]!=after.get(k)]
  need(changed==(['cpu.needNmi']if forced else[]),'Intervention altered additional machine fields')
  need(before['cpu.needNmi']=='false'and after['cpu.needNmi']==str(forced).lower(),'Wrong declared flag mutation')
 if forced:
  hits=[r for r in vectors.values()if r['forced']=='true'];need(len(hits)==1,'Forced hit count')
  need(hits[0]['return_pc']==f"{cfg['expected_stacked_return_pc']:06X}"and hits[0]['window']=='true','Wrong forced window')
  need(result['forced']and result['forced_hit']and result['counts'].get('forced_returns')==1,'Forced case not complete')
  start=next(r for r in rows if r['tag']=='INTERVENTION_BEFORE');hit=hits[0];instruction=bytes.fromhex(cfg['instruction_hex']);op=instruction[0]
  want_context=bytearray.fromhex(start['context']);want_p=int(start['p'],16)
  if op in (0x8f,0x9f):
   addr=int.from_bytes(instruction[1:4],'little')+(int(start['x'],16)if op==0x9f else 0)
   need(want_p&0x20 and 0x7fff00<=addr<=0x7fff11,'Expected byte context store')
   want_context[addr-0x7fff00]=int(start['a'],16)&255
  elif op==0xc9:
   need(want_p&0x20==0 and len(instruction)==3,'Expected M16 CMP')
   aa=int(start['a'],16);imm=int.from_bytes(instruction[1:],'little');diff=(aa-imm)&65535
   want_p=(want_p&0x7c)|int(aa>=imm)|(2 if aa==imm else 0)|(0x80 if diff&0x8000 else 0)
  else:raise ValueError('Unmodeled declared force instruction')
  need(hit['context']==want_context.hex().upper()and int(hit['return_p'],16)==want_p,'Forced instruction data/P postcondition')
  need(all(hit[k]==start[k]for k in ['a','x','y','d','db','E','slot','vm','command','B8B9'])and hit['return_sp']==start['sp'],'Forced instruction additional effects')
  baseline={'prefix':'prefix_natural_observer_correction','post':'post_natural','cleanup':'cleanup_natural','load':'load_natural'}[fixture]
  controls=[]
  for line in(HERE/'runs'/baseline/'events.tsv').read_text().splitlines():
   c=line.split('\t');f=fields(c[2:])
   if c[1]=='WINDOW'and f['pc']==hit['return_pc']and f['x']==hit['x']:controls.append(f)
  need(any(all(t[k]==hit[k]for k in ['a','x','y','d','db','E','context','slot','vm','command','B8B9'])and t['p']==hit['return_p']and t['sp']==hit['return_sp']for t in controls),'Forced post-state differs from matching natural instruction boundary')
 else:need(not result['forced_hit'],'Unexpected forced hit')
 if cfg['kind']=='NOOP_PENDING_FLAG_FALSE_TO_FALSE':
  baseline=HERE/'runs/prefix_natural_observer_correction'
  need((d/'final.ram').read_bytes()==(baseline/'final.ram').read_bytes(),'No-op full WRAM differs')
  aa=dict(x.split('\t',1)for x in(d/'final.state.tsv').read_text().splitlines());bb=dict(x.split('\t',1)for x in(baseline/'final.state.tsv').read_text().splitlines())
  need(aa==bb,'No-op final machine state differs')
 return dict(case=name,kind=cfg['kind'],fixture=fixture,status='SAVED_OBSERVATION_CHECKED',frames=result['frames'],nmi_pairs=len(vectors),window_instruction_samples=len(windows),window_nmi_hits=sum(r['window']=='true'for r in vectors.values()),forced_hits=sum(r['forced']=='true'for r in vectors.values()),nmi_unique_pcs=len(pcs),dma_positive_oam_reads=sum(oam.values()),selected_mdma_transfers=len(mdmas),hdma_enable_channel_records=len(hdmas),writes4200=len(writes4200),diagnostics=runtime['diagnostics'],max_observed_interrupt_wram_address=f'{max_address:05X}',intervention_state_changes=(changed if intervened else[]),limits=['HDMA register direction/B-bus target checked; a general future table-source bound is not inferred from register snapshots.','Only saved finite observations, not all instruction timing or global IRQ proof.'])
def main():
 p=argparse.ArgumentParser();p.add_argument('cases',nargs='+');p.add_argument('--output',type=Path);a=p.parse_args();results=[run(n)for n in a.cases]
 text=json.dumps(dict(status='BOUNDED_SAVED_RUNTIME_CHECK',cases=results),indent=2)+'\n'
 if a.output:a.output.write_text(text)
 print(text)
if __name__=='__main__':main()
