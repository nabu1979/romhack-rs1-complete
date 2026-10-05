#!/usr/bin/env python3
"""Independent saved-evidence check. No emulator launch, no ROM/state writes."""
import argparse, csv, hashlib, json
from pathlib import Path

PINS={
 'rom':'e3cdbf8f925729f777985035da0491e833179dff7b74b3eaa2278bde1c816108',
 'state':'582555a7cd0b6bb09a47d2643cf95f496b97afb5644ea79964c637f7f08ed8da',
 'ram':'ed7eaac5a467d6d795eddd71821bd7a6eca3080248f054da13e528c5a136fa7c',
 'original':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b',
 'core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7',
 'runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96',
}
OPS=[
 (0xc0da,'PLD',1,5),(0xc0db,'PLB',1,4),(0xc0dc,'LDA_DP',2,3),
 (0xc0de,'BIT_IMM',2,2),(0xc0e0,'BEQ',2,2),(0xc0e2,'AND_IMM',2,2),
 (0xc0e4,'STA_DP',2,3),(0xc0e6,'LDA_ABS',3,4),(0xc0e9,'REP',2,3),
 (0xc0eb,'AND_DP',2,4),(0xc0ed,'TAX',1,2),(0xc0ee,'SEP',2,3),
 (0xc0f0,'LDA_ABSX',3,5),(0xc0f3,'AND_IMM',2,2),(0xc0f5,'ORA_DP',2,3),
 (0xc0f7,'STA_ABSX',3,5),(0xc0fa,'STZ_DP',2,3),(0xc0fc,'STZ_DP',2,3),
 (0xc0fe,'RTS',1,6),
]
REGS=['pc','a','x','y','ps','d','dbr','sp','emulation']
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def table(p,decimal):
 rows=list(csv.DictReader(p.open(),delimiter='\t'))
 return [{k:(v if k=='kind' else int(v,10 if k in decimal else 16))for k,v in r.items()}for r in rows]
