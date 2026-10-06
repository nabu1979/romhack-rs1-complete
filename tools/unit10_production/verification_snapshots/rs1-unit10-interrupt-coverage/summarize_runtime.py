#!/usr/bin/env python3
"""Aggregate the finite saved matrix and account for every terminal WRAM delta."""
from pathlib import Path
import collections,hashlib,json
from analyze_windows import need
from check_runtime import HERE,PROTECTED,fields,run

BASE={'prefix':'prefix_natural_observer_correction','cleanup':'cleanup_natural','post':'post_natural','load':'load_natural'}
def state(d):return dict(x.split('\t',1)for x in(d/'final.state.tsv').read_text().splitlines())
def main():
 plan=json.loads((HERE/'finite-plan.json').read_text())
 names=list(BASE.values())+['prefix_noop_pending']+[x['name']for x in plan['simulated_cases']]
 checked=[run(n)for n in names];comparisons=[];durations=[];handler_pcs=set();banks=set();observer_versions={}
 for name in names:
  d=HERE/'runs'/name;meta=json.loads((d/'preflight.json').read_text());observer_versions[name]=meta['inputs']['observer']['sha256']
  vectors={};returns={}
  for line in(d/'events.tsv').read_text().splitlines():
   c=line.split('\t');f=fields(c[2:])
   if c[1]=='VECTOR':vectors[f['id']]=f
   elif c[1]=='IRQ_RETURN':returns[f['id']]=f
  durations.extend(int(returns[k]['master'])-int(v['master'])for k,v in vectors.items())
  for line in(d/'interrupt_code.tsv').read_text().splitlines():handler_pcs.add(line.split('\t')[1])
  for line in(d/'hardware.tsv').read_text().splitlines():
   c=line.split('\t')
   if c[1]=='DMA'and c[2]=='MDMA_START':banks.add(bytes.fromhex(fields(c[3:])['regs'])[4])
  cfg=meta['config']
  if cfg['kind']!='SIMULATED_PENDING_NMI_NOT_NATURAL':continue
  baseline=HERE/'runs'/BASE[cfg['fixture']];a=(baseline/'final.ram').read_bytes();b=(d/'final.ram').read_bytes();ss=state(d);bs=state(baseline)
  cpu_fields=['cpu.'+x for x in ['a','x','y','ps','d','dbr','sp','k','pc','emulationMode','needNmi','irqSource','nmiFlagCounter','irqLock','prevIrqSource','waiOver']]
  need(all(ss[k]==bs[k]for k in cpu_fields),'Terminal CPU differs '+name)
  for lo,hi in PROTECTED:need(a[lo:hi+1]==b[lo:hi+1],'Terminal protected projection differs '+name)
  sp=int(ss['cpu.sp']);need(int(bs['cpu.sp'])==sp,'Terminal SP differs')
  need(a[sp+1:0x2000]==b[sp+1:0x2000],'Terminal live stack differs')
  writes={}
  for line in(d/'interrupt_access.tsv').read_text().splitlines():
   z=line.split('\t');addr=int(z[2],16)
   if 0x7e0000<=addr<=0x7fffff:addr-=0x7e0000
   if z[1]=='write':writes[addr]=dict(pc=z[4],value=int(z[3],16))
  diffs=[]
  for addr,(old,new)in enumerate(zip(a,b)):
   if old==new:continue
   if 0x1e00<=addr<=sp:kind='popped_or_free_stack_at_or_below_terminal_SP';writer=None
   elif addr==0x12f5 and writes.get(addr)==dict(pc='008565',value=new)and new==(old-1)&255:kind='one_extra_native_time_countdown_decrement';writer='008565'
   elif addr==0x1217 and writes.get(addr)==dict(pc='0082C3',value=new)and old==0x30 and new==0x2f:kind='one_extra_native_input_repeat_countdown_decrement';writer='0082C3'
   else:raise ValueError('Unclassified terminal delta '+name+f' {addr:05X}: {old:02X}->{new:02X}')
   observed=writes.get(addr)
   diffs.append(dict(address=f'{addr:05X}',control=f'{old:02X}',simulated=f'{new:02X}',classification=kind,observed_nmi_writer=writer,
     exact_last_writer=('unobserved; mainline stack writes were not exhaustively traced'if writer is None else'not asserted from a global write trace; the named native NMI write was observed and matches the terminal value'),
     observed_interrupt_write=(dict(pc=observed['pc'],value=f"{observed['value']:02X}",matches_final_value=observed['value']==new)if observed else None),
     reason=('Address is at or below equal terminal SP and outside the validated live stack/protected projection; no full-WRAM equality or complete last-writer claim.'if writer is None else'Exactly one additional native decrement; source instruction and actual access log agree with the terminal byte.')))
  comparisons.append(dict(case=name,natural_control=BASE[cfg['fixture']],terminal_cpu_equal_excluding_elapsed_cycles=True,terminal_live_stack_equal=True,terminal_protected_projection_equal=True,all_terminal_wram_differences=diffs))
 need(len(checked)==18 and sum(x['forced_hits']for x in checked)==13,'Finite matrix size/hits')
 static=json.loads((HERE/'static-evidence.json').read_text());static_pcs={x['pc']for x in static['nmi_graph']['instructions']}
 need(handler_pcs<=static_pcs,'Executed NMI PC outside original-byte-verified static graph')
 need(all(x['diagnostics']==0 for x in checked),'Unexpected diagnostics')
 runtime_paths=sorted((HERE/'runs').glob('*/runtime.json'))
 need(len(runtime_paths)==22,'Unexpected emulator-launch inventory')
 need(all(json.loads(p.read_text())['diagnostics']==0 for p in runtime_paths),'Diagnostic in preparation/retained attempt')
 need(banks<={0,0x7e,0x7f},'Additional DMA bank needs mapping review')
 result=dict(status='PASS_BOUNDED_CURRENT_CANDIDATE_REPRESENTATIVE_NMI_WITH_STATIC_COMPOSITION',
   cases=checked,total_cases=18,simulated_cases=13,natural_controls=4,noop_controls=1,
   actual_emulator_launches=22,completed_observation_runs=18,successful_preparation_runs=2,retained_failed_observer_attempts=2,total_diagnostics_all22_launches=0,
   actual_forced_window_hits=13,natural_window_hits=sum(x['window_nmi_hits']for x in checked if x['kind']=='NATURAL_NO_STATE_WRITES'),
   total_matched_nmi_returns=sum(x['nmi_pairs']for x in checked),
   total_window_instruction_samples=sum(x['window_instruction_samples']for x in checked),
   diagnostics=sum(x['diagnostics']for x in checked),irq_entries=0,all_observed_changed_windows_irq_disabled_and_not_pending=True,
   all_candidate_instructions_match_source_and_native_NMI_original=True,
   native_nmi_runtime_unique_pcs=len(handler_pcs),native_nmi_runtime_pcs=sorted(handler_pcs),
   vector_read_to_post_RTI_master_clock_range=[min(durations),max(durations)],
   observed_selected_mdma_source_banks=[f'{x:02X}'for x in sorted(banks)],
   noop_full_wram_and_exposed_machine_state_equal=True,
   terminal_comparisons=comparisons,
   terminal_difference_accounting=dict(unclassified_address_count=0,unexplained_protected_difference_count=0,nonlive_stack_exact_last_writers='not exhaustively observed',claim='Bounded protected-projection equivalence with classified non-live stack residue, not complete whole-WRAM last-writer attribution.'),
   observer_versions=observer_versions,
   retained_observer_failures=[dict(case='prefix_natural',status='FAIL_FIRST_EXEC_PC',frames=0,correction='Approved exact restored PHP postcondition; no CPU repair.'),dict(case='prepare_cleanup',status='FAIL_UNSUPPORTED_RESTORE_ENTRY_OPCODE',frames=0,correction='Approved native LDA/real-NMI/RTI entry model; same existing input and bounds.')],
   preparations=[dict(case='prepare_cleanup_entry_correction',frames=990,diagnostics=0,extra_setup_RAM_or_CPU_writes=0),dict(case='prepare_load',frames=307,diagnostics=0,extra_setup_RAM_or_CPU_writes=0)],
   scope_limits=['13 simulated pending-NMI witnesses, not naturally timed window hits. Natural window hits remain0.',
     'Source composition covers CPU-side nonaccess/non-reentry at remaining instruction boundaries; actual hardware conditions are bounded to these fixtures.',
     'No general IRQ handler matrix or global free-RAM/interrupt-safety proof. IRQ was excluded at observed changed windows; not forced.',
     'LOAD starts with naturally zero transient state; no forged active LOAD context was introduced.',
     'Old run observer snapshots remain immutable. Saved raw DMA callback addresses in7E/7F were normalized offline; subsequent observers logged both normalized offsets and raw addresses.',
     'Hardware bus-write callback PC can be post-operand CPU state; interrupt access PC is separately cached from instruction-start callbacks.',
     'MDMA source bounds, real OAM DMA callback positive controls and protected accesses were checked. HDMA direction/B-bus target was checked; this does not establish all future HDMA table source bounds.',
     'No product/canonical ROM/SRAM edits, no formal adoption/release or Unit10-wide PASS.'])
 (HERE/'aggregate-runtime-evidence.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:result[k]for k in ['status','total_cases','actual_forced_window_hits','natural_window_hits','total_matched_nmi_returns','total_window_instruction_samples','diagnostics','native_nmi_runtime_unique_pcs','vector_read_to_post_RTI_master_clock_range']},indent=2))
if __name__=='__main__':main()
