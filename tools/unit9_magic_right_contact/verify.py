#!/usr/bin/env python3
"""Validate saved acquisition artifacts and emit a portable, path-free report."""
from pathlib import Path
import argparse, hashlib, json

def need(value, message):
    if not value: raise ValueError(message)
def sha(data): return hashlib.sha256(data).hexdigest()
def word(data, address): return int.from_bytes(data[address:address+2], 'little')
def main():
    ap=argparse.ArgumentParser()
    for name in ['run','source-ram','output']: ap.add_argument('--'+name,type=Path,required=True)
    a=ap.parse_args();d=a.run
    identity=json.loads((d/'identity.json').read_text());result=json.loads((d/'result.json').read_text())
    source=a.source_ram.read_bytes();land=(d/'landing.ram').read_bytes();final=(d/'final.ram').read_bytes()
    need(sha(source)=='3e769fd840b7500886b3d877bb0f8aef66befb234775af6754cb4b6d2b582e3b','source RAM pin')
    need((d/'restored.ram').read_bytes()==source,'exact restored128KiB RAM')
    need(identity['exit_code']==identity['diagnostics']==0 and not(d/'FAIL.json').exists(),'process and first-failure status')
    expected={'result':'PASS_RIGHT_CONTACT_ACQUIRED_PRE_RESOLVER','terminal_phase':'contact_press','frames':738,'native_frame_returns':1,'native_draws':737,'disembark_calls':1,'vehicle_C056_calls':1,'input_polls':738,'hero':0x3042,'boat':0x3043,'BF':0,'B8B9':0x2d,'scope':0,'setup_game_writes':0,'ROM_edits':0,'state_loads':1,'grants_run':False,'historical_nonempty_bag':True}
    need(result==expected,'exact bounded result')
    need(all(len(r)==0x20000 for r in [source,land,final]),'complete saved RAM')
    need(all(source[0x101d:0x109d]==r[0x101d:0x109d]for r in [land,final]),'whole common bag plus reserved bytes preserved')
    bag=[tuple(final[i:i+2])for i in range(0x101d,0x1099,2)]
    need([(i,n)for i,n in bag if i!=255 and n]!=[],'explicit nonempty bag')
    items=[f'{i:02X}:{n:02X}'for i,n in bag if i!=255 and n]
    need(items==['26:01','E0:01','E1:01','E2:01','E3:01','E6:01','E9:01'],'seven original stones retained')
    need(sum(i==255 or n==0 for i,n in bag)==55,'fifty-five free records')
    for name,r in [('landing',land),('contact',final)]:
        need(word(r,0x100b)==0x3042 and word(r,0x112b)==0x3043 and r[0x10fc]==0,name+' actual landing')
        need(r[0x1015:0x1019]==bytes.fromhex('e5064330')and r[0x10f9]==0x2d and word(r,0x1ff10)==0,name+' boat and progress')
        need(r[0x1805]==0 and word(r,0x14be)==word(r,0x14fc)==0,name+' player/boat movement drained')
        need(r[0x1488:0x14b6]+r[0x1463:0x147a]==source[0x1488:0x14b6]+source[0x1463:0x147a],name+' ordinary actor identities preserved')
    need(final[0x11a0]==0x24 and final[0x1167]==0xb4,'right-facing player and parked boat')
    need(word(final,0x18f0)==0x72 and word(final,0x18f6)==0x41 and word(final,0x180a)==4,'native0072 queued at contact')
    need(all(final[0x1400+n]==word(final,0x14ba+2*n)==word(final,0x14f8+2*n)==0 for n in range(6,29)),'all23 ordinary actors motion drained at contact')
    cpu=dict(row.split('\t',1)for row in(d/'final.state.tsv').read_text().splitlines())
    for key,value in {'k':1,'pc':0xc0d6,'sp':0x1f14,'a':2,'x':0x72,'y':0,'ps':0x20,'d':0x1800,'dbr':1,'irqSource':0}.items():need(int(cpu['cpu.'+key])==value,'contact CPU '+key)
    for key in ['emulationMode','needNmi','irqLock']:need(cpu['cpu.'+key]=='false','contact CPU '+key)
    trace=(d/'trace.tsv').read_text().splitlines();tags=[line.split('\t')[1]for line in trace]
    ordered=['EXACT_RESTORE_NATIVE_WAIT','NATURAL_FRAME_RETURN','PHASE_initial_idle','PHASE_sailing','SOUTH_WAYPOINT','PHASE_sailing','EAST_WAYPOINT','PHASE_sailing','NORTH_WAYPOINT','PHASE_face_land','PHASE_land_press','NATIVE_DISEMBARK','NATIVE_LANDING_C056','NATIVE_LANDING_COMPLETE','PHASE_face_contact','PHASE_contact_press','RIGHT_BOAT_MATCH','PASS_RIGHT_CONTACT_ACQUIRED_PRE_RESOLVER']
    need(tags==ordered,'exact sparse native route order')
    need([int(line.split('\t')[0])for line in trace]==[0,0,0,12,182,190,495,503,672,680,685,685,685,703,715,721,721,738],'observed route timing')
    need('CPU=01:80CE\tSP=1F1F\tP=23\tD=1800\tDB=01\tA=0010\tX=0000\tY=0032'in trace[1],'natural native-frame return ABI')
    for name in ['observe.lua','capture.lua','job.lua']:need(sha((d/name).read_bytes())==identity['inputs'][name]['sha256'],'executed input '+name)
    observer=(d/'observe.lua').read_text()
    need(observer.count('emu.loadSavestate(')==1 and 'emu.write'not in observer and 'emu.setState'not in observer and 'emu.createSavestate'not in observer,'read-only observer and shared capture')
    files=['starting.png','landing.png','final.png','final.mss','final.ram','final.state.tsv','trace.tsv','result.json']
    report={
      'status':'PASS_BOUNDED_RIGHT_CONTACT_ACQUISITION_BEFORE_RESOLVER','result':result,
      'execution':{'count':1,'exit_code':0,'uninitialized_memory_diagnostics':0,'first_failure_file_present':False,'frame_cap':900,'runner_seconds':120,'process_seconds':130},
      'inputs':{key:{k:v for k,v in value.items()if k!='path'}for key,value in identity['inputs'].items()},
      'source_spans':identity['source_spans'],
      'route':{'waypoints':['1D:30','1D:45','43:45','43:30'],'sea_tiles':80,'waypoint_frames':[182,495,672],'landing_drained_frame':703,'landing_capture_frame':715,'boat_match_frame':721,'contact_frame':738},
      'native_return':{'frame':0,'CPU':'01:80CE','SP':'1F1F','A':'0010','X':'0000','Y':'0032','P':'23','D':'1800','DB':'01','before_first_movement':True},
      'bag':{'exact128bytes_preserved':True,'sha256':sha(final[0x101d:0x109d]),'free_common_records':55,'initial_and_final_items':items},
      'contact':{'CPU':'01:C0D6','SP':'1F14','A':'0002','X':'0072','Y':'0000','P':'20','D':'1800','DB':'01','hero':'42:30','boat':'43:30','parked_record':'E5064330','BF':'00','facing':'24','B8B9':'2D','scope':'0000','request':'0072','request_flags':'0041','request_mode':'0004','pending_NMI':False,'IRQ_source':0,'all23_ordinary_motion_drained':True},
      'artifacts':{name:{'sha256':sha((d/name).read_bytes()),'bytes':(d/name).stat().st_size}for name in files},
      'visual_review':{'starting':'Historical small sea sprite remains; normal vehicle-art parity is not established.','landing':'Player stands on the clear eastern green tile beside the separate sea sprite; row31 torch was avoided.','contact':'Player faces the parked sea sprite; no dialogue at the saved pre-resolver boundary.'},
      'limits':['Historical artificial B8=2 lineage and seven existing stones preserved; not an accepted-story journey.','Right contact acquisition only. No right return choreography, grants, music, native exit, stable adoption, Unit9 whole PASS, or Unit10 claim.','Final artifact is saved before native NPC_CALL dispatch/resolver. Subsequent emulation is not part of this measurement.','Future return verification must use this actual nonempty bag; west empty-bag assertions do not apply.','Map-plane source is the pinned existing RAM; it was not independently decompressed from original ROM.','All generated savestates/ROM/RAM/device-state buffers remain private.']
    }
    text=json.dumps(report,indent=2)+'\n';need('/workspace/'not in text,'public report contains no executor paths');a.output.write_text(text)
    print(json.dumps({'status':report['status'],'frames':738,'report_sha256':sha(text.encode()),'final_mss_sha256':report['artifacts']['final.mss']['sha256'],'final_ram_sha256':report['artifacts']['final.ram']['sha256']}))
if __name__=='__main__':main()
