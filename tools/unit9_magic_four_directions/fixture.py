#!/usr/bin/env python3
"""Bounded accepted-scene connection: native speech, official procession, late return."""
import argparse,json
from pathlib import Path
import prefix_fixture as prefix
from prefix_fixture import sha,need,le,Code,XY,STABLE,ORIGINAL,bank,bus
SCRATCH=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
ORDER=[10,8,12,9,11,7]
PREFIX={a:i for i,a in enumerate(ORDER)}
# Tuple is drained endpoint and next literal source command. Native owns cursors.
ROUTES={7:[(0x4a79,0x32),(0x4a77,0x12),(0x4c77,0x32),(0x4c75,0x14),(0x5075,2)],8:[(0x4b79,0x34),(0x4b75,0x16),(0x5175,2)],9:[(0x4c79,0x34),(0x4c75,0x16),(0x5275,2)],10:[(0x4a71,0x42),(0x4a73,0x12),(0x4c73,0x42),(0x4c75,0x14),(0x5075,2)],11:[(0x4b71,0x44),(0x4b75,0x16),(0x5175,2)],12:[(0x4c71,0x44),(0x4c75,0x16),(0x5275,2)]}
COUNTS={a:len(r)+3 for a,r in ROUTES.items()}
SENTINEL=0xc3cc;END=0xc3d7

def scope(q,fail):
 prefix.scope(q,END,fail);q.p('c220ad9c12c9'+le(SENTINEL));q.br('D0',fail);q.p('e220ad0016');q.br('D0',fail)
def hardware(q,fail,entry=False):
 for a in range(7,13):
  n=COUNTS[a]
  for code in ['e220ad'+le(0x143e+a)+(''if entry else'29fc')+'c908','ad'+le(0x145d+a)+'c90a','c220ad'+le(0x147c+2*a)+'c9ff00','e220af'+le(0xa400+16*a)+'7ec9'+bytes([n]).hex(),'c220af'+le(0xa400+16*a+n-2)+'7ec98080','e220af'+le(0xa400+16*a+n)+'7e']:
   q.p(code);q.br('D0',fail)
  if entry:
   q.p('e220ad'+le(0x1400+a));q.br('D0',fail)
   for code in ['c220ad'+le(0x1127+2*a)+'c9'+le(XY[a]),'ad'+le(0x14ba+2*a)+'0d'+le(0x14f8+2*a),'e220ad'+le(0x1165+a)]:q.p(code);q.br('D0',fail)
   for j in range(1,n-2):q.p('af'+le(0xa400+16*a+j)+'7e');q.br('D0',fail)
