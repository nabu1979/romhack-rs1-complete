#!/usr/bin/env python3
"""Verify saved bounded material/initialization evidence; no emulator or writes to game."""
import argparse,hashlib,json,re
from pathlib import Path
from fixture import build,sha,need,CURRENT
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
STATE='8978ef78cfb5e8ce45f61bee1df92795e93aa4dc147041e0458fdb8715686fa4'
CORE='177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7'
RUNNER='024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96'
MENU_OBSERVER='0b97d42127a640938527da7c0fabab896644d9993e816e9ec1d2df7f608187e1'
BOUNDARY_OBSERVER='721e551729d87b12d4c660ba0079aae181b64ecc39b9b95da3f09a2b8aedcdf6'
STAND_OBSERVER='4aa43fad6941538fd468e9d6f0c1bca70d2d5f562b776d5add0736fba80b1cfe'
ORDER=[10,9,12,8,11,7]
def ranges(xs):
 out=[]
 for x in sorted(xs):
  if out and x==out[-1][1]+1:out[-1][1]=x
  else:out.append([x,x])
 return [[f'{a:05X}',f'{b:05X}']for a,b in out]
def diff(a,b):need(len(a)==len(b),'length');return {i for i,(x,y)in enumerate(zip(a,b))if x!=y}
def word(b,a):return int.from_bytes(b[a:a+2],'little')
def actors(r,standing,pre=False):
 for i in range(7,13):
  need(r[0x1165+i]==0,'cursor zero')
  need(r[0x1400+i]==0 and word(r,0x14ba+2*i)==0 and word(r,0x14f8+2*i)==0,'zero transient')
  need(r[0x143e+i]==(8 if standing else 0) and r[0x145d+i]==(10 if standing else 0x68),'actor type')
  need(word(r,0x147c+2*i)==(0xff if standing else 0x2a8),'actor event')
  need(r[0xa400+16*i:0xa402+16*i]==bytes([1,0xf1 if pre else 0]),'queue header/payload')
  x=0x79 if i<10 else 0x71;y=0x4a+(i-7)%3
  need(r[0x1127+2*i:0x1129+2*i]==bytes([x,y]),'original coordinates')
