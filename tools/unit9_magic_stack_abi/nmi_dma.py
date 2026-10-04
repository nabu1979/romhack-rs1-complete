#!/usr/bin/env python3
import argparse,json,os,subprocess
from pathlib import Path
from fixture import need,sha,build
from run import lua,PINS
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','state','guard_rom','core','runner','work']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(sha(a.state.read_bytes())=='45cdbaff77a484855e50eadf4c17265b13e8865b0052a80226d9737715c062c4','entry state identity');r=a.state.with_suffix('.ram').read_bytes();need(sha(r)=='d0c6693994857c175fb4c6ad899a9c760c0f57fd022a8dc5ebe8bb6afaf42636','entry RAM identity')
 for k in ['core','runner']:need(sha(getattr(a,k).read_bytes())==PINS[k],k+' pin')
 old=a.guard_rom.read_bytes();need(sha(old)=='a1945506cbaa1e57a844ef78abc52f98f07536e0b0ec15f18152ed66965905c7','guard ROM')
 new,m=build(a.stable.read_bytes(),a.original.read_bytes());dif=[i for i,(x,y)in enumerate(zip(old,new))if x!=y];need(set(dif)<=set(range(0x10ea6c,0x10ea87))|set(range(0x7fdc,0x7fe0)),'only unexecuted scene tail/checksum changed');need(old[0x10e100:0x10e400]==new[0x10e100:0x10e400]and old[0x114200:0x114400]==new[0x114200:0x114400],'bridge/layout compatibility');need(r[0x129b:0x12a1]==bytes.fromhex('00acc222d3c2'),'source/end compatibility')
 need(r[0x18020]==0 and r[0xff00:0xff10:2]==bytes([0x61]+[0]*7),'optional/gfx source conditions')
 stable=a.stable.read_bytes();original=a.original.read_bytes();segments=[(0x0,0x20),(0x8c6,0x970),(0x0484,0x0500),(0x815d,0x8180),(0x94cc,0x95cd),(0xc38d,0xc82d),(0xef27,0xef90)]
 for lo,hi in segments:need(new[lo:hi]==stable[lo:hi],'active source unchanged')
 need(new[0x10d000:0x10d137]==stable[0x10d000:0x10d137],'inherited21D000 source unchanged')
 need(new[0x0488]==0x08 and new[0x04ab]==0x40,'NMI entry and RTI anchors')
 need(new[0xc3a3:0xc3a5]==bytes.fromhex('8940') and new[0xef43:0xef45]==bytes.fromhex('f00f'),'bounded callback instruction anchors')
 d=a.work.resolve();d.mkdir();(d/'home').mkdir();rom=d/'probe.sfc';rom.write_bytes(new);obs=d/'observer.lua';obs.write_bytes(Path(__file__).with_name('nmi_dma.lua').read_bytes());job=d/'job.lua';job.write_text('return '+lua(dict(output=str(d),state=str(a.state.resolve()),labels=m['scene_labels'],words=m['local_words'],resume=m['bridge_labels']['resume_jump']))+'\n')
 ids={k:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for k,f in {'rom':rom,'guard_rom':a.guard_rom,'state':a.state,'state_ram':a.state.with_suffix('.ram'),'core':a.core,'runner':a.runner,'observer':obs,'job':job}.items()};ids['source_spans']=[dict(file_start=lo,file_end_exclusive=hi,sha256=sha(new[lo:hi]))for lo,hi in segments+[(0x10d000,0x10d137)]];ids['compatibility']=dict(changed_offsets=dif,bridge_identical=True,event_layout_identical=True,saved_entry='21:E100',saved_source='22:C2AC-C2D3',setup_game_writes=0,scene_tail_not_previously_executed=True)
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(job))
 q=subprocess.run([str(a.runner.resolve()),str(rom),str(obs),'45'],env=env,capture_output=True,text=True,timeout=60);log=q.stdout+q.stderr;(d/'runner.log').write_text(log);ids.update(exit_code=q.returncode,diagnostic_count=log.count('Uninitialized memory read'));(d/'identity.json').write_text(json.dumps(ids,indent=2)+'\n');(d/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps(ids));print((d/'result.json').read_text()if(d/'result.json').exists()else'FAIL_NO_RESULT');need(q.returncode==0,'runtime timeout/FAIL')
if __name__=='__main__':main()