def build(stable,original,side,exposure=344):
 need(side in ['candidate','control'] and 3<=exposure<=344,'bounded side/exposure')
 b,pm=prefix.build(stable,original,'candidate');b=bytearray(b);base=bytes(b)
 fragments=b''.join(bytes([0x4a,a,COUNTS[a]])+bytes(COUNTS[a]-3)+bytes.fromhex('808000')+prefix.op47(0x1165+a,0) for a in range(7,13))
 need(len(fragments)==82,'six native fragments82')
 old=base[0x11435e:0x114383];need(old[:2]==bytes.fromhex('00ff'),'old sentinel')
 speech=stable[0x1142b0:0x1142c4];need(len(speech)==20,'text20');speech=speech[:1]+bytes.fromhex('00ff130c' if prefix.FOUR else '30c7130c')+speech[1:]+bytes.fromhex('1215');tail=stable[0x1142c6:0x1142cf];need(tail==bytes.fromhex('29b8021115101500ff'),'existing late tail');new=bytes.fromhex('00ff')+speech+fragments+bytes.fromhex('00ff')+tail;need(len(new)==121 and 0xc35e+len(new)==END,'genuine event extension')
 edits=[(0x11435e,new)]
 # All registered rows and templates remain byte-identical; genuine new end operands.
 for lo,hi in [(0x100000+(pm['bridge_labels']['entry']&65535),0x100000+(pm['bridge_labels']['entry']&65535)+pm['bridge_bytes']),(0x10ea00,0x10f6e0)]:
  data=base[lo:hi];oldop=bytes.fromhex('ad9f12c983c3');need(oldop in data,'end compare');data=data.replace(oldop,bytes.fromhex('ad9f12c9'+le(END)));edits.append((lo,data))
 data=base[0x10e800:0x10e91b]
 for oldop,newop in [('a9838d9f12a9c38da012','a9d78d9f12a9c38da012'),('ad9c12c981c3','ad9c12c9d5c3')]:
  oldop=bytes.fromhex(oldop);need(data.count(oldop)==1,'inherited end operand');data=data.replace(oldop,bytes.fromhex(newop))
 edits.append((0x10e800,data))
 g=Code(0xf6e0);g.mark('gateway');scope(g,'delegate');hardware(g,'delegate',True);g.mark('route_entry');g.long('22','scene_entry');g.mark('route_return');g.p('c220a9'+le(SENTINEL+2)+'8d9c12c2307afa6828');g.mark('final_resume');g.p('5ca5a000');g.mark('delegate');g.p('5c'+le(pm['bridge_labels']['delegate']&65535)+bank())
 s=Code(0xfc00);s.mark('scene_entry');s.p('8b0b');frame=bytes.fromhex('a55a0000')+b''.join((36*PREFIX[a]).to_bytes(2,'little')+bytes([0,0xc7])for a in range(7,13))+bytes.fromhex('963cc3695aa5699642bd18e7');need(len(frame)==40,'layout40')
 words=[int.from_bytes(frame[j:j+2],'little')for j in range(0,40,2)]
 for w in reversed(words):s.p('f4'+le(w))
 s.mark('locals_ready');s.p('e220a90148abf400182b');s.mark('loop');s.p('c220a3031a');s.mark('update_write');s.p('8303e220');s.mark('pump');s.p('22038000')
 for a in [0xe980,0xe987,0xe98e,0xe995,0xe99c,0xe99c,0xe99c,0xe99c]:s.p('22'+le(a)+bank())
 s.jump('controller_begin')
 q=Code(0xd200);q.mark('controller_begin');scope(q,'fail');hardware(q,'fail');q.p('c220a303c9'+le(exposure+1));q.br('B0','fail')
 pubs=[];localwrites=[]
 for a in range(7,13):
  route=ROUTES[a];n=COUNTS[a];ro=5+4*(a-7);po=ro+2;tag=str(a);done='actor_done_'+tag
  def phase(v,label):q.p('e220a9'+bytes([v]).hex());q.mark(label);q.p('83'+bytes([po]).hex());localwrites.append({'label':label,'offset':po-1,'bytes':1,'kind':'phase'})
  q.mark('actor_begin_'+tag);q.p('e220a3'+bytes([po]).hex()+'c9'+bytes([n]).hex());q.br('F0',done);q.p('e220ad'+le(0x1400+a));q.br('D0',done)
  q.p('c220ad'+le(0x14ba+2*a)+'0d'+le(0x14f8+2*a));q.br('D0',done);q.p('e220a3'+bytes([po]).hex());q.br('F0','leading_'+tag);q.p('c220')
  q.p('a3'+bytes([ro]).hex());q.br('F0','ready_'+tag);q.p('3a');q.mark('R_write_'+tag);q.p('83'+bytes([ro]).hex());localwrites.append({'label':'R_write_'+tag,'offset':ro-1,'bytes':2,'kind':'R'});q.jump(done)
  q.mark('leading_'+tag);phase(1,'leading_phase_write_'+tag);q.jump(done);q.mark('ready_'+tag)
  if side=='control':
   q.p('c220ad'+le(0x1127+2*a)+'c9'+le(XY[a]));q.br('D0','fail');q.p('e220ad'+le(0x1165+a)+'c901');q.br('D0','fail');q.p('c220a303c9'+le(exposure));q.br('D0',done);phase(n,'control_phase_write_'+tag);q.jump(done)
  else:
   q.p('e220a3'+bytes([po]).hex())
   for phase_no in range(1,n):q.p('c9'+bytes([phase_no]).hex());q.br('F0','route_'+tag+'_'+str(phase_no))
   q.jump('fail')
   for j,(xy,cmd)in enumerate(route,1):
    label='route_'+tag+'_'+str(j);q.mark(label);q.p('c220ad'+le(0x1127+2*a)+'c9'+le(xy));q.br('D0',done);q.p('e220ad'+le(0x1165+a)+'c9'+bytes([j]).hex());q.br('D0',done)
    if j>1:q.p('af'+le(0xa400+16*a+j-1)+'7ec9'+bytes([route[j-2][1]&0xf0]).hex());q.br('D0','fail')
    q.p('af'+le(0xa400+16*a+j)+'7e');q.br('D0','fail');q.p('a9'+bytes([cmd]).hex());pl='publish_'+tag+'_'+str(j);q.mark(pl);q.p('8f'+le(0xa400+16*a+j)+'7e');pubs.append(dict(label=pl,actor=a,slot=j,xy=xy,command=cmd,previous=(route[j-2][1]&0xf0)if j>1 else 0))
    phase(j+1,'phase_write_'+tag+'_'+str(j));q.jump(done)
   for j in [n-2,n-1]:
    q.mark('route_'+tag+'_'+str(j))
    for code in ['c220ad'+le(0x1127+2*a)+'c98080','e220ad'+le(0x1165+a)+'c9'+bytes([n]).hex(),'af'+le(0xa400+16*a+n-3)+'7ec902']:
     q.p(code);q.br('D0','fail')
    phase(j+1,'tail_phase_write_'+tag+'_'+str(j));q.jump(done)
  q.mark(done);q.p('ea')
 q.jump('controller_done')
 s.mark('controller_done');s.p('e220ea');s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in SCRATCH:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved')
 for a in range(7,13):s.mark('owned_'+str(a));s.p('a9'+bytes([a]).hex()+'22a3e9'+bank())
 s.mark('sweep_services_done')
 for a in reversed(SCRATCH):s.p('6885'+bytes([a]).hex())
 s.p('2babc2307afa6828');s.mark('sweep_restored');s.p('e220')
 for a in range(7,13):s.p('a3'+bytes([7+4*(a-7)]).hex()+'c9'+bytes([COUNTS[a]]).hex());s.br('D0','not_done')
 s.mark('positive');s.mark('locals_done');s.p('c2203b186928001b2babe220');s.mark('scene_return');s.p('6b');s.mark('not_done');s.p('c220a303c9'+le(exposure));s.br('B0','fail');s.jump('loop');s.mark('fail');s.p('80fe')
 labels=g.labels|s.labels|q.labels;gateway=g.done(labels);scene=s.done(labels);controller=q.done(labels)
 need(g.org+len(gateway)<=s.org and s.org+len(scene)<=0x10000 and q.org+len(controller)<=0xe100,f'code fit {len(gateway)} {len(scene)} {len(controller)}')
 need(base[0x114383:0x1143d7]==b'\xff'*84,'event extension FF')
 for off,data in [(0x10f6e0,gateway),(0x10fc00,scene),(0x10d200,controller)]:need(base[off:off+len(data)]==b'\xff'*len(data),'verified free code');edits.append((off,data))
 miss=(pm['bridge_labels']['registered']&65535)-3;edits.append((0x100000+miss,bytes.fromhex('82')+((g.org-miss-3)&65535).to_bytes(2,'little')))
 for off,data in edits:b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 need(b[0x2172:0x2176]==stable[0x2172:0x2176],'common hook unchanged')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_ACCEPTANCE_CONNECTION',side=side,sha256=sha(b),stable_sha256=STABLE,prefix_base_sha256=sha(base),prefix_metadata=pm,labels={k:bus(v) for k,v in(s.labels|q.labels).items()},gateway_labels={k:bus(v) for k,v in g.labels.items()},frame_words=words,frame_hex=frame.hex(),local_bytes=40,script_end=END,sentinel=SENTINEL,exposure_cap=exposure,departure_order=ORDER,prefix_counts=PREFIX,routes=ROUTES,counts=COUNTS,publications=pubs,local_writers=localwrites,scene_bytes=len(scene),gateway_bytes=len(gateway),controller_bytes=len(controller),edits=[dict(offset=o,bytes=len(x))for o,x in edits],fragment_hex=fragments.hex(),speech_start=0xc360,speech_wait=0xc378,speech_close=0xc379,queue_start=0xc37a,late_setter=0xc3ce,final_sentinel=0xc3d5,body_hex=new.hex(),new_persistent_RAM=0,fresh_own_ROM_prefix_required=True,compatibility_seam=False)
def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--side',choices=['candidate','control'],required=True);a=p.parse_args();b,m=build(a.stable.read_bytes(),a.original.read_bytes(),a.side);a.out.mkdir(parents=True,exist_ok=True);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:m[k]for k in ['sha256','scene_bytes','gateway_bytes','controller_bytes','script_end','sentinel']}))
if __name__=='__main__':main()
