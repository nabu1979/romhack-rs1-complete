#!/usr/bin/env python3
"""Prepare the existing return observer from a genuine successful drain boundary.

No runtime. Without --drain-run, write and syntax-check only the observer source.
"""
from pathlib import Path
import argparse, ast, json
from build import build, need, sha
from prepare_entry import lua, syntax, HELPER_SHA

HERE=Path(__file__).resolve().parent
DEPENDENCIES={
    'composer':('tools/unit9_magic_return_speaker/run_continuous.py','85c77e7484c690b306664acb38d47a8d1daa47793dc745e0500f136e237056bd'),
    'nine':('tools/unit9_magic_return_nine/observe.lua','ff675b9e5400c3950883a6e62cc3ed3e81afa6820c27f115a8e33e5d224bd1a7'),
    'tail':('tools/unit9_magic_return_speaker/observe_tail.lua','39c2a8fe7de8ab9f8b04e7748886e6e90f51e5c35d739bc2ee30444167dc2292'),
}

def replace(s,old,new):
    need(s.count(old)==1,'unique observer adjustment '+old[:70]);return s.replace(old,new)
def map_records(rom):
    need(rom[0xc002a:0xc002c]==bytes.fromhex('7d8c'),'original harbor map pointer')
    p=0xc0c8e;template=None;records=[]
    while rom[p]!=255:
        if rom[p]==254:
            need(template is not None,'native compressed record template');r=bytearray(template);r[1:4]=rom[p+1:p+4];p+=4
        else:
            n=9+rom[p+8];r=bytearray(rom[p:p+n]);template=bytes(r);p+=n
        records.append(dict(condition=r[0],minimum=r[1]>>4,maximum=r[1]&15,xy=r[2:4].hex(),settings=r[4],kind=r[5],event=int.from_bytes(r[6:8],'little')))
    need(p==0xc0ce3 and len(records)==10,'original harbor record extent')
    need(records[0]==dict(condition=0,minimum=0,maximum=15,xy='4348',settings=0x11,kind=0x12,event=0xff),'unconditional native harbor actor06')
    return records
def natural_observer(source_root):
    inputs={}
    for name,(path,digest) in DEPENDENCIES.items():
        content=(source_root/path).read_bytes();need(sha(content)==digest,"reviewed source dependency "+path);inputs[name]=content.decode()
    # Reuse only the reviewed composer's pure functions, never its runtime main.
    source=ast.parse(inputs['composer'])
    nodes=[n for n in source.body if isinstance(n,ast.FunctionDef) and n.name in ['replace','combine']]
    env={'need':need,'sha':sha,'NINE_OBSERVER':'ff675b9e5400c3950883a6e62cc3ed3e81afa6820c27f115a8e33e5d224bd1a7','TAIL_OBSERVER':'39c2a8fe7de8ab9f8b04e7748886e6e90f51e5c35d739bc2ee30444167dc2292'}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<reviewed pure composer>','exec'),env)
    s=env['combine'](inputs['nine'],inputs['tail'])
    replace=env['replace']
    # The real accepted state has B9=0. No state edit implements this adaptation.
    s=s.replace('==0x2d','==0x20').replace('==0x3d','==0x30')
    s=s.replace('LEGACY_ENTRY_RAM','EXACT_NATURAL_CONTACT_RAM').replace('ARTIFICIAL_EMPTY_BAG_LINEAGE','NATURALLY_EMPTY_BAG').replace('LEGACY_NPC_CALL_RESTORED','NATURAL_BOAT_CONTACT_RESTORED')
    s=replace(s,"local press=(phase=='prefix'or phase=='exit')and(frame-phaseStart)%30<2", "local press=phase=='prefix' and waitArmed~=nil and not waitReleased and frame-waitArmed>=0 and frame-waitArmed<2 and r(0x129e)==0x22 and rw(0x129c)==0xcb1f and rw(0x129f)==0xcba7")
    s=replace(s,"local phase='waiting';local frame=0", "local waitArmed=nil;local waitZeros=0;local waitReleased=false\nlocal phase='waiting';local frame=0")
    monitor='''cb(0x00dd14,function()
 if phase~='prefix' then return end
 if not need(r(0x129e)==0x22 and rw(0x129c)==0xcb1f and rw(0x129f)==0xcba7,'EXACT_RETURN_NATIVE12_WAIT')then return end
 if emu.getState()['cpu.a']&255==0 then
  waitZeros=waitZeros+1
  if waitZeros==1 then record('RETURN_NATIVE12_WAIT');out('recovery_dialogue.png',emu.takeScreenshot())end
  if waitZeros==4 then waitArmed=frame;record('NORMAL_A_ARMED_AFTER_TEXT_WAIT')end
 else
  if not need(waitArmed~=nil and not waitReleased,'ONE_RETURN_TEXT_ACK')then return end
  waitReleased=true;record('RETURN_NATIVE12_A_RELEASE')
 end
end)
cb(0x00bebd,function()record('ORIGINAL_NATIVE11_CONTROL')end)
'''
    s=replace(s,"cb(c.G.fail,function()finish('FAIL_PRIVATE_GATE')end)",monitor+"cb(c.G.fail,function()finish('FAIL_PRIVATE_GATE')end)")
    # No periodic A survives: the nine section never accepts UI input before handoff.
    s=replace(s,"a=phase=='tail'and(frames-tailFrame)%30<2",'a=false')
    need(s.count('emu.loadSavestate(')==1 and 'emu.write(' not in s and 'emu.setState(' not in s,'read-only observer except one real-state load and ordinary input')
    return s
