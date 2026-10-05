#!/usr/bin/env python3
"""Prepare/execute one initial-side diagnostic, limited to first drained down step.
Fixed limits: 40 frames, runner25s, process30s, one launch, no retries.
This post-run portable wrapper reconstructs the exact executed observer; the
wrapper itself has only been checked offline. Use the existing prepared side job.
"""
import argparse,hashlib,json,os,subprocess,time
from pathlib import Path
PINS = {'rom': 'dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c', 'state': 'bd8cdd63735087b3e05bba87c85d0f2b4743745f820636a179b55ae18c435d10', 'ram': '11f590341e018223beeff83ba2d639b1cd875c2a185da9214be475ed14977962', 'core': '177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7', 'runner': '024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96', 'observer': '1ee8ad839002160b3e022691ed1aef7811b4237fade5aa169a980c84d96faa97', 'capture': '450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7'}
OBSERVER_SHA = '67fe174229eb221b3c09822990e719d2b71c446f5cda2bb47ebda2c7b33b8b8e'
EDITS = [(27, 27, "local sequence=0\nlocal function sync(tag,detail)\n sequence=sequence+1;local s=cpu();local line=string.format('UD9\\tseq=%d\\ttag=%s\\tframe=%d\\tphase=%s\\tpc=%06X\\tcycle=%s\\t%s',sequence,tag,frame,phase,pc(s),tostring(s['cpu.cycleCount']),detail or'')\n io.stdout:write(line..'\\n');io.stdout:flush();log('timing.tsv',line);flush()\nend\n"), (28, 28, ' sync(tag)\n'), (31, 32, " need(in_exec,'capture must be exec callback');need(not snapshots[name],'duplicate snapshot '..name);snapshots[name]=true;flush();sync('CAPTURE_BEGIN',name);capturing=true;local data=capture.capture(c.output,name);capturing=false;sync('CAPTURE_END',string.format('%s\\tpng_bytes=%d\\tmss_bytes=%d',name,#data.png,#data.mss));return data\n"), (34, 36, " if stopped then return end;active=false;mark(tag);snap((tag=='PASS_PREPARED_ENTRY_CASE'or tag=='COMPLETE_SHORT_DIAGNOSTIC')and'final'or'failure')\n stopped=true;capture.finish(c.output,result(tag,detail),function()for _,f in pairs(files)do f:flush();f:close()end end)\n"), (38, 39, " if failed or stopped then return end;failed=tostring(why);phase='failed';active=false\n sync('FAIL',failed);flush()\n"), (40, 45, " stopped=true;capture.finish(c.output,result('FAIL',failed),function()for _,h in pairs(files)do h:flush();h:close()end end)\n"), (82, 83, "    need(route_index==1,'diagnostic limited to first step');stable();count('side_waypoints');mark('SIDE_WAYPOINT_1');log('waypoints.tsv',string.format('%d\\t%d\\t%04X\\t%02X',route_index,frame,pos,r(0x1805)));terminal('COMPLETE_SHORT_DIAGNOSTIC','First down waypoint drained; observation only');return\n"), (85, 86, "   need(pos==route_last and r(0x1805)==0,'side must begin drained from exact waypoint');need(route_index==1,'no second input step');route_start=frame;mark('SIDE_STEP_'..route_index);snap('before_first_down')\n"), (112, 113, " sync('RESTORE_BEGIN');local f=assert(io.open(c.state,'rb'));need(emu.loadSavestate(f:read('*a')),'load state');f:close();sync('RESTORE_END')\n"), (237, 238, " if not active then return end;frame=frame+1;sync('END_FRAME');need(frame<c.frame_cap,'overall frame cap')\n if frame==1 then local first;first=emu.addMemoryCallback(guarded(function()\n  emu.removeMemoryCallback(first,emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory);sync('FIRST_EXEC_AFTER_END_FRAME_1');snap('after_first_endframe')\n end,true),emu.callbackType.exec,0,0xffffff,emu.cpuType.snes,emu.memType.snesMemory)end\n"), (241, 241, "\n-- Narrow read-only probes: first six diagnostic addresses, no value override.\nlocal first_reads={}\nfor _,span in ipairs({{0x1204,0x1206},{0x1a00,0x1a02}})do\n emu.addMemoryCallback(guarded(function(a,v)\n  if not active or first_reads[a]then return end;first_reads[a]=true;sync('FIRST_TARGET_READ',string.format('address=%06X\\tvalue=%02X',a,v))\n end,false),emu.callbackType.read,span[1],span[2],emu.cpuType.snes,emu.memType.snesWorkRam)\nend\nlocal first_exec={}\nfor _,a in ipairs({0x00893b,0x00895a})do cb(a,function()if not first_exec[a]then first_exec[a]=true;sync('FIRST_TARGET_EXEC',string.format('address=%06X',a))end end)end\nsync('SCRIPT_READY')\n")]
def need(v,m):
 if not v:raise ValueError(m)
