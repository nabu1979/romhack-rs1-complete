#!/usr/bin/env python3
import argparse,json,struct
from pathlib import Path
from fixture import build,need,sha,COUNTS
p=argparse.ArgumentParser();p.add_argument('--stable',type=Path,required=True);p.add_argument('--original',type=Path,required=True);p.add_argument('--wsc',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
stable=a.stable.read_bytes();original=a.original.read_bytes();wsc=a.wsc.read_bytes();b,m=build(stable,original,'candidate');pm=m['prefix_metadata'];rows=pm['registrations']
need(b[0x114200:0x1142ac]==stable[0x114200:0x1142ac],'native acceptance/loss unchanged')
need(len(rows)==13 and [x['last']for x in rows]==[1,56,57,112,113,168,169,224,225,280,281,336,337],'13 bounded opportunities')
need(rows[-1]['before']==336 and rows[-1]['last']==337 and rows[-1]['mask']==63 and rows[-1]['mode']==1 and rows[-1]['R_offset']==5,'337 semantic record')
need(rows[-1]['frame_words'][1]==336 and rows[-1]['frame_words'][2]==0 and rows[-1]['frame_words'][3]==0xc701,'empty at next opportunity')
need(m['script_end']==0xc3cd<0xc400 and b[0x1143cb:0x1143cd]==bytes.fromhex('00ff'),'bounded original event rootjump')
need(b[0x1143c4:0x1143cd]==stable[0x1142c6:0x1142cf],'exact original late tail')
need(b[0x114356:0x114370]==bytes.fromhex('1030c7130c8cf6b7ffaf91a19910949cff8b8d9f8f8db28f1215'),'one dialogue before queues')
for row in rows:
 off=pm['scene_labels']['registration_table']-0x210000+0x100000+rows.index(row)*16
 actual=struct.unpack('<HHHHHBBBBH',b[off:off+16]);need(actual[:5]==(row['source'],row['continuation'],row['frame_tail'],row['before'],row['last']),'native registration pointer')
 off=row['frame_offset']+0x100000;need(b[off:off+40]==bytes.fromhex(row['frame_hex']),'native40 template')
need(pm['scene_labels']['registration_table']==0x21e220 and pm['scene_labels']['frame_templates']==0x21f440,'verified allocation')
spans=[(0x269b,0x26aa),(0x47bd,0x47e9),(0x2190,0x21ab),(0x23c6,0x23ef),(0x2151,0x2154),(0x20d7,0x2151),(0x1fa7,0x1fb4),(0x1345,0x1349),(0xc0da,0xc0ff),(0xd604e,0xd604f),(0xe281e,0xe2822)]
for lo,hi in spans:need(b[lo:hi]==stable[lo:hi]==original[lo:hi],f'original native span {lo:06X}')
need(original[0xd604e:0xd604f]==b'\x1a' and original[0xe281e:0xe2822]==bytes.fromhex('4e604f60'),'native00FF event exact')
need(b[0x2172:0x2176]==stable[0x2172:0x2176],'commonhook preserved')
allowed=set(range(0x7fdc,0x7fe0))
for edit in pm['edits']+m['edits']:allowed.update(range(edit['offset'],edit['offset']+edit['bytes']))
diff=[i for i,(x,y)in enumerate(zip(stable,b))if x!=y];need(set(diff)<=allowed,'only declared temporary ROM edits')
r=dict(status='OFFLINE_ACCEPTANCE_CONNECTION_CHECKED_NO_RUNTIME',sha256=sha(b),stable_sha256=sha(stable),original_sha256=sha(original),wsc_sha256=sha(wsc),script_end=m['script_end'],layout={k:m[k]for k in ['speech_start','speech_wait','speech_close','queue_start','sentinel','late_setter','final_sentinel']},registry_rows=13,wake_opportunities=337,departure_opportunities=344,controller_bytes=m['controller_bytes'],gateway_bytes=m['gateway_bytes'],scene_bytes=m['scene_bytes'],new_persistent_RAM=0,artificial_endpoint=True,unchanged_native_spans=[dict(start=lo,end=hi,sha256=sha(original[lo:hi]))for lo,hi in spans],changed_bytes=len(diff),overall_frame_cap=2100,phase_caps=dict(approach=1200,wake=338,speech=96,departure=346,return_=64),stop='01:C0DA before executing original PLD; do not consume pending work at01:C0FC',not_claimed=['natural full story','refusal','revisit','Unit7 final state model','Unit9 whole PASS','Unit10'])
a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r))
