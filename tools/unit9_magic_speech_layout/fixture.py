#!/usr/bin/env python3
"""Layout-only native text pair. Cross-ROM unused-tail seam, not an own-ROM prefix."""
import hashlib
BASE='4ed5b13720751c0eaac777ca016b6f42d0f2767e6d96d76f7a912f9559156ad9'
STATE='bb844447ed3bf5a2351b36bcc4b36ac4b0d52263302367ee6a0b28d8d3220255'
STABLE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
CONTRACT='ec6049cd7c145e17980dfce416c659df41c0167cd42b684c355d152b59ab863b'
TEXT=bytes.fromhex('108CF6B7FFAF91A19910949CFF8B8D9F8F8DB28F')
START=0xc354; END=0xc379; OFFSET=0x114354
FRAME_CAP=128; RUNNER_SECONDS=90; PROCESS_SECONDS=110

def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def build(base,stable,side):
 need(sha(base)==BASE and sha(stable)==STABLE,'pinned base and stable')
 need(side in ('candidate','control'),'pair side')
 need(stable[0x1142b0:0x1142c4]==TEXT,'exact established native adaptation, stable offset1142B0')
 need(base[OFFSET:OFFSET+2]==b'\x00\xff','unfetched old boundary')
 body=(TEXT[:1]+bytes.fromhex('30c7130c')+TEXT[1:] if side=='candidate' else TEXT)+bytes.fromhex('1215')
 need(len(body)<END-START,'bounded native fragment, no end change')
 b=bytearray(base);b[OFFSET:OFFSET+len(body)]=body
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 changes=[i for i,(x,y)in enumerate(zip(base,b))if x!=y]
 need(all(0x7fdc<=i<0x7fe0 or OFFSET<=i<OFFSET+len(body)for i in changes),'only unused tail and checksum')
 need(b[OFFSET+len(body):]==base[OFFSET+len(body):],'all untouched tail and code preserved')
 need(b[0x10e100:0x110000]==base[0x10e100:0x110000],'bridge, twelve registrations, helpers unchanged')
 wait=START+len(body)-2
 return bytes(b),dict(side=side,status='TEMPORARY_LAYOUT_ONLY',base_sha256=BASE,sha256=sha(b),body_hex=body.hex(),body_bytes=len(body),unused_tail_bytes=END-START,remaining_tail_bytes=END-START-len(body),start=START,wait=wait,close=wait+1,end=END,changed_offsets=changes,cross_ROM_unused_tail_compatibility=True,own_ROM_prefix_claim=False,new_persistent_RAM=0,setup_game_writes=0,native_30_operand=0xc7 if side=='candidate'else None)

def source_check(original,wsc,stable,contract,ram):
 import json
 need(sha(original)==SFC and sha(wsc)==WSC and sha(stable)==STABLE and sha(contract)==CONTRACT,'source identities')
 c=json.loads(contract);spans=[]
 for s in c['spans']:
  b=original if s['rom']=='SFC'else wsc;lo=int(s['start'],16);hi=int(s['end_exclusive'],16)
  need(sha(b[lo:hi])==s['sha256'],'source span '+s['start']);spans.append(dict(rom=s['rom'],start=s['start'],end_exclusive=s['end_exclusive'],sha256=s['sha256']))
 need(stable[0x1142b0:0x1142c4]==TEXT and wsc[0xa2651:0xa2667]==bytes.fromhex('108cf6b7feaf91a19910949cfe8b8d9f3fd2b28f1215'),'adapted and official exact text')
 need(len(ram)==0x20000 and ram[0x100b:0x100d]==bytes.fromhex('754a'),'all-awake player position')
 need(ram[0x15fa]==ram[0x128a]==ram[0x1600]==0,'direction0 and window absent')
 need(ram[0x16bc]==0,'no text delay')
 oam=ram[0x1a70:0x1a80];need(oam==bytes.fromhex('b86f0023c06f0123b877022bc077032b'),'actual actor07 OAM')
 need(original[0x1a0c0:0x1a0c8]==bytes.fromhex('0890400101100600'),'13/0C original native template')
 # Native9AAA: XY nibble naming differs from screen axes. C -> (C-1)*2-1=21;7 ->2*7-1=13.
 x=(((0xc-1)*2)-1)*8;y=(2*7-1)*8;shape=0
 need((x,y,shape)==(168,104,0),'native30C7 target')
 tail=[]
 for n in range(12):
  dx,w=original[0x1e8a+2*n:0x1e8a+2*n+2];tail.append([y+n,x+dx,x+dx+w])
 need(tail[-1]==[115,179,183],'native tail region beside actor07')
 return dict(status='SOURCE_CHECKED_NO_RUNTIME',spans=spans,contract_sha256=CONTRACT,text_provenance='Existing native adaptation at pinned stable fixture1142B0..1142C3; source WSC0A2651..0A2666. Not text found in original1MiB SFC.',text=TEXT.hex(),hero_world='75:4A',actor07_world='79:4A',actor07_oam_bounds=[184,111,199,126],direction=0,target=[x,y],shape=shape,tail_spans=tail,wsc_world_region='78:4A, immediately left of awake0D mapped to native07',interpretation='Native geometry/granularity adaptation, not pixel equality or speaker identity; CE is contact direction.',stop='00:DD14 before native12 zero-input BEQ to DCFF, after native display upload and first input-wait pump; never execute15 or fetch leftovertail.',frame_cap=FRAME_CAP,runner_seconds=RUNNER_SECONDS,process_seconds=PROCESS_SECONDS,cap_basis='18glyphs at native16BC=0, two line commands and one construction;128 endframes is a fail ceiling, not success or337th interpreter opportunity.')