def identity(p):
 b=p.read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def reconstruct(base):
 need(hashlib.sha256(base.encode()).hexdigest()==PINS['observer'],'base observer identity')
 lines=base.splitlines(keepends=True)
 for i,j,new in reversed(EDITS):lines[i:j]=new.splitlines(keepends=True)
 out=''.join(lines);need(hashlib.sha256(out.encode()).hexdigest()==OBSERVER_SHA,'executed observer identity');return out

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['prepare','execute'])
 for k in [*PINS,'side_job','work']:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
 a=p.parse_args();paths={k:getattr(a,k).resolve()for k in [*PINS,'side_job']};d=a.work.resolve()
 ids={k:identity(v)for k,v in paths.items()}
 for k,h in PINS.items():need(ids[k]['sha256']==h,k+' identity')
 observer=reconstruct(paths['observer'].read_text())
 if a.action=='prepare':
  d.mkdir(parents=True,exist_ok=False);(d/'home').mkdir()
  for n,k in [('probe.sfc','rom'),('capture.lua','capture'),('base_job.lua','side_job')]:(d/n).write_bytes(paths[k].read_bytes())
  (d/'observe.lua').write_text(observer)
  cfg='local c=dofile('+json.dumps(str(d/'base_job.lua'))+')\n'
  for k,v in dict(output=str(d),capture_helper=str(d/'capture.lua'),state=str(paths['state']),reference_ram=str(paths['ram']),frame_cap=40).items():cfg+='c.'+k+'='+json.dumps(v)+'\n'
  cfg+="assert(c.case=='side_fallback' and #c.setup==0,'side diagnostic setup')\nreturn c\n"
  (d/'job.lua').write_text(cfg)
  for n in ['observe.lua','capture.lua','job.lua','base_job.lua']:subprocess.run(['texluac','-p',str(d/n)],check=True)
  prepared={n:identity(d/n)for n in ['probe.sfc','capture.lua','base_job.lua','observe.lua','job.lua']}
  (d/'preflight.json').write_text(json.dumps(dict(inputs=ids,prepared=prepared,frame_cap=40,runner_seconds=25,process_seconds=30,scope='Restore, render samples and first down only; not a full fallback pass.'),indent=2)+'\n')
  print('PREPARED_NOT_LAUNCHED');return
 receipt=json.loads((d/'preflight.json').read_text());need(receipt['inputs']==ids,'prepared inputs')
 for n,expected in receipt['prepared'].items():need(identity(d/n)==expected,'prepared file '+n)
 need((d/'observe.lua').read_text()==observer,'executed observer')
 with(d/'launch.once').open('x')as f:f.write('One bounded native process; no retry.\n')
 env=os.environ|dict(LD_LIBRARY_PATH=str(paths['core'].parent),RS1_MESEN_HOME=str(d/'home'),RS1_MAGIC_JOB=str(d/'job.lua'));start=time.monotonic()
 try:
  q=subprocess.run([str(paths['runner']),str(d/'probe.sfc'),str(d/'observe.lua'),'25'],env=env,capture_output=True,timeout=30);out,err,code,timed=q.stdout,q.stderr,q.returncode,False
 except subprocess.TimeoutExpired as e:out,err,code,timed=e.stdout or b'',e.stderr or b'',124,True
 except OSError as e:out,err,code,timed=b'',str(e).encode(),127,False
 (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
 native=json.loads((d/'result.json').read_text())if(d/'result.json').exists()else None
 valid=(code==0 and not timed and native and native['result']=='COMPLETE_SHORT_DIAGNOSTIC' and native['frames']<40)
 if not valid and not(d/'failure.json').exists():(d/'failure.json').write_text(json.dumps(dict(result='FAIL_NATIVE_PROCESS',exit_code=code,process_timeout=timed))+'\n')
 report=dict(exit_code=code,process_timeout=timed,elapsed_seconds=time.monotonic()-start,diagnostics=(out+err).count(b'Uninitialized memory read'),native=native,observation_only=True)
 (d/'runtime.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));need(valid,'short native probe failed; no retry')
if __name__=='__main__':main()