def check(a):
 s=a.sfc.read_bytes();w=a.wsc.read_bytes();p=a.current.read_bytes();state=a.state.read_bytes()
 for b,h,n in [(s,SFC,'SFC'),(w,WSC,'WSC'),(p,CURRENT,'current'),(state,STATE,'state'),(a.core.read_bytes(),CORE,'core'),(a.runner.read_bytes(),RUNNER,'runner')]:need(sha(b)==h,n+' pin')
 need(s[0xcfc94:0xcfc96]==bytes(2) and w[0x50494:0x50496]==bytes.fromhex('b506'),'descriptor origin')
 anchors=[(0x8210,0x823b),(0xc164,0xc1ad),(0xd18e,0xd1eb),(0xd169,0xd18e),(0x32ba,0x32fb),(0x2f68,0x2f7b),(0xcf21,0xcf39),(0xc3c4,0xc3d4),(0xd836,0xdb2b)]
 for lo,hi in anchors:need(s[lo:hi]==p[lo:hi],f'original code preserved {lo:06X}')
 need(s[0x8238:0x823b]==bytes.fromhex('82293f'),'menu BRL C164')
 asset=s[0x6ea00:0x6ec00];need(sha(asset)=='037b6e919a54841d27fe0685e033a5844459c72aae651f168a3f74e0d48bd85d','asset pin')
 artifacts={};results={};ids={};traces={}
 for name in ['menu_parent','menu_material','stand_v2_control','stand_v2_standing']:
  d=a.work/name;ids[name]=json.loads((d/'identity.json').read_text());meta=ids[name];trace=(d/'trace.tsv').read_text();traces[name]=trace;res=json.loads((d/'result.json').read_text());results[name]=res
  need(meta['exit_code']==0 and meta['diagnostic_count']==0,name+' runtime')
  log=(d/'runner.log').read_text();need(not log and not any(x in trace for x in ['LuaException','stack traceback']),name+' runtime output')
  for key,pin in [('state',STATE),('core',CORE),('runner',RUNNER)]:need(meta[key]['sha256']==pin,name+' '+key+' identity')
  for key,file in [('observer','observer.lua'),('job','job.lua')]:need(sha((d/file).read_bytes())==meta[key]['sha256'],name+' '+key+' artifact')
  ob=(d/'observer.lua').read_text();need('emu.setState'not in ob and 'snesVideoRam'not in ob and 'snesMemory)'in ob,name+' observer safety')
  if name.startswith('menu_'):
   need(meta['observer']['sha256']==MENU_OBSERVER,'menu observer pin');need('emu.write'not in ob,'menu observer read only')
   need(res==dict(frames=180,native_group_loads=1,native_vram_transfers=1,map_gfx_calls=0,restore_gfx_calls=1),'menu native refresh')
   for tag in ['FIELD_RESTORE','RESTORE_GFX_CALL','GROUP_GFX_LOAD','VRAM_TRANSFER','VRAM_TRANSFER_RETURN']:need(len(re.findall(r'\t'+tag+r'\t',trace))==1,'single '+tag)
  else:
   need(meta['observer']['sha256']==STAND_OBSERVER,'stand observer pin')
   need(ob.count('emu.write(')==1 and "assert(phase=='restore','setup write after initialization')"in ob,'setup-only writes')
   need(res==dict(result='HELD_WAKE_180',frames=1165,pos='754A',map='F910',stage=1,flagbyte=29,scope='5A20',waits=2),'held display')
   for tag in ['RESTORE_GFX_CALL','GROUP_GFX_LOAD','VRAM_TRANSFER','VRAM_TRANSFER_RETURN']:need(len(re.findall(r'\t'+tag+r'\t',trace))==1,'single native '+tag)
  artifacts[name]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(d.iterdir())if f.is_file()and f.suffix in ['.ram','.mss','.png','.tsv','.json','.lua','.log']}
 # Verify the exact descriptor-only ROM, including a recomputed checksum.
 material=bytearray(p);material[0xcfc94:0xcfc96]=bytes.fromhex('b506');material[0x7fdc:0x7fe0]=bytes(4);cs=(sum(material)+510)&65535;material[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 need((a.work/'material.sfc').read_bytes()==material and ids['menu_material']['rom']['sha256']==sha(material)and ids['menu_parent']['rom']['sha256']==CURRENT,'menu ROM identities')
 # Descriptor-only pair: no other WRAM differs after native menu return.
 m0=(a.work/'menu_parent/final.ram').read_bytes();m1=(a.work/'menu_material/final.ram').read_bytes();md=diff(m0,m1)
 need(len(md)==409 and md<=set(range(0x1c000,0x1c200)),'menu outside preservation');need(m1[0x1c000:0x1c200]==asset,'native loaded asset')
 need((a.work/'menu_parent/final.png').read_bytes()==(a.work/'menu_material/final.png').read_bytes(),'unchanged current visuals')
 b0=(a.work/'stand_v2_control/pre_transform.ram').read_bytes();b1=(a.work/'stand_v2_standing/pre_transform.ram').read_bytes();need(b0==b1,'full WRAM identical before conversion');actors(b0,False,True)
 c0=(a.work/'stand_v2_control/final.ram').read_bytes();c1=(a.work/'stand_v2_standing/final.ram').read_bytes();actors(c0,False);actors(c1,True)
 for r in [b0,b1,c0,c1]:need(r[0x1c000:0x1c200]==asset,'asset retained')
 intended=set(range(0x1445,0x144b))|set(range(0x1464,0x146a))|set(range(0x148a,0x1496));oam={0x1a00+16*i+4*j+k for i in range(7,13)for j in range(4)for k in [2,3]};scratch={0x18fa,0x18fb};stack=set(range(0x1ef3,0x1ef7));fd=diff(c0,c1)
 need(fd==intended|oam|scratch|stack and len(fd)==78,'enumerated final differences')
 for lo,hi in [(0x1127,0x1184),(0x1400,0x1536),(0xa400,0xa5f0)]:need(not (diff(c0[lo:hi],c1[lo:hi])-{i-lo for i in intended if lo<=i<hi}),'outside actor state preservation')
 need(c0[0x1127:0x1165]==b0[0x1127:0x1165] and c1[0x1127:0x1165]==b1[0x1127:0x1165],'all actor coordinates retained')
 for name,standing in [('stand_v2_control',False),('stand_v2_standing',True)]:
  built,meta=build(p,standing);rom=a.work/('probe_standing.sfc'if standing else'probe_control.sfc');need(rom.read_bytes()==built,'reproduced probe');need(sha(built)==ids[name]['rom']['sha256'],'ROM run identity')
  writes=re.findall(r'(\d+)\tNATIVE47_([0-9A-F]{5})_([0-9A-F]{2})\tpc=00:AF78',traces[name]);expected=[]
  for i in ORDER:
   for x,v in [(0x1165+i,0),(0x147c+2*i,255 if standing else 168),(0x147d+2*i,0 if standing else 2),(0x145d+i,10 if standing else 104),(0x143e+i,8 if standing else 0)]:expected.append(('985',f'{x:05X}',f'{v:02X}'))
  need(writes==expected,'30 ordered native47 writes')
  sw=(a.work/name/'setup_writes.tsv').read_text().splitlines()[1:];need(len(sw)==130 and sum(x.split('\t')[1]!=x.split('\t')[2]for x in sw)==9,'explicit 130 writes 9 changed')
  need(not any(0x1100<=int(x.split('\t')[0],16)<0x1600 for x in sw),'no setup actor writes')
  need((a.work/name/'pre_transform.png').read_bytes()!=(a.work/name/'final.png').read_bytes(),'display advanced')
 need((a.work/'stand_v2_control/setup_writes.tsv').read_bytes()==(a.work/'stand_v2_standing/setup_writes.tsv').read_bytes(),'same explicit setup')
 # Read-only native-PC normalization. One source was already at NMI entry.
 boundary={}
 for side in ['control','standing']:
  name='boundary_'+side;d=a.work/name;meta=json.loads((d/'identity.json').read_text());res=json.loads((d/'result.json').read_text());boundary[side]=res
  need(meta['exit_code']==0 and meta['diagnostic_count']==0 and not(d/'runner.log').read_text(),'boundary runtime');need(meta['observer']['sha256']==BOUNDARY_OBSERVER,'boundary observer pin')
  for key,pin in [('core',CORE),('runner',RUNNER)]:need(meta[key]['sha256']==pin,'boundary '+key)
  need(meta['state']['sha256']==sha((a.work/('stand_v2_'+side)/'final.mss').read_bytes()),'boundary source')
  for key,file in [('observer','observer.lua'),('job','job.lua')]:need(meta[key]['sha256']==sha((d/file).read_bytes()),'boundary artifact')
  need('emu.write'not in(d/'observer.lua').read_text()and 'emu.setState'not in(d/'observer.lua').read_text(),'read-only boundary')
  need(res==dict(frames=1 if side=='control'else 0,pc='00:8488',a=1,x=247,y=32,p=36,d=4608,db=0,sp=7922),'native same-PC CPU state')
  artifacts[name]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes()))for f in sorted(d.iterdir())if f.is_file()}
 normalized=(a.work/'boundary_standing/boundary.ram').read_bytes();nd=diff(c0,normalized)
 need(nd==intended|oam|scratch|{0x1ef4} and len(nd)==75,'native NMI normalized differences')
 need(c0[0x1ef3:0x1ef7]==bytes.fromhex('203e8900')and normalized[0x1ef3:0x1ef7]==bytes.fromhex('203b8900'),'hardware NMI return frame')
 need(s[0x93b:0x940]==bytes.fromhex('ad0612d0fb'),'original vblank busy loop')
 need(re.search(r'HELD_WAKE_180\tpc=00:8488\ta=0001\tx=00F7\ty=0020\tp=24\td=1200\tdb=00\tsp=1EF2',traces['stand_v2_control'])is not None,'original control CPU boundary')
 # Negative controls for initial-state assumptions, exact unchanged coordinates and end fields.
 negatives=0
 for addr in [0x116c,0x1407,0x14c8,0x1506,0x1135,0xa470,0xa471,0x1445,0x1464,0x148a]:
  bad=bytearray(b0);bad[addr]^=1
  try:actors(bad,False,True)
  except ValueError:negatives+=1
  else:raise ValueError('undetected initial-state mutation '+hex(addr))
 return dict(status='BOUNDED_NATIVE_MATERIAL_AND_ZERO_TRANSIENT_INITIALIZATION_PASS',identities=dict(original_sfc=SFC,original_wsc=WSC,current_fixture=CURRENT,state=STATE,core=CORE,runner=RUNNER),native_refresh=dict(input='Y frames30..31; B100..101',source='01:8210 event0400; 01:8238 BRL C164; 01:C170 -> D18E; D169 transfer',calls_per_run=1,asset_sha256=sha(asset),staging='7F:C000..C1FF',paired_final_wram_differences=len(md),all_differences_in_staging=True),initialization=dict(actors='07..0C in place',no_new_actor_slots=True,no_new_ram=True,initial_zero_transient_state_pinned=True,native47_writes_per_run=30,native_queue='4A actor 01 00 before enabling settings08; reset cursor only under pinned full-byte-zero condition',full_wram_before_conversion_identical=True,paired_final_wram_differences=len(fd),intended_fields=len(intended),target_oam_tile_attribute_bytes=len(oam),renderer_scratch=[f'{i:05X}'for i in sorted(scratch)],nmi_entry_stack_bytes=[f'{i:05X}'for i in sorted(stack)],normalized_same_pc_wram_differences=len(nd),normalized_saved_pc_difference='1EF4:3E versus3B, native00:893B/893E vblank loop',all_actor_coordinates_preserved=True,all_other_actor_state_preserved=True,final_difference_ranges=ranges(fd)),display=dict(held_wake_frames=180,run_end_frame=1165,png='stand_v2_standing/final.png',all_six_standing=True,visual_inspection='Actual native PNG inspected; original wake text readable.'),runtime=results,boundary_observations=boundary,negative_controls=negatives,source_anchors=[dict(offset=f'{lo:06X}',bytes=hi-lo,sha256=sha(s[lo:hi]))for lo,hi in anchors],artifacts=artifacts,limits=['Temporary material/init test ROMs only; stable fixture unchanged.','Sequential transformation timing and departure routes were not implemented or tested.','WSC/SFC pixel identity is not proven.','Zero-transient prepared state only; no general actor-state rebuild.','No map-reload/B8 condition changes or persistence claim.','NPC scheduler cursor activation after closing dialogue remains outside this held-display proof.','One initial control exploration was invalidated because its observer counted menu choices; a matching run was interrupted. Neither is a PASS.','No Unit9/Unit10 overall completion or production architecture claim.'])
def main():
 ap=argparse.ArgumentParser()
 for n in ['sfc','wsc','current','state','core','runner','work','output']:ap.add_argument('--'+n,type=Path,required=True)
 a=ap.parse_args();m=check(a);a.output.write_text(json.dumps(m,indent=2)+'\n');print(m['status'])
if __name__=='__main__':main()
