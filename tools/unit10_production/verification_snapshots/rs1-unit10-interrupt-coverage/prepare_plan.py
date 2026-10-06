#!/usr/bin/env python3
"""Prepare a finite evidence plan; this script cannot launch an emulator."""
import hashlib,json
from pathlib import Path
from analyze_windows import ROOT,CAND,SHA,need,span

HERE=Path(__file__).resolve().parent
def identity(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def existing_fixture(run,name,sha_mss,sha_ram,entry,cap,stop):
    d=ROOT/'rs1-unit10-sheryl/runs'/run
    mss=d/(name+'.mss');ram=d/(name+'.ram')
    need(identity(mss)['sha256']==sha_mss,'MSS identity '+run+'/'+name)
    need(identity(ram)['sha256']==sha_ram,'RAM identity '+run+'/'+name)
    runtime=json.loads((d/'runtime.json').read_text());preflight=json.loads((d/'preflight.json').read_text())
    need(preflight['inputs']['rom']['sha256']==SHA,'Fixture ROM identity')
    for p in (mss,ram):need(runtime['files'][p.name]==identity(p)['sha256'],'Recorded input identity')
    return dict(status='EXISTING_BYTES_VERIFIED_RESTORE_NOT_RUN',state=identity(mss),ram=identity(ram),expected_entry=entry,frame_cap=cap,stop_before_pc=stop)

def main():
    b=CAND.read_bytes();need(hashlib.sha256(b).hexdigest()==SHA,'Candidate')
    fixtures={
      'prefix':existing_fixture('accept_v4','CONVERSATION_RETURN','295f8ec24e05991305e5d5f67503eeef37b72400b392a6d9b802da5a01baccc5','23a588bc697a47d43db2f0b25892a033e4e7a74f999c87d250832af28a503516','21B09B',64,'028000'),
      'post':existing_fixture('victory_v4','PRIVATE_RETURN','610ea59e043501097e408a5db593a44944a9bdb3d67ba7c359be3b8eac1daec9','156bd5657adca5bbf3f233519133eb3e89f075ff001f1cc7189ac591314b651b','21B0F9',256,'01C0DA'),
    }
    fixtures['prefix']['input_policy']='No input; native prestartup proceeds to stop.'
    fixtures['post']['input_policy']='Original published controller phase: restored absolute frame2092, battle846, A when (absolute frame - battle846) modulo45 is0 or1. Stop before field return.'
    combat=existing_fixture('victory_v4','after_combat_fixture','1a1e609965c065ddfee0ecbc2c95a2e02c062e30aeeb71da4fd24afa2b9839a2','e91f1f87177699a12d0a66043949bfac13b288380d888d6d19a81ff2030a67ef','MUST_VERIFY_CPU_AT_RESTORE',1200,'208640')
    sram=Path('/workspace/shared/rs1-song30-reset-load/target/final.sram')
    need(identity(sram)['sha256']=='130f59429e83052c02eb10e7f6ef0192eddce77df59f2b5807b4784c5065b1f1','SRAM identity')
    fixtures['cleanup']=dict(status='NOT_CAPTURED',prepare=combat,expected_entry='208640',frame_cap=2,stop_before_pc='02C006',input_policy='Preparation only: original victory controller phase, restored absolute frame1026 / battle846; no fixture writes. Local witness: no input.')
    fixtures['load']=dict(status='NOT_CAPTURED',prepare=dict(cold_boot_sram=identity(sram),frame_cap=340,stop_before_pc='208600',input_policy='Existing title LOAD controller recipe, stop at first preview before invalidation.'),expected_entry='208600',frame_cap=2,stop_before_pc='00879C')
    rows=[
      ('accepted_scope_first_clear','prefix',0x21b0ed,0x21b0f1,'8f10ff7f',None,'scope0004; fresh resolver rejected'),
      ('pending_before_armed','prefix',0x20824c,0x208250,'8f02ff7f',None,'pendingC7, armed0; pending music metadata rejected'),
      ('armed_commit','prefix',0x208252,0x208256,'8f07ff7f',None,'fully published pending metadata; native reader guards still required'),
      ('reader_m16_compare','prefix',0x2480c5,0x2480c8,'c9bc80',None,'successful final VM-return compare, M16/P must survive before BEQ'),
      ('startup_armed_clear','prefix',0x20874c,0x208750,'9f04ff7f',3,'FF07 becomes0 while saved armed1 remains on live stack'),
      ('active_before_consume','prefix',0x208481,0x208485,'8f06ff7f',None,'active identity complete but pendingC7 keeps consumers closed'),
      ('active_consume_commit','prefix',0x208487,0x20848b,'8f02ff7f',None,'pending becomes0, active metadata valid'),
      ('cleanup_early_scratch','cleanup',0x20870c,0x208710,'9f00ff7f',15,'first scratch byte cleared while active metadata remains valid'),
      ('cleanup_identity_invalidate','cleanup',0x20870c,0x208710,'9f00ff7f',6,'FF06 becomes0; active metadata first invalidated'),
      ('post_scope_partial_publish','post',0x21b106,0x21b10a,'8f10ff7f',None,'scope5A00 could authorize wrong root if resolver reentered'),
      ('post_scope_first_clear','post',0x21b123,0x21b127,'8f10ff7f',None,'scope0003 rejects new resolver'),
      ('load_clear16_entry_abi','load',0x20870c,0x208710,'9f00ff7f',15,'actual LOAD caller ABI; naturally zero context, no injected transient values'),
      ('load_scope_first_clear','load',0x21b80c,0x21b810,'8f10ff7f',None,'actual LOAD scope-clear ABI; naturally zero context'),
    ]
    cases=[]
    for name,fixture,pc,after,hex_,x,purpose in rows:
        need(span(b,pc,len(bytes.fromhex(hex_)))==bytes.fromhex(hex_),name+' instruction bytes')
        cases.append(dict(name=name,fixture=fixture,kind='SIMULATED_PENDING_NMI_NOT_NATURAL',force_before_pc=f'{pc:06X}',instruction_hex=hex_,required_x=x,required_occurrence=1,expected_stacked_return_pc=f'{after:06X}',purpose=purpose))
    natural=[dict(name=f+'_natural',fixture=f,kind='NATURAL_NO_STATE_WRITES')for f in fixtures]
    noop=dict(cases[0],name='prefix_noop_pending',kind='NOOP_PENDING_FLAG_FALSE_TO_FALSE')
    result=dict(status='PREPARED_PLAN_NOT_EXECUTED',candidate=identity(CAND),emulator_launches=0,
        current_rom_window_interrupt_hits=0,fixtures=fixtures,simulated_cases=cases,natural_controls=natural,noop_control=noop,
        total_planned_local_observations=len(cases)+len(natural)+1,
        required_prepare_passes=2,
        only_simulated_field_change={'cpu.needNmi':'false -> true, once, exactly before planned instruction'},
        preconditions=['Parent confirms matched-reset pair finished before any launch.',
          'Current pinned core/runner identity checked; source MSS/paired RAM/current ROM identity and restored CPU verified.',
          'Native NMI hardware enable must be true; no pending NMI and nmiFlagCounter=0. Missing state fields or disabled NMI are blockers for this proposed witness, not permission to override hardware.',
          'No ROM/game RAM/PC/P/I/IRQ timer/IRQ enable modifications.',
          'Cleanup/load source snapshots do not yet exist; capture and verify them, never synthesize a PC or frame.'],
        evidence=['Actual hardware vector read and post-instruction stacked return PC; exactly one planned forced hit.',
          'Full A/X/Y/P/DP/DB/SP and live stack restored at actual post-RTI instruction.',
          'No protected CPU/DMA access or VM/event/lifecycle/award reentry during interrupt.',
          'Current H/V IRQ enable, pending source, I and all-mirror4200 writes across exact windows.',
          'Natural semantic continuation and expected legitimate input/countdown differences, with raw diagnostics retained.'],
        stop_policy='One bounded pass per listed case. Stop at first mismatch, pending collision, unexpected IRQ-window ownership, unsupported field, return mismatch, observer failure, or cap. Zero/outside-window hits are INCONCLUSIVE, not coverage. No automatic retries, target shifts, hardware changes, or cap extension.',
        coverage_limit='13 representatives of distinct transition/ABI classes, not all instruction-boundary runtime coverage. Static NMI composition and all store-prefix metadata enumeration are separate evidence.')
    (HERE/'finite-plan.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:result[k]for k in ['status','emulator_launches','current_rom_window_interrupt_hits','total_planned_local_observations','required_prepare_passes']}))
if __name__=='__main__':main()