def observer(source_root):
    s=natural_observer(source_root)
    old="local s=state();if not need(s['cpu.k']==1 and s['cpu.pc']==0xc0d6 and s['cpu.x']==0x72 and rw(0x100b)==0x301e and rw(0x112b)==0x301d and r(0x11a0)==0x34 and r(0x10fc)==0 and r(0x10f9)==0x20 and rw(0x1ff10)==0,'PRE_GRANT_INPUT')then return end"
    new="""local s=state()
 for k,v in pairs(c.restore_cpu)do if not need(s['cpu.'..k]==v,'EXACT_DRAIN_RETURN_CPU_'..k)then return end end
 if not need(s['cpu.k']==0x21 and s['cpu.pc']==c.drain_return and s['cpu.sp']==0x1f02 and s['cpu.d']==0x1200 and s['cpu.dbr']==0 and s['cpu.a']&255==1 and s['cpu.ps']&0x30==0x20 and s['cpu.emulationMode']==false,'DRAIN_RETURN_BEFORE_CMP_AND_SCOPE')then return end
 if not need(rw(0x100b)==0x301e and rw(0x112b)==0x301d and r(0x11a0)&0x30==0x30 and r(0x10fc)==0 and r(0x10f9)==0x20 and rw(0x1ff10)==0 and rw(0x180a)==4 and rw(0x18f6)==0x41,'SAME_NATIVE_PENDING_RETURN')then return end
 for i=6,28 do
  if not need(r(0x1165+i)==c.before_cursor[tostring(i)]|0x40 and r(0x1400+i)==0 and rw(0x14ba+2*i)==0 and rw(0x14f8+2*i)==0,'ACTUAL_DRAINED_OWNERSHIP_'..i)then return end
 end
 H.drain={state_sha256=c.state_sha256,ram_sha256=c.ram_sha256,result_sha256=c.drain_result_sha256,original_contact_state_sha256=c.contact_state_sha256,budget=c.drain_budget,frames=c.drain_frames,before_cursor=c.before_cursor,before_motion=c.before_motion}
 output('drain-lineage.json',json(H.drain)..'\\n')"""
    s=replace(s,old,new)
    s=s.replace('EXACT_NATURAL_CONTACT_RAM','EXACT_SAVED_DRAIN_RETURN_RAM').replace('NATURAL_BOAT_CONTACT_RESTORED','SAME_PATH_DRAIN_RETURN_RESTORED')
    s=replace(s,"record('CONTINUOUS_PREFIX_HANDOFF');output('prefix-result.json',json(H.prefix)..'\\n')","H.prefix.drain=H.drain\n record('CONTINUOUS_PREFIX_HANDOFF');output('prefix-result.json',json(H.prefix)..'\\n')")
    s=replace(s,'local waitArmed=nil;local waitZeros=0;local waitReleased=false','local destinationCount=nil\nlocal waitArmed=nil;local waitZeros=0;local waitReleased=false')
    s=replace(s,"if name=='records'then loads=loads+1 elseif name=='oam'", """if name=='records'then
  if not need(r(0x187c)==6 and r(0x1880)&0x80==0,'ORIGINAL_FRESH_HARBOR_LOADER')then return end
  loads=loads+1;destinationCount=6
  for _,v in ipairs(c.destination_records)do
   local byte=r(0x109d+(v.condition>>1));local flag=(v.condition&1)==0 and(byte>>4)or(byte&15)
   if flag>=v.minimum and flag<=v.maximum then destinationCount=destinationCount+1 end
  end
  record('ORIGINAL_HARBOR_RECORD_CONDITIONS')
 elseif name=='oam'""")
    s=replace(s,"loads==1 and clears==1 and motion==1 and draws>0 and r(0x187c)==0x0e",'loads==1 and clears==1 and motion==1 and draws>0 and destinationCount~=nil and r(0x187c)==destinationCount')
    s=replace(s,"cb(0x01c0da,function()\n if phase~='exit'then return end", """cb(0x01bcde,function()
 if phase~='exit'or rw(0x15e0)&0xfff~=0x15 then return end
 if not need(destinationCount~=nil and r(0x187c)==destinationCount and raw(0x1133,2)..raw(0x1444,1)..raw(0x1463,1)..raw(0x1488,2)==c.destination_actor06,'ORIGINAL_HARBOR_RECORDS_LOADED')then return end
 record('ORIGINAL_HARBOR_RECORDS_LOADED')
end)
cb(0x01c0da,function()
 if phase~='exit'then return end""")
    s=replace(s,"runtime_side='west',visual_review='pending'","runtime_side='west',visual_review='pending',input_drain_state_sha256=c.state_sha256,input_drain_result_sha256=c.drain_result_sha256,preceding_drain_frames=c.drain_frames,expected_destination_actor_count=destinationCount")
    old_irq="not s['internalRegisters.enableHorizontalIrq']and not s['internalRegisters.enableVerticalIrq']and s['cpu.irqSource']==0"
    need(s.count(old_irq)==2,'two inherited field IRQ checks')
    s=s.replace(old_irq,"type(s['internalRegisters.enableHorizontalIrq'])=='boolean'and s['internalRegisters.enableHorizontalIrq']==false and type(s['internalRegisters.enableVerticalIrq'])=='boolean'and s['internalRegisters.enableVerticalIrq']==false and type(s['cpu.irqSource'])=='number'and s['cpu.irqSource']==0")
    need(s.count('emu.loadSavestate(')==1 and 'emu.write('not in s and 'emu.setState('not in s and 'emu.createSavestate'not in s,'same-state load/no observer game writes/shared capture only')
    need("a=phase=='tail'"not in s and "local press=phase=='prefix' and waitArmed~=nil"in s,'only exact native text wait A')
    return s