def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);a=p.parse_args();root=a.work.resolve();d=root/'run'
 pre=json.loads((root/'preflight.json').read_text());runtime=json.loads((root/'runtime.json').read_text());result=json.loads((d/'result.json').read_text())
 for k,h in PINS.items():need(pre[k]['sha256']==h and sha(Path(pre[k]['path']))==h,'pinned input '+k)
 for k,v in pre.items():
  if isinstance(v,dict):need(sha(Path(v['path']))==v['sha256'] and Path(v['path']).stat().st_size==v['bytes'],'preflight file '+k)
 for k,v in runtime.items():
  if isinstance(v,dict):need(sha(d/k)==v['sha256'] and(d/k).stat().st_size==v['bytes'],'runtime file '+k)
 need(runtime['exit_code']==0 and runtime['process_timeout']is False and runtime['diagnostic_count']==0,'clean runtime')
 need(pre['frame_cap']==2 and pre['instruction_cap']==2048 and pre['runner_timeout_seconds']==30 and pre['process_timeout_seconds']==50,'fixed caps')
 need(pre['native_processes']==1 and pre['setup_writes']==0 and pre['input_calls']==0,'one unperturbed continuation')
 need(runtime['argv']==[pre['runner']['path'],str(d/'probe.sfc'),str(d/'observer.lua'),'30'],'native launch exact')
 need((d/'launch.once').read_text()=='One authorized native process. Do not retry.\n','one-shot marker')
 log=(d/'stdout.log').read_text()+(d/'stderr.log').read_text()
 need(not any(v in log for v in ['Uninitialized memory read','LuaException','stack traceback','Script failed','assertion failed']),'diagnostics')
 observer=(d/'observer.lua').read_text()
 need(observer==(root/'tools/observe.lua').read_text(),'checked observer matches run')
 need('emu.write' not in observer and 'emu.setInput' not in observer and observer.count('capture.capture(')==1 and observer.count('emu.loadSavestate(')==1,'observer read-only/single capture')
 need(result==dict(result='NATIVE_CALLER_CLEANUP_RETURN',frames=0,input_polls=0,exec_callbacks=19,writes=4,setup_writes=0,input_calls=0),'native terminal result')
 rom=Path(pre['rom']['path']).read_bytes();original=Path(pre['original']['path']).read_bytes()
 source=bytes.fromhex('2baba5fd8940f01a290385fdadf915c220250daae220bd3e1429fc05fd9d3e1464fd64f660')
 need(rom[0xc0da:0xc0ff]==original[0xc0da:0xc0ff]==source,'byte-identical original epilogue')
 entry=(d/'entry.ram').read_bytes();final=(d/'final.ram').read_bytes()
 need(entry==Path(pre['ram']['path']).read_bytes() and len(entry)==len(final)==0x20000,'exact restored whole WRAM')
 trace=table(d/'instructions.tsv',{'index','emulation','cycles','need_nmi','irq_source'})
 journal=table(d/'writes.tsv',{'index'})
 need(len(trace)==20 and [x['index']for x in trace]==list(range(20)),'all CPU boundaries')
 need([x['kind']for x in trace]==['restore']+['exec']*19,'restore and native execution sequence')
 need([x['pc']for x in trace]==[0x10000+x[0]for x in OPS]+[0x1bec9],'no interrupt/game-loop/body instructions')
 need(all(x['need_nmi']==0 and x['irq_source']==0 and x['emulation']==0 for x in trace),'no pending interrupt at sampled boundaries')
 need({k:trace[0][k]for k in REGS}==dict(pc=0x1c0da,a=0xffff,x=0x1ce,y=0,ps=0x22,d=0x1200,dbr=0,sp=0x1f14,emulation=0),'exact initial CPU')
 need(entry[0x1f14:0x1f20]==bytes.fromhex('01001801c8be0018014c8101'),'original caller stack')
 need(entry[0x1444]==4 and entry[0x15f9]==6 and entry[0x180d:0x180f]==b'\xff\x00','observed actor and mask')
 memory=bytearray(entry);expected_writes=[];s={k:trace[0][k]for k in REGS}
 def word(addr):return memory[addr]|memory[addr+1]<<8
 def nz(value,width):s['ps']=(s['ps']&~0x82)|(0x80 if value&(1<<(width-1)) else 0)|(2 if value==0 else 0)
 def accumulator(value,width):
  value&=(1<<width)-1;s['a']=((s['a']&0xff00)|value)if width==8 else value;nz(value,width)
 def write(addr,value,op,next_pc):
  expected_writes.append(dict(index=len(expected_writes)+1,address=addr,before=memory[addr],after=value,opcode_pc=0x10000+op,reported_pc=next_pc));memory[addr]=value
 for i,(op,name,size,cycles) in enumerate(OPS):
  need({k:trace[i][k]for k in REGS}==s,'register state before '+hex(op))
  width=8 if s['ps']&0x20 else 16;mask=(1<<width)-1;next_pc=0x10000+op+size
  operand=rom[op+1]if size>1 else 0;absolute=(rom[op+1]|rom[op+2]<<8)if size==3 else 0
  if name=='PLD':s['d']=word(s['sp']+1);s['sp']+=2;nz(s['d'],16)
  elif name=='PLB':s['dbr']=memory[s['sp']+1];s['sp']+=1;nz(s['dbr'],8)
  elif name=='LDA_DP':accumulator(memory[s['d']+operand],width)
  elif name=='BIT_IMM':s['ps']=(s['ps']&~2)|(2 if(s['a']&operand)==0 else 0)
  elif name=='BEQ':need(not(s['ps']&2),'present facing branch falls through')
  elif name=='AND_IMM':accumulator(s['a']&operand,width)
  elif name=='STA_DP':write(s['d']+operand,s['a']&mask,op,next_pc)
  elif name=='LDA_ABS':need(s['dbr']==1 and absolute<0x2000,'DB01 WRAM mirror');accumulator(memory[absolute],width)
  elif name=='REP':s['ps']&=~operand
  elif name=='AND_DP':accumulator(s['a']&word(s['d']+operand),width)
  elif name=='TAX':s['x']=s['a']&(0xff if s['ps']&0x10 else 0xffff);nz(s['x'],8 if s['ps']&0x10 else 16)
  elif name=='SEP':s['ps']|=operand
  elif name=='LDA_ABSX':need(s['dbr']==1 and absolute+s['x']<0x2000,'indexed WRAM mirror');accumulator(memory[absolute+s['x']],width)
  elif name=='ORA_DP':accumulator(s['a']|memory[s['d']+operand],width)
  elif name=='STA_ABSX':write(absolute+s['x'],s['a']&mask,op,next_pc)
  elif name=='STZ_DP':write(s['d']+operand,0,op,next_pc)
  elif name=='RTS':next_pc=0x10000+word(s['sp']+1)+1;s['sp']+=2
  else:raise ValueError('unsupported source operation')
  s['pc']=next_pc
  need({k:trace[i+1][k]for k in REGS}==s,'original register/flags effect after '+hex(op))
  need(trace[i+1]['cycles']-trace[i]['cycles']==cycles,'CPU cycle delta '+hex(op))
 need(journal==expected_writes,'all native writers and no transient extra write')
 need(memory==final,'full WRAM write replay')
 changes=[{'address':i,'before':x,'after':y}for i,(x,y)in enumerate(zip(entry,final))if x!=y]
 need(changes==[dict(address=0x18fd,before=0xc0,after=0)],'whole WRAM change set')
 need(final[0x18f0:0x18f2]==b'\xd0\x02' and final[0x18f6]==0 and final[0x18fd]==0,'retained event ID versus cleared native state')
 need(final[0x10f9]==0x2d and final[0x1ff10:0x1ff12]==b'\0\0'and final[0x1600]==0 and final[0x128a]==0,'B8/B9, scope and dialogue')
 for actor in range(7,13):
  need(final[0x1400+actor]==0 and final[0x14ba+2*actor:0x14bc+2*actor]==b'\0\0' and final[0x14f8+2*actor:0x14fa+2*actor]==b'\0\0' and final[0x1127+2*actor:0x1129+2*actor]==b'\x80\x80','departed actor '+str(actor))
 need(final[0x101d:0x1099]==b'\xff'*124,'native post-loss inventory retained')
 report={
  'status':'PASS_ORIGINAL_NATIVE_CALLER_CLEANUP_ONLY',
  'rom_sha256':PINS['rom'],'original_sha256':PINS['original'],
  'input_state_sha256':PINS['state'],'input_ram_sha256':PINS['ram'],
  'final_state_sha256':sha(d/'final.mss'),'final_ram_sha256':sha(d/'final.ram'),
  'entry_cpu':{k:trace[0][k]for k in REGS},'final_cpu':s,
  'executed_instructions':len(OPS),'cpu_cycles':trace[-1]['cycles']-trace[0]['cycles'],
  'frames':0,'input_polls':0,'setup_writes':0,'input_calls':0,'game_update_instructions':0,
  'interrupt_instructions':0,'pending_nmi_or_irq_at_boundaries':0,
  'writes':expected_writes,'full_wram_changes':changes,
  'source_steps':[dict(pc=0x10000+pc,operation=op,size=size,cycles=cycles)for pc,op,size,cycles in OPS],
  'event_id_18f0':word(0x18f0),'request_valid_18f6':memory[0x18f6],'facing_state_18fd':memory[0x18fd],
  'actor':6,'actor_settings_1444_before':entry[0x1444],'actor_settings_1444_after':final[0x1444],
  'scope_released':True,'b8_b9_packed':final[0x10f9],'six_departed_unchanged':True,
  'all_other_wram_unchanged':True,'live_stack_unchanged':True,
  'limits':['accepted branch only','stop before 01:BEC9 executes','no field loop or whole-field quiescence','no refusal or revisit','no Unit7 state/filter changes','not stable-ROM adoption'],
 }
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
