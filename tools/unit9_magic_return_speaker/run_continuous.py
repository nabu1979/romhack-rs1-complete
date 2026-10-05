#!/usr/bin/env python3
"""One continuous unchanged-ROM run, reusing the verified two observers.

Only the pre-grant NPC_CALL state is loaded. A real SNES execution callback
hands observation from the nine-route component to the later-actor component.
"""
from pathlib import Path
import argparse,json,os,subprocess
from capture_seam import lua,syntax,PINS
from tail_fixture import sha,need
ROM='5bf9ac8ee48a03452281a1fb88760154df3ae1348d39fcce2df143aae35332bb'
NINE_OBSERVER='ff675b9e5400c3950883a6e62cc3ed3e81afa6820c27f115a8e33e5d224bd1a7'
TAIL_OBSERVER='39c2a8fe7de8ab9f8b04e7748886e6e90f51e5c35d739bc2ee30444167dc2292'
def replace(s,old,new):
 need(s.count(old)==1,'unique observer splice '+old[:45]);return s.replace(old,new)
def combine(nine,tail):
 need(sha(nine.encode())==NINE_OBSERVER and sha(tail.encode())==TAIL_OBSERVER,'reviewed observer sources')
 start=nine.index('{result=tag,terminal_phase=endedPhase,');end=nine.index("})..'\\n'",start)+1
 metrics=nine[start:end].replace('result=tag','result="PASS_CONTINUOUS_NINE_PREFIX"').replace('terminal_phase=endedPhase','terminal_phase="tail"')
 nine=nine.replace("'/trace.tsv'","'/prefix.trace.tsv'").replace('==c.frame_bytes','==c.nine_frame_bytes')
 handoff='''
cb(0x00a0a5,function()
 if phase~='tail'or r(0x129e)~=0x22 or rw(0x129c)~=0xca41 then return end
 local s=state()
 if not need(s['cpu.sp']==0x1f0d and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and rw(0x129f)==0xca83 and r(0x129b)==0,'CONTINUOUS_UNFETCHED_BOUNDARY')then return end
 if not need(grantWrites==18 and raw(0x101d,124)==source.granted and rw(0x100b)==0x301c and rw(0x112b)==0x301c and r(0x10fc)==3 and r(0x10f9)==0x2d and rw(0x1ff10)==0x215a,'CONTINUOUS_GRANTED_BOUNDARY')then return end
 H.prefix=METRICS
 record('CONTINUOUS_PREFIX_HANDOFF');output('prefix-result.json',json(H.prefix)..'\\n')
 phase='done';trace:close();H.startTail(source.granted)
end)
H.fail=finish
'''.replace('METRICS',metrics)
 nine=replace(nine,'local load;load=add(function()',handoff+'\nlocal load;load=add(function()')
 # The second observer starts at the same live callback; no state load or RAM write.
 tail=tail.replace("'/trace.tsv'","'/tail.trace.tsv'").replace("'restore'","'waiting'")
 cut=tail.index('local load;load=add(function()');oldload=tail[cut:]
 begin=oldload.index(' local s=emu.getState();');stop=oldload.index(" inventory=raw(0x101d,124)")
 cpu_guard=oldload[begin:stop]
 init='''
H.startTail=function(granted)
 depth=depth+1 -- Called only from the checked SNES00:A0A5 callback above.
 local ok,err=pcall(function()
 H.fail=finish
 CPU_GUARD
 inventory=raw(0x101d,124)
 if not need(inventory==granted,'CONTINUOUS_INVENTORY_HANDOFF')or not protected(0x301c)then return end
 nextPhase('prefix');record('CONTINUOUS_POST_NINE_TAIL_ENTRY')
 end)
 if not ok then trace:write('LUA_ERROR\\t'..tostring(err)..'\\n');trace:flush();finish('FAIL_CONTINUOUS_HANDOFF')end
 depth=depth-1
end
'''.replace('CPU_GUARD',cpu_guard)
 tail=tail[:cut]+init
 tail=replace(tail,'frames=frame,actor_updates=updates','frames=frame,total_frames=H.prefix.frames+frame,continuous=true,actor_updates=updates')
 tail=tail.replace('PASS_ACTOR06_TEXT_STEP_EXIT_VISUAL_REVIEW_PENDING','PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING')
 combined='local H={}\n'+'do\n'+nine+'\nend\ndo\n'+tail+'\nend\n'+'''local total=0
emu.addEventCallback(function()
 total=total+1
 if total>1565 and H.fail then H.fail('FAIL_CONTINUOUS_TOTAL_FRAME_CAP')end
end,emu.eventType.endFrame)
'''
 need(combined.count('emu.loadSavestate(')==1 and 'emu.createSavestate' not in combined,'single initial load/shared terminal capture')
 return combined
