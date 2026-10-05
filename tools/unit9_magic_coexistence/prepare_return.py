#!/usr/bin/env python3
"""Prepare the inherited continuous observer plus a bounded delegation ledger."""
import argparse,importlib.util,json,sys,subprocess
from pathlib import Path
from fixture import sha,need
p=argparse.ArgumentParser()
for n in ['rom','state','reference_ram','destination_reference','nine_observer','nine_build','tail_build','return_tools','work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
a=p.parse_args();sys.path.insert(0,str(a.return_tools.resolve()));spec=importlib.util.spec_from_file_location('inherited_continuous',a.return_tools/'run_continuous.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
need(sha(a.rom.read_bytes())=='2096b6b17a66c508ab5f309811c22620d76ab3a1a39634990dba59f54272a802','candidate')
for k in ['state','reference_ram']:need(sha(getattr(a,k).read_bytes())==old.PINS[k],'pin '+k)
n=json.loads(a.nine_build.read_text());t=json.loads(a.tail_build.read_text());need(n['sha256']==old.PINS['rom']and t['sha256']==old.ROM and t['parent_sha256']==n['sha256'],'historical builder lineage')
dest=a.destination_reference.read_bytes();need(sha(dest)=='fc7a820b4ce39cdc7d594812c009952ba6de5803cdf19bbf9cd9693a5dc03916','destination pin')
d=a.work.resolve();d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir();(d/'probe.sfc').write_bytes(a.rom.read_bytes())
observer=old.combine(a.nine_observer.read_text(),(a.return_tools/'observe_tail.lua').read_text())+'\n'+Path(__file__).with_name('delegation.lua').read_text();(d/'observe.lua').write_text(observer);(d/'capture.lua').write_bytes((a.return_tools/'capture.lua').read_bytes())
actors=n['actors'];f=bytes.fromhex(n['frame_hex'])
for actor in actors:
 i=actor['actor']-7;actor['total_tiles']=sum(v&15 for v in actor['approach']+actor['departure']);R=int.from_bytes(f[7+3*i:9+3*i],'little');actor['update_cap']=R+16*actor['total_tiles']+len(actor['approach'])+len(actor['departure'])+7
c=dict(output=str(d),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(d/'capture.lua'),side='candidate',bridge=n['bridge_labels'],scene=n['scene_labels'],audio=n['audio_labels'],actors=actors,scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,nine_frame_hex=n['frame_hex'],G=t['gateway_labels'],L=t['actor_labels'],west=t['west'],west_hold=t['west_end']-5,frame_hex=t['frame_hex'],destination_actor06_hex=(dest[0x1133:0x1135]+dest[0x1444:0x1445]+dest[0x1463:0x1464]+dest[0x1488:0x148a]).hex())
(d/'job.lua').write_text('local c='+old.lua(c)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.nine_frame_bytes=bytes(c.nine_frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n')
for f in ['observe.lua','capture.lua','job.lua']:subprocess.run(['texluac','-p',str(d/f)],check=True)
print(json.dumps(dict(prepared=str(d),runtime_started=False,frame_cap=1565,runner_seconds=180,process_seconds=190)))
