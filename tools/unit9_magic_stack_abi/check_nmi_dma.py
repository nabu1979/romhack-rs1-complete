#!/usr/bin/env python3
"""Verify four actual NMI entry/RTI pairs and their concrete DMA work."""
import argparse,json,re
from pathlib import Path
from fixture import need,sha,build,STABLE
from run import PINS

def check(a):
 d=a.work;stable=a.stable.read_bytes();b,m=build(stable,a.original.read_bytes());ids=json.loads((d/'identity.json').read_text());res=json.loads((d/'result.json').read_text());t=(d/'abi.tsv').read_text();o=(d/'observer.lua').read_text()
 need((d/'probe.sfc').read_bytes()==b and sha(b)=='ea179ddfe44f1f0279f89426530138831c8ac9b31681f18a83612ae13c9d44b9','v2 unchanged');need(ids['exit_code']==0 and ids['diagnostic_count']==0 and not(d/'runner.log').read_text(),'clean runtime')
 for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((d/f).read_bytes())==ids[k]['sha256'],k+' hash')
 need(ids['observer']['sha256']=='95f9d4fd535569840b3736d92d64eca9ed55f91a16c9fb7a18b2018cd66fa2f0','executed observer pin')
 for k in ['core','runner']:need(ids[k]['sha256']==PINS[k],k+' runtime pin')
 need(ids['state']['sha256']=='45cdbaff77a484855e50eadf4c17265b13e8865b0052a80226d9737715c062c4','natural entry state');need(ids['compatibility']['setup_game_writes']==0 and 'emu.write'not in o and 'emu.setState'not in o,'no game/CPU writes')
 need(res==dict(result='NMI_DMA_NONOVERLAP_OBSERVED_NORMAL_RETURN',frames=4,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=1972,nmi=4,irq=0,pumps=4,calls=32,thunk_returns=32,services=16),'normal bounded result')
 e=[(int(n),int(c),int(s,16))for n,c,s in re.findall(r'NMI_ENTRY\tseq=(\d+)\tmaster=(\d+)\tcpu_cycles=\d+\tsp=([0-9A-F]+)',t)]
 rt=[(int(n),int(c),int(el),int(s,16),target)for n,c,el,s,target in re.findall(r'NMI_RTI\tseq=(\d+)\tmaster=(\d+)\telapsed=(\d+)\tsp=([0-9A-F]+)\ttarget=([0-9A-F]+)',t)]
 after=[(int(n),int(c),int(el),int(s,16),pc)for n,c,el,s,pc in re.findall(r'NMI_AFTER_RTI\tseq=(\d+)\tmaster=(\d+)\tduration=(\d+)\tsp=([0-9A-F]+)\tpc=([0-9A-F:]+)',t)]
 need(len(e)==len(rt)==len(after)==4,'four complete pairs')
 for i,(entry,rti,out)in enumerate(zip(e,rt,after),1):
  need(entry[0]==rti[0]==out[0]==i and entry[1]<rti[1]<out[1],'ordered pair')
  need(rti[2]==rti[1]-entry[1] and out[2]==out[1]-entry[1],'clock intervals')
  need(entry[2]==rti[3]==0x1ec7 and out[3]==0x1ecb,'software restore then hardware4-byte pop')
  need(rti[4]=='00893E' and out[4]=='00:893E','actual native return target')
  if i<4:need(out[1]<e[i][1],'nonoverlap before next entry')
 periods=[e[i+1][1]-e[i][1]for i in range(3)];durations=[z[2]for z in after];need(periods==[357356,357364,357386]and durations==[7440,7448,7440,7440],'saved masterclock ledger')
 need(max(durations)<min(periods),'bounded time gap')
 need(t.count('needNmi=false\tirqSource=0')==8,'no pending NMI/IRQ before/after each RTI')
 need(t.count('NMI_MODE\t1980=08\t1204=00\t1205=03')==4,'field mode guards')
 need('NMI_LEDGER_COUNTS\tentries=4\trti=4\tafter_rti=4\tdma_starts=4\tmaster_key=memoryManager.masterClock'in t,'masterclock count')
 # Selected MDMA channels only. Initial zero counters on unselected channels do not imply transfers.
 dma=re.findall(r'DMA_CHANNEL\tSTART_(\d+)\tchannel=(\d+)\tcontrol=([0-9A-F]+)\tbaddr=([0-9A-F]+)\tsource=([0-9A-F:]+)\tcount_raw=([0-9A-F]+)\tbytes=(\d+)',t)
 need(dma==[(str(i),'6','00','04','00:1A00','0220','544')for i in range(1,5)],'four fixed544-byte OAM DMAs')
 ctrl=re.findall(r'DMA_CONTROL_WRITE\taddress=([0-9A-F]+)\tvalue=([0-9A-F]+)\tmaster=\d+\tpc=[0-9A-F:]+\tnmi_depth=(\d+)',t)
 need(ctrl==[('00420C','00','1'),('00420B','00','1'),('00420B','40','1'),('00420C','03','1')]*4,'NMI DMA/HDMA control sequence')
 need('for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then'in o and '0x420b,0x420c'in o and '0x4300'in o,'all bank mirrors monitored')
 irq=[z for z in t.splitlines()if z.startswith('IRQ_STATE\t')];need(len(irq)==13 and all('enableHorizontalIrq=false'in z and 'enableVerticalIrq=false'in z and 'irqSource=0'in z for z in irq),'IRQ disabled inherited guard')
 need('all_mirror4200_writes=0\tpending_writes=0\t8020_writes=0\tgfx_header_writes=0'in t,'unchanged previous guard conditions')
 # Exact original handler and fixed OAM DMA routine, kept separate from measured timing.
 anchors=[(0x7fea,bytes.fromhex('8884')),(0x488,bytes.fromhex('08c22048e220c2108b0bda5a')),(0x4a0,bytes.fromhex('20ac847afa2babc220682840'))]
 for off,data in anchors:need(b[off:off+len(data)]==stable[off:off+len(data)]==data,'NMI source anchor')
 for lo,hi in [(0x488,0x64d),(0x2ac,0x2ef)]:need(b[lo:hi]==stable[lo:hi]==a.original.read_bytes()[lo:hi],'original NMI/transitive bytes')
 return dict(status='ACTUAL_INACTIVE_FOUR_PUMP_NMI_NONOVERLAP',stable_sha256=STABLE,probe_sha256=sha(b),runtime=res,nmi=dict(pairs=4,maximum_observed_nesting=1,clock='memoryManager.masterClock,includes DMA',entry_to_actual_post_RTI_master_cycles=durations,successive_entry_master_cycles=periods,maximum_duration=7448,minimum_entry_period=357356,minimum_comparison_margin=357356-7448,RTI_instruction_master_cycles=[out[1]-rti[1]for out,rti in zip(after,rt)],pending_NMI_before_after_RTI=False,hardware_frame_bytes=4),dma=dict(selected_channel=6,bytes_each=544,total_selected_bytes=2176,source='00:1A00',destination='OAMDATA2104',MDMA_mask='40',HDMA_control_each_NMI=['00','03'],unselected_initial_zero_counts='Recorded as raw0000;no65536-byte transfer occurred because these channels were not selected.'),source_crosscheck=dict(vector='00:FFEA→8488',software_frame='PHP+A16+DB+DP+X16+Y16=10 bytes',nested_calls='JSR84AC plus one further JSR=4 bytes under reviewedfield branch',one_nonoverlapping_NMI_extra_stack_bytes=18,field_branch='1980=08;fixed862E OAMsetup;no active dynamic descriptor path',distinction='18-byte source depth and actual no-overlap/timing are separate findings;this checker does not derive a universal cycle bound.'),limits=['8488 measurement begins after hardware entry frame push;reported duration includes RTI but is not the entireinterrupt latency.','Observed next-entry intervals can include delivery latency;complete depth1 entry→postRTI pairs andno pendingNMI establish non-overlap only in thisactualwindow.','IRQdisabled does not mask NMI.','Inactive graphicsindices2..5 andNPC cursorbit40 remain required;active six-NPC/fullscene requires newconditions.','MinimumSP1EB5 is bounded observation, not universal stack ownership or maximum depth.'],artifacts={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(d.iterdir())if f.is_file()and f.suffix in ['.json','.tsv','.lua','.log']})
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();v=check(a);a.output.write_text(json.dumps(v,indent=2)+'\n');print(v['status'])
if __name__=='__main__':main()