def main():
 p=argparse.ArgumentParser()
 for n in ['rom','state','reference_ram','destination_reference','core','runner','nine_observer','nine_build','tail_build','work']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 p.add_argument('--prepare-only',action='store_true');a=p.parse_args();here=Path(__file__).parent
 need(sha(a.rom.read_bytes())==ROM,'unchanged latest ROM')
 for n in ['state','reference_ram','core','runner']:need(sha(getattr(a,n).read_bytes())==PINS[n],n+' identity')
 n=json.loads(a.nine_build.read_text());t=json.loads(a.tail_build.read_text())
 need(n['sha256']==PINS['rom'] and t['sha256']==ROM and t['parent_sha256']==n['sha256'],'build lineage')
 dest=a.destination_reference.read_bytes();need(sha(dest)=='fc7a820b4ce39cdc7d594812c009952ba6de5803cdf19bbf9cd9693a5dc03916','destination reference')
 out=a.work.resolve();out.mkdir(parents=True,exist_ok=False);(out/'home').mkdir()
 observer=out/'observe.lua';observer.write_text(combine(a.nine_observer.read_text(),(here/'observe_tail.lua').read_text()))
 (out/'capture.lua').write_bytes((here/'capture.lua').read_bytes());rom=out/'probe.sfc';rom.write_bytes(a.rom.read_bytes())
 actors=n['actors'];f=bytes.fromhex(n['frame_hex'])
 for actor in actors:
  i=actor['actor']-7;actor['total_tiles']=sum(v&15 for v in actor['approach']+actor['departure']);R=int.from_bytes(f[7+3*i:9+3*i],'little');actor['update_cap']=R+16*actor['total_tiles']+len(actor['approach'])+len(actor['departure'])+7
 c=dict(output=str(out),state=str(a.state.resolve()),reference_ram=str(a.reference_ram.resolve()),capture_helper=str(out/'capture.lua'),side='candidate',bridge=n['bridge_labels'],scene=n['scene_labels'],audio=n['audio_labels'],actors=actors,scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,nine_frame_hex=n['frame_hex'],G=t['gateway_labels'],L=t['actor_labels'],west=t['west'],west_hold=t['west_end']-5,frame_hex=t['frame_hex'],destination_actor06_hex=(dest[0x1133:0x1135]+dest[0x1444:0x1445]+dest[0x1463:0x1464]+dest[0x1488:0x148a]).hex())
 job=out/'job.lua';job.write_text('local c='+lua(c)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.nine_frame_bytes=bytes(c.nine_frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n')
 for path in [observer,job,out/'capture.lua']:syntax(path)
 files={key:getattr(a,key)for key in ['rom','state','reference_ram','destination_reference','core','runner','nine_observer','nine_build','tail_build']}|{'observer':observer,'job':job,'helper':out/'capture.lua','tail_observer':here/'observe_tail.lua','runner_source':Path(__file__)}
 meta=dict(inputs={key:dict(sha256=sha(path.read_bytes()),bytes=path.stat().st_size)for key,path in files.items()},ROM_edits=0,state_loads=1,intermediate_state_swaps=0,observer_game_writes=0,prefix_frame_cap=128,nine_update_cap=667,nine_frame_cap=669,tail_frame_cap=768,total_frame_cap=1565,runner_seconds=180,process_seconds=190)
 (out/'prepared.json').write_text(json.dumps(meta,indent=2)+'\n')
 if a.prepare_only:print(json.dumps({'prepared':str(out),'ROM_sha256':ROM,'runtime_started':False}));return
 env=os.environ|dict(LD_LIBRARY_PATH=str(a.core.resolve().parent),RS1_MESEN_HOME=str(out/'home'),RS1_MAGIC_JOB=str(job))
 try:q=subprocess.run([str(a.runner.resolve()),str(rom),str(observer),'180'],env=env,text=True,capture_output=True,timeout=190);log=q.stdout+q.stderr;meta['exit_code']=q.returncode
 except subprocess.TimeoutExpired as e:
  def txt(v):return v.decode(errors='replace')if isinstance(v,bytes)else(v or'')
  log=txt(e.stdout)+txt(e.stderr)+'\nPROCESS_TIMEOUT\n';meta['exit_code']=124
 (out/'runner.log').write_text(log);meta['diagnostics']=log.count('Uninitialized memory read');(out/'identity.json').write_text(json.dumps(meta,indent=2)+'\n')
 need(meta['exit_code']==0 and meta['diagnostics']==0 and(out/'result.json').exists(),'terminal/process failure');result=json.loads((out/'result.json').read_text());print(json.dumps(result),flush=True)
 need(result['result']=='PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING','continuous functional failure');need(sha(a.rom.read_bytes())==ROM,'input ROM unchanged')
if __name__=='__main__':main()
