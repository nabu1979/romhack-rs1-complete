#!/usr/bin/env python3
"""Saved source-conditioned IRQ/pending window, not full-scene safety."""
import argparse,json,re
from pathlib import Path
from fixture import build,sha,need,STABLE,ORIGINAL
from run import PINS

def check(a):
 stable=a.stable.read_bytes();original=a.original.read_bytes();b,m=build(stable,original);d=a.work;ids=json.loads((d/'identity.json').read_text());res=json.loads((d/'result.json').read_text());trace=(d/'abi.tsv').read_text();obs=(d/'observer.lua').read_text()
 need(ids['exit_code']==0 and ids['diagnostic_count']==0 and not(d/'runner.log').read_text(),'runtime clean')
 need(sha(b)=='ea179ddfe44f1f0279f89426530138831c8ac9b31681f18a83612ae13c9d44b9'and(d/'probe.sfc').read_bytes()==b,'v2 reproduction')
 for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:need(sha((d/f).read_bytes())==ids[k]['sha256'],k+' saved integrity')
 need(ids['observer']['sha256']=='c8507dfd9ac2c541d9b65180e3d8952fdc1991f5f5c0819f8c1dabfe6c06983d','executed observer pin')
 for k in ['core','runner']:need(ids[k]['sha256']==PINS[k],k+' input pin')
 need(ids['state']['sha256']=='45cdbaff77a484855e50eadf4c17265b13e8865b0052a80226d9737715c062c4'and ids['state_ram']['sha256']=='d0c6693994857c175fb4c6ad899a9c760c0f57fd022a8dc5ebe8bb6afaf42636','entry lineage')
 need(ids['compatibility']['setup_game_writes']==0,'no game setup writes')
 need('emu.write'not in obs and 'emu.setState'not in obs,'read-only observer')
 need("for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then"in obs and "local address=bank*0x10000+0x4200"in obs,'all128 4200 mirrors')
 need(obs.count('0,0xffffff')==2 and 'emu.removeMemoryCallback(cb'in obs,'only restore-time global callback')
 need(res==dict(result='IRQ_DISABLED_PENDING_OBSERVED_NORMAL_RETURN',frames=4,observed_min_sp=0x1eb5,stack_write_min=0x1eb5,stack_write_max=0x1f0d,stack_writes=1972,nmi=4,irq=0,pumps=4,calls=32,thunk_returns=32,services=16),'bounded result')
 expected_pending='18F0:D0,18F1:02,18F6:00,18F7:00,180A:00,180B:00,15F9:06,15FD:12,11AD:00'
 irq=[x for x in trace.splitlines()if x.startswith('IRQ_STATE\t')];need(len(irq)==13,'13 boundary state samples')
 for x in irq:
  for token in ['internalRegisters.enableHorizontalIrq=false','internalRegisters.enableVerticalIrq=false','irqSource=0','8020=00','gfx=61020001000100060006001B007000EF','pending='+expected_pending]:need(token in x,'entry/live/return field '+token)
 need(not any(x.startswith(('NMITIMEN_WRITE\t','PENDING_WRITE\t','OPTIONAL_8020_WRITE\t','GFX_HEADER_WRITE\t','TRANSITIVE_BOUNDARY\t'))for x in trace.splitlines()),'no observed relevant writes/transitive contact/dispatch')
 count=[x for x in trace.splitlines()if x.startswith('SOURCE_CONDITION_COUNTS\t')];need(len(count)==1,'condition count')
 for token in ['irq_checks=13','all_mirror4200_writes=0','pending_writes=0','8020_writes=0','gfx_header_writes=0','inherited21D000_calls=0','contact_calls=0','dispatch_calls=0','gfx_samples=4','cursor_samples=16','pending_unchanged=true','gfx_unchanged=true']:need(token in count[0],token)
 ef=re.findall(r'EF27_ENTRY_INDEX\t([0-9A-F]{2})',trace);need(ef==['02','03','04','05'],'graphics service indices')
 selected=re.findall(r'EF27_SELECTED\tindex=([0-9A-F]{2})\tx=([0-9A-F]{4})\tdescriptor=([0-9A-F]{2})',trace);need(selected==[(f'{i:02X}',f'{2*i:04X}','00')for i in range(2,6)],'inactive selected graphics descriptors')
 cursors=re.findall(r'C38D_NORMALIZED_CURSOR\tactor=([0-9A-F]{2})\tx=([0-9A-F]{4})\tcursor=([0-9A-F]{2})',trace);normalized=list(range(0x15,0x1f))+list(range(6));need(cursors==[(f'{i:02X}',f'{i:04X}','40'if i>=0x15 else'C0')for i in normalized],'normalized cursor early returns')
 pre=re.findall(r'SERVICE\t\d+\tactor=([0-9A-F]{2})',trace);need(pre==[f'{i:02X}'for i in range(0x15,0x20)]+[f'{i:02X}'for i in range(1,6)],'pre-normalization service cursor')
 source=[]
 # Active bytes, including original collision hook difference and inherited helper.
 for lo,hi in [(0,0x20),(0x484,0x500),(0x88c,0x970),(0x815d,0x8180),(0x94cc,0x95cd),(0xc38d,0xc82d),(0xef27,0xef90),(0x10d000,0x10d137)]:
  need(b[lo:hi]==stable[lo:hi],'active callpath unchanged');cpu=((lo//0x8000)<<16)|(0x8000+lo%0x8000);source.append(dict(file_start=lo,file_end_exclusive=hi,cpu_start=f'{cpu>>16:02X}:{cpu&65535:04X}',sha256=sha(b[lo:hi]),matches_original=b[lo:hi]==original[lo:hi]))
 need(stable[0x94cc:0x94d0]==bytes.fromhex('5c00d021'),'inherited collision hook included')
 need(stable[0xc3a3:0xc3a7]==bytes.fromhex('8940d058'),'C3A3 BIT40 early branch anchor')
 need(stable[0xef43:0xef45]==bytes.fromhex('f00f'),'EF43 inactive branch anchor')
 return dict(status='BOUNDED_FOUR_PUMP_IRQ_DISABLED_PENDING_UNCHANGED',stable_sha256=STABLE,probe_sha256=sha(b),runtime=res,hardware_irq=dict(horizontal_enable=False,vertical_enable=False,state_samples=13,watched_NMITIMEN_mirrors=128,writes=0,pending_cpu_irq_source=0,observed_irq_entries=0),conditions=dict(optional_7F8020='00 throughout;0 writes',graphics_headers='61,00,00,00,00,00,00,00 throughout;0 writes',EF27_indices=ef,selected_descriptors=['00']*4,C38D_pre_normalization=pre,C38D_normalized=[f'{i:02X}'for i in normalized],cursor_flags=['40']*10+['C0']*6),pending=dict(bytes=expected_pending,writes=0,entry_live_return_identical=True,original_request_preserved='02D0',contact_entries=0,excluded_consumer_entries=0,inherited_21D000_entries=0),source_spans=source,measured_vs_static=dict(measured='Actual emulator H/V IRQ enables false at entry and13 boundaries;all1284200 mirrors monitored with0 writes;bounded normal return and specified guards/pending fields held.',conditional_bound='Initial H/V IRQ disabled plus no4200 enable writes and no reset/state mutation bounds hardware IRQ exclusion to this exact4-pump window. Cursorbit40 and inactive descriptor selections support the separate source audit only for this entry state.'),limits=['No active NPC opcode or target07..0C service executed;1F in the earlier trace was pre-normalization cursor, actualindex00.','Potential contact setters can overwrite the single pending slot on other eligible movement states; this case exercised none.','21:D000 bytes are included in unchanged active-source checks but this window did not execute that helper.','Observed minimumSP1EB5 remains bounded callback evidence, not worst-case depth or stack ownership.','IRQdisabled does not mask NMI;non-overlap of successive NMI frames is not established by these4 observations.','No second-sentinel/fullscene/route/timing proof;no stable adoption.'],artifacts={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(d.iterdir())if f.is_file()and f.suffix in ['.json','.tsv','.lua','.py','.log']})
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','work','output']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();v=check(a);a.output.write_text(json.dumps(v,indent=2)+'\n');print(v['status'])
if __name__=='__main__':main()