def cpu_state(path):
    values={}
    for line in path.read_text().splitlines():
        key,value=line.split('\t',1)
        if key.startswith('cpu.')and key[4:] in ['k','pc','sp','a','x','y','ps','d','dbr','emulationMode']:
            values[key[4:]]=value=='true'if value in ['true','false']else int(value)
    return values
def main():
    p=argparse.ArgumentParser();p.add_argument('--base',type=Path,required=True);p.add_argument('--rom',type=Path,required=True);p.add_argument('--capture',type=Path,required=True)
    p.add_argument('--source-root',type=Path,default=HERE.parents[1]);p.add_argument('--nine-build',type=Path);p.add_argument('--tail-build',type=Path)
    p.add_argument('--drain-run',type=Path);p.add_argument('--out',type=Path);a=p.parse_args()
    rom,m=build(a.base.read_bytes());need(a.rom.read_bytes()==rom and sha(a.capture.read_bytes())==HELPER_SHA,'candidate and mandatory helper pins')
    records=map_records(rom);source=HERE/'observe_body.lua';source.write_text(observer(a.source_root));syntax(source)
    result=dict(status='BODY_OBSERVER_SOURCE_READY_NO_INPUT_BOUND',observer_sha256=sha(source.read_bytes()),ROM_sha256=m['sha256'],start_pc=m['caller_labels']['helper_return'],state_loads=1,setup_game_writes=0,runtime_started=False)
    need((a.drain_run is None)==(a.out is None),'drain run and output together')
    if a.drain_run is not None:
        need(a.nine_build is not None and a.tail_build is not None,'provide original nine/tail build metadata')
        d=a.drain_run.resolve();receipt=json.loads((d/'result.json').read_text());ram=(d/'final.ram').read_bytes();cpu=cpu_state(d/'final.state.tsv')
        need(receipt['result']=='PASS_DRAIN_HELPER_RETURN_SCOPE_UNSET'and receipt['continuation_ready']is True and receipt['body_executed']is False and receipt['setup_game_writes']==0,'genuine successful bounded drain result')
        need(receipt['ROM_sha256']==m['sha256']and len(ram)==0x20000,'same candidate/input size')
        for k,v in dict(k=0x21,pc=m['caller_labels']['helper_return'],sp=0x1f02,d=0x1200,dbr=0,emulationMode=False).items():need(cpu.get(k)==v,'actual saved helper-return CPU '+k)
        need(cpu['a']&255==1 and cpu['ps']&0x30==0x20,'saved helper positive/M8X16')
        rows=[json.loads(line) for line in (d/'trace.jsonl').read_text().splitlines()]
        before=[r for r in rows if r['tag']=='RESOLVER_BEFORE_SCOPE'];need(len(before)==1,'one actual pre-drain snapshot');before=before[0]['extra']
        for i in range(6,29):
            need(ram[0x1165+i]==before['cursors'][str(i)]|0x40,'original bit40 ownership '+str(i))
            need(ram[0x1400+i]==0 and ram[0x14ba+2*i:0x14bc+2*i]==bytes(2)and ram[0x14f8+2*i:0x14fa+2*i]==bytes(2),'all actors drained after genuine helper')
        need(ram[0x101d:0x1099]==bytes([255])*124 and ram[0x10f9]==0x20 and ram[0x1ff10:0x1ff12]==bytes(2),'legitimate empty bag/B9zero/scopeunset')
        n=json.loads(a.nine_build.read_text());t=json.loads(a.tail_build.read_text());actors=n['actors'];f=bytes.fromhex(n['frame_hex'])
        for x in actors:
            i=x['actor']-7;x['total_tiles']=sum(v&15 for v in x['approach']+x['departure']);x['update_cap']=int.from_bytes(f[7+3*i:9+3*i],'little')+16*x['total_tiles']+len(x['approach'])+len(x['departure'])+7
        out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);(out/'observe.lua').write_bytes(source.read_bytes())
        c=dict(output=str(out),state=str(d/'final.mss'),reference_ram=str(d/'final.ram'),capture_helper=str(a.capture.resolve()),restore_cpu=cpu,drain_return=m['caller_labels']['helper_return'],state_sha256=sha((d/'final.mss').read_bytes()),ram_sha256=sha(ram),drain_result_sha256=sha((d/'result.json').read_bytes()),contact_state_sha256=receipt['input_state_sha256'],drain_budget=receipt['budget'],drain_frames=receipt['frames'],before_cursor=before['cursors'],before_motion=before['motion'],side='candidate',bridge=n['bridge_labels'],scene=n['scene_labels'],audio=n['audio_labels'],actors=actors,scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf],update_cap=667,nine_frame_hex=n['frame_hex'],G=t['gateway_labels'],L=t['actor_labels'],west=t['west'],west_hold=t['west_end']-5,frame_hex=t['frame_hex'],destination_actor06_hex='43481112ff00',destination_records=records)
        job=out/'job.lua';job.write_text('local c='+lua(c)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.nine_frame_bytes=bytes(c.nine_frame_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n');syntax(job)
        result.update(status='BODY_OBSERVER_PREPARED_NOT_RUN',job=str(job),input_state_sha256=c['state_sha256'],input_RAM_sha256=c['ram_sha256'],drain_result_sha256=c['drain_result_sha256'],prefix_cap=128,nine_updates=667,nine_frames=669,tail_frames=768,total_frames=1565,runner_seconds=180,process_seconds=190)
        (out/'prepared.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))
if __name__=='__main__':main()
