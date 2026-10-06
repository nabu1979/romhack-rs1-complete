#!/usr/bin/env python3
"""Bind the recorded held-A tail observer; prepare-only, preserving its known FAIL.

Required private inputs are CLI arguments. No ROM, savestate, or binary is shipped.
This archive reproduces the executed observer; check_native_return.py reconciles
its fixed historical BGM expectation without rewriting its runtime result.
"""
import argparse,ctypes,ctypes.util,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROM='4a77a19e719bd5fa3ab4c687265d27aedf2e44033dd6e198f8027da1bcc512e0'
PINS={'final.mss':'6c8e00da0a34003918b40574b2b7e5d1fb8e6dc81a6d86c30657512e9bd35b99','final.ram':'333d670ea2ab5c0d1cff39c5cd71d392e259f8c557e3693138ce00ce05b54427','continuation_cpu.json':'678623744b3eed17a47649379bc78bd2ed87476664b657f7a7be07b133860f35','result.json':'fffb5005ba7dd32b3e075060022b6bc72609596328787680e3922b8ea551fa12'}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,n):
 if not v:raise ValueError(n)
def lua(v):
 if isinstance(v,dict):return'{'+','.join('['+json.dumps(str(k))+']='+lua(x)for k,x in v.items())+'}'
 if isinstance(v,list):return'{'+','.join(map(lua,v))+'}'
 if isinstance(v,str):return json.dumps(v)
 if v is None:return'nil'
 return str(v).lower()
def syntax(path):
 lib=ctypes.CDLL(ctypes.util.find_library('lua5.4'));lib.luaL_newstate.restype=ctypes.c_void_p;lib.luaL_loadfilex.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_char_p];lib.lua_tolstring.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p];lib.lua_tolstring.restype=ctypes.c_char_p;lib.lua_close.argtypes=[ctypes.c_void_p];s=lib.luaL_newstate()
 try:
  if lib.luaL_loadfilex(s,os.fsencode(path),None):raise ValueError(lib.lua_tolstring(s,-1,None).decode())
 finally:lib.lua_close(s)
def records(rom):
 need(rom[0xc002a:0xc002c]==bytes.fromhex('7d8c'),'original harbor map pointer');at=0xc0c8e;template=None;out=[]
 while rom[at]!=255:
  if rom[at]==254:
   need(template is not None,'map template');v=bytearray(template);v[1:4]=rom[at+1:at+4];at+=4
  else:n=9+rom[at+8];v=bytearray(rom[at:at+n]);template=bytes(v);at+=n
  out.append(dict(condition=v[0],minimum=v[1]>>4,maximum=v[1]&15,xy=v[2:4].hex(),settings=v[4],kind=v[5],event=int.from_bytes(v[6:8],'little')))
 need(at==0xc0ce3 and len(out)==10,'original map record span');return out

def main():
 p=argparse.ArgumentParser()
 for n in ['input-dir','rom','capture','tail-build','prefix-receipt','transition','out']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();d=a.input_dir.resolve();rom=a.rom.read_bytes();need(sha(rom)==ROM,'same4a77 ROM')
 for name,digest in PINS.items():need(sha((d/name).read_bytes())==digest,'actual input '+name)
 need(sha(a.capture.read_bytes())=='450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7','shared capture helper')
 need(sha(a.tail_build.read_bytes())=='c863b3324dd24e06fc3a4613d2926e04ea9ccffc0a55ba16a7a4f72308c6143a','existing return-speaker build metadata')
 need(sha(a.prefix_receipt.read_bytes())=='ae81fc4d70c807785f7ecccbc352b7671e44ae601dc8d8f6c2619e356e9fa109','completed prefix receipt')
 need(sha(a.transition.read_bytes())=='f5ee732bc250056b3c7276d211cf183ff67c49666cf98d74b3220d3b1c36b69c','explicit ROM compatibility receipt')
 b=json.loads(a.tail_build.read_text());cpu=json.loads((d/'continuation_cpu.json').read_text());r=(d/'final.ram').read_bytes();rw=lambda at:int.from_bytes(r[at:at+2],'little')
 need(cpu==dict(a=384,d=0x1200,dbr=0,emulationMode=False,k=0,pc=0xdd14,ps=0xa1,sp=0x1f05,x=0,y=0),'saved held-A CPU')
 need(rw(0x1200)==0x80 and rw(0x129c)==0xcb1e and r[0x129e]==0x22 and rw(0x129f)==0xcba7 and r[0x10f9]==0x20 and rw(0x1ff10)==0x215a,'actual held-A wait')
 out=a.out.resolve();out.mkdir(parents=True,exist_ok=False);observer=HERE/'observe_tail.lua';need(sha(observer.read_bytes())=='21949c8f604b8a3b38593049b9a40dafb592c9dcdba9ad3347c3f3da8a9f7026','exact executed observer; known audio FAIL preserved');(out/'observe.lua').write_bytes(observer.read_bytes());syntax(out/'observe.lua')
 c=dict(output=str(out),state=str(d/'final.mss'),reference_ram=str(d/'final.ram'),capture_helper=str(a.capture.resolve()),restore_cpu=cpu,state_sha256='21ebc383e4165ff1c181335252b8cdddd7b2d4c29bf82f0b6ef66d801860e8ab',source_rom_sha256='0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393',target_rom_sha256=ROM,wait_state_sha256=PINS['final.mss'],wait_ram_sha256=PINS['final.ram'],preceding_prefix_frames=516,preceding_tail_frames=16,G=b['gateway_labels'],L=b['actor_labels'],west=b['west'],west_hold=b['west_end']-5,frame_hex=b['frame_hex'],granted_inventory_hex=r[0x101d:0x1099].hex(),destination_actor06_hex='43481112ff00',destination_records=records(rom),scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf])
 job=out/'job.lua';job.write_text('local c='+lua(c)+'\nlocal function bytes(h)return h:gsub("..",function(x)return string.char(tonumber(x,16))end)end\nc.frame_bytes=bytes(c.frame_hex);c.granted_inventory=bytes(c.granted_inventory_hex);c.destination_actor06=bytes(c.destination_actor06_hex)\nreturn c\n');syntax(job)
 report=dict(status='RECORDED_OBSERVER_BOUND_NOT_RUN',observer_sha256=sha(observer.read_bytes()),job_sha256=sha(job.read_bytes()),ROM_sha256=ROM,state_loads=1,setup_game_writes=0,additional_A_pulses=0,prior_A_pulses=1,preceding_total_frames=532,remaining_tail_frames=752,remaining_total_frames=1033,tail_total_cap=768,total_frame_cap=1565,runner_seconds=180,process_seconds=190,helper_executed=False,helper_adopted=False,runtime_started=False,known_observer_failure='Fixed4F0F final audio expectation remains in the executed source; original run ended FAIL_NATIVE_RECONSTRUCTION_AUDIO with actual6F0F preserved',coverage='Separate boat-associated, strengthened-player fixture; one explicit0f11-to4a77 switch; not an unmodified full-story run')
 (out/'prepared.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__':main()
