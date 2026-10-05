#!/usr/bin/env python3
"""Guarded temporary Unit9 boarding, pre-move, nine routes and delayed grant."""
from pathlib import Path
import argparse,hashlib,json,struct
BASE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
SCRATCH=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
ROUTES={7:((-8,-2),[0x48],[0x42,0x17]),8:((3,7),[0x24,0x32,0x25,0x31],[0x32,0x23]),9:((5,9),[0x2b,0x35],[0x38]),10:((-4,-9),[0x17,0x45],[0x42,0x22,0x44]),11:((2,-6),[0x14,0x32],[0x34,0x17]),12:((8,1),[0x36,0x23,0x32],[0x32,0x23]),13:((-6,7),[0x29,0x46],[0x48]),14:((-8,0),[0x46,0x22,0x42],[0x48]),15:((5,-10),[0x18,0x35],[0x33,0x17])}
DELAYS=[0,0,99,99,108,180,180,288,288]
PREFIXES=[[0],[0],[0,0xeb],[0,0xeb],[0,0xec],[0,0xea,0xea],[0,0xea,0xea],[0,0xea,0xea,0xec],[0,0xea,0xea,0xec]]
CAP=667 # max(R +16*total_tiles +approach_commands +departure_commands +7)
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def le(n):return int(n&65535).to_bytes(2,'little').hex()
def hb(n):return f'{n&255:02x}'
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,k):need(k not in self.labels,'unique '+k);self.labels[k]=self.org+len(self.b)
 def br(self,op,k):self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,k))
 def jump(self,k):self.p('820000');self.fix.append((len(self.b)-2,k))
 def done(self):
  for i,k in self.fix:
   need((self.labels[k]>>16)==(self.org>>16),'same-bank relative branch');self.b[i:i+2]=((self.labels[k]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def off(bus):return(bus>>16)*0x8000+(bus&0x7fff)
def call(q,bus):q.p('22'+(bus&0xffff).to_bytes(2,'little').hex()+hb(bus>>16))
def checks(q,items,fail='fail'):
 for s in items:q.p(s);q.br('D0',fail)
def advance(xy,cmd):
 x,y=xy;d=cmd>>4;n=cmd&15
 if d==1:y+=n
 elif d==2:y-=n
 elif d==3:x-=n
 elif d==4:x+=n
 else:raise ValueError('cardinal command')
 return(x,y)
def scope(q,end,sentinel,stack=False):
 checks(q,['e220ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc921','ad80182980','ad0518','adfc10c903','adfb10c903','ad7c18c91d','c220ad0a18','adf618','ad9c12c9'+le(sentinel),'ad9f12c9'+le(end),'ade01529ff0fc9f400'])
 if stack:checks(q,['ad0b10c305','ad2b11c305','e220adf910c307'])
 else:checks(q,['e220adf91029f0c920'])
def make_actor(actor,org,audio):
 q=Code(org);i=actor-7;ro=11+3*i;po=ro+2;origin=8;spawn,approach,departure=ROUTES[actor];K=len(approach);J=len(departure);N=K+J+7;queue=0xa400+16*actor
 q.mark('actor_entry');checks(q,['e220ad'+le(0x143e+actor)+'29fcc91c','ad'+le(0x145d+actor)+'c942','c220ad'+le(0x147c+2*actor)+'c9ff00','e220af'+le(queue)+'7ec9'+hb(N),'ad'+le(0x1165+actor)+'29f0'])
 q.p('a3'+hb(po)+'c9'+hb(N));q.br('F0','done');q.br('B0','fail')
 q.p('ad'+le(0x1400+actor));q.br('D0','done');q.p('c220ad'+le(0x14ba+2*actor)+'0d'+le(0x14f8+2*actor));q.br('D0','done')
 q.p('e220a3'+hb(po));q.br('F0','leading');q.p('c220a3'+hb(ro));q.br('F0','dispatch');q.p('3a');q.mark('R_decrement');q.p('83'+hb(ro));q.jump('done')
 def phase(n,tag):q.p('e220a9'+hb(n));q.mark(tag);q.p('83'+hb(po))
 q.mark('leading');phase(1,'leading_write');q.jump('done');q.mark('dispatch');q.p('e220a3'+hb(po))
 for n in range(1,N):q.p('c9'+hb(n));q.br('F0','phase_'+str(n))
 q.jump('fail');publications=[];beats=[]
 def endpoint(xy,cursor,wait=True):
  for j,v in enumerate(xy):q.p('e220a3'+hb(origin+j)+'1869'+hb(v)+'cd'+le(0x1127+2*actor+j));q.br('D0','done'if wait else'fail')
  q.p('ad'+le(0x1165+actor)+'c9'+hb(cursor));q.br('D0','done'if wait else'fail')
 def publish(n,slot,cmd,xy,previous=None):
  q.mark('phase_'+str(n));endpoint(xy,slot)
  if previous is not None:checks(q,['af'+le(queue+slot-1)+'7ec9'+hb(previous&0xf0)])
  checks(q,['af'+le(queue+slot)+'7e']);q.p('a9'+hb(cmd));q.mark('publish_'+str(n));q.p('8f'+le(queue+slot)+'7e');phase(n+1,'phase_write_'+str(n));q.jump('done');publications.append(dict(phase=n,slot=slot,command=cmd,endpoint=list(xy),previous=previous))
 q.mark('phase_1');checks(q,['c220ad'+le(0x1127+2*actor)+'c98080','e220ad'+le(0x1165+actor)+'c901','af'+le(queue+1)+'7e'])
 for j,v in enumerate(spawn):q.p('a3'+hb(origin+j)+'1869'+hb(v)+'8f'+le(queue+2+j)+'7e')
 q.p('a902');q.mark('publish_spawn');q.p('8f'+le(queue+1)+'7e');phase(2,'spawn_phase_write');q.jump('done');xy=spawn
 for j,cmd in enumerate(approach):publish(2+j,4+j,cmd,xy,approach[j-1]if j else None);xy=advance(xy,cmd)
 arrival=xy;dep_slot=4+K
 q.mark('phase_'+str(K+2));endpoint(arrival,dep_slot);checks(q,['af'+le(queue+dep_slot)+'7e']);phase(K+3,'middle_zero_write');q.jump('done')
 q.mark('phase_'+str(K+3));endpoint(arrival,dep_slot,False);q.mark('logical08');call(q,audio);q.mark('audio_return');phase(K+4,'sound_phase_write');q.jump('done');beats.append(dict(phase=K+3,endpoint=list(arrival),slot=dep_slot))
 for j,cmd in enumerate(departure):publish(K+4+j,dep_slot+j,cmd,xy,departure[j-1]if j else None);xy=advance(xy,cmd)
 hide_slot=4+K+J;publish(K+J+4,hide_slot,2,xy,departure[-1]);hidephase=K+J+5
 for n in [hidephase,hidephase+1]:
  q.mark('phase_'+str(n));checks(q,['c220ad'+le(0x1127+2*actor)+'c98080','e220ad'+le(0x1165+actor)+'c9'+hb(N),'af'+le(queue+hide_slot)+'7ec902','c220af'+le(queue+hide_slot+1)+'7ec98080'])
  phase(n+1,('terminal_zero_write'if n==hidephase else'empty_write'));q.jump('done')
 q.mark('done');q.p('e2206b');q.mark('fail');q.p('80fe');data=q.done()
 return data,dict(actor=actor,org=org,bytes=len(data),R_offset=ro-3,phase_offset=po-3,count=N,spawn=list(spawn),approach=approach,departure=departure,arrival=list(arrival),end=list(xy),publications=publications,transfer_beats=beats,labels=q.labels)
def build(base,wsc,side):
 need(sha(base)==BASE and sha(wsc)==WSC and side in ['candidate','control'],'input identities/side');original=base[0x114400:0x114442];need(original[-2:]==bytes.fromhex('00ff'),'tail')
 # Ensure literal routes/initial stagger match the exact bounded040B event.
 p,b,_,n=struct.unpack_from('<HBBH',wsc,0x4b000+0x40b*8);event=wsc[(b&63)*65536+p:(b&63)*65536+p+n]
 initial=b''.join(bytes([0x4a,a,len(v),*v])for a,v in zip(ROUTES,PREFIXES));need(event.startswith(initial),'exact source initial stagger')
 need(DELAYS==[9*sum(k&15 for k in v[1:])for v in PREFIXES],'source En delay arithmetic')
 need(CAP==max(DELAYS[a-7]+16*sum(k&15 for k in ap+dep)+len(ap)+len(dep)+7 for a,(_,ap,dep)in ROUTES.items()),'source-derived update bound')
 for a,(xy,ap,dep)in ROUTES.items():
  for payload in [[6,xy[0]&255,xy[1]&255,*ap,0,8],[*dep,2,0x80,0x80,0]]:need(bytes([0x4a,a,len(payload),*payload])in event,'source route '+str(a))
 init=bytearray();staging=[]
 for a,(xy,ap,dep)in ROUTES.items():
  writes=[(0x1400+a,0),*[(x,0)for x in [0x14ba+2*a,0x14bb+2*a,0x14f8+2*a,0x14f9+2*a]],(0x1127+2*a,0x80),(0x1128+2*a,0x80),(0x147c+2*a,0xff),(0x147d+2*a,0),(0x145d+a,0x42),(0x143e+a,0x1c)]
  for addr,v in writes:init+=op47(addr,v);staging.append([addr,v])
  payload=bytes([0,xy[0]&255,xy[1]&255]+[0]*(len(ap)+len(dep))+[0,0x80,0x80,0]);need(len(payload)<=15,'native queue bound');init+=bytes([0x4a,a,len(payload)])+payload
 for a in ROUTES:init+=op47(0x1165+a,0)
 need(len(init)==559,'initializer geometry');sentinel=0xc810+len(init);tail=sentinel+2;end=tail+len(original)
 script=bytes.fromhex('0f9300ff0f3100ff0f4100ff00ff00ff')+init+bytes.fromhex('00ff')+original;need(0xc800+len(script)==end and end<=0xd000,'script layout')
 # Reuse the original resolver and remove only its early insertion block.
 resolver=base[0x10e400:0x10e558];first=bytes.fromhex('a9269f1d107ea9019f1e107e');at=resolver.index(first)-3;free=resolver[at:at+3];need(free==bytes.fromhex('20e4be'),'established62slot helper')
 grant=b''.join(free+bytes([0xa9,s])+bytes.fromhex('9f1d107ea9019f1e107e')for s in [0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]);need(resolver[at:at+135]==grant,'original grant block')
 inherited=base[0x10e100:0x10e21b];old=bytes.fromhex('ad9c12c940c4');need(inherited.count(old)==1,'inherited return cleanup');inherited=inherited.replace(old,bytes.fromhex('ad9c12c9'+le(end-2)))
 bridge=Code(0x21d200);q=bridge;q.mark('gateway');q.p('08c23048da5ae220')
 checks(q,['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc921'],'delegate');q.p('c220ad9c12')
 for ptr,name in [(0xc400,'entry'),(0xc802,'direction'),(0xc806,'after_move'),(0xc80a,'after_move'),(sentinel,'staged')]:q.p('c9'+le(ptr));q.br('F0',name)
 q.jump('delegate')
 def install(ptr):q.p('c220a9'+le(ptr)+'8d9c12a9'+le(end)+'8d9f12');q.jump('resume')
 q.mark('entry');checks(q,['ad9f12c942c4','ade01529ff0fc9f400','e220ad84162901','adfc10','adfb10','adf91029f0c920','ad80182980','ad0518','ad7c18c91d','ad67112940'])
 # Native matched vehicle3 is adjacent in the current facing direction.
 q.p('ada0112930');q.br('F0','adj_down');q.p('c910');q.br('F0','adj_up');q.p('c920');q.br('F0','adj_right');q.p('c930');q.br('D0','fail')
 checks(q,['ad0b1038e901cd2b11','ad0c10cd2c11']);q.jump('adjacent')
 q.mark('adj_right');checks(q,['ad0b10186901cd2b11','ad0c10cd2c11']);q.jump('adjacent')
 q.mark('adj_up');checks(q,['ad0c1038e901cd2c11','ad0b10cd2b11']);q.jump('adjacent')
 q.mark('adj_down');checks(q,['ad0c10186901cd2c11','ad0b10cd2b11'])
 q.mark('adjacent')
 for a in range(6,29):checks(q,['e220ad'+le(0x1400+a),'c220ad'+le(0x14ba+2*a)+'0d'+le(0x14f8+2*a)])
 q.mark('ownership_begin');q.p('e220')
 for a in range(6,29):q.p('ad'+le(0x1165+a)+'09408d'+le(0x1165+a))
 q.mark('ownership_done');install(0xc800)
 q.mark('direction');scope(q,end,0xc802);q.mark('terrain_entry');call(q,0x21dc00);q.mark('terrain_return');checks(q,['c220ad0b10cd2b11']);q.p('e220ad0b10c931');q.br('90','left');install(0xc808);q.mark('left');install(0xc804)
 q.mark('after_move');checks(q,['e220ad80182980','ad0518','adfc10c903','adfb10c903','c220ad0b10cd2b11','ad9f12c9'+le(end),'ad0a18','adf618','ade01529ff0fc9f400'])
 # Entire known route envelope fits world coordinates00..7E.
 for addr,low,high in [(0x100b,8,0x77),(0x100c,10,0x76)]:q.p('e220ad'+le(addr)+'c9'+hb(low));q.br('90','fail');q.p('c9'+hb(high+1));q.br('B0','fail')
 q.mark('pre_move_drained');install(0xc810)
 q.mark('staged');scope(q,end,sentinel);q.mark('controller_entry');call(q,0x21e980);q.mark('controller_return');scope(q,end,sentinel)
 for a in ROUTES:checks(q,['c220ad'+le(0x1127+2*a)+'c98080','ad'+le(0x14ba+2*a)+'0d'+le(0x14f8+2*a)])
 # Atomic capacity recheck followed by the existing insertion implementation.
 q.p('e220a20000a00000');q.mark('capacity_scan');q.p('bf1d107ec9ff');q.br('F0','free');q.p('bf1e107e');q.br('D0','next');q.mark('free');q.p('c8');q.mark('next');q.p('e8e8e07c00');q.br('90','capacity_scan');q.p('98c909');q.br('90','fail')
 q.mark('grant_begin');q.b.extend(grant);q.mark('grant_done');install(tail)
 q.mark('resume');q.p('c2307afa6828');q.mark('resume_jump');q.p('5ca5a000');q.mark('delegate');q.p('c2307afa68285c00e821');q.mark('fail');q.p('80fe');bridge_data=q.done();need(q.org+len(bridge_data)<=0x21dc00,'bridge private space')
 terrain=Code(0x21dc00);terrain.mark('entry');terrain.p('08c23048da5a8b0be220a90148abf400182b');terrain.mark('native_call');call(terrain,0x21dc30);terrain.mark('native_return');terrain.p('2babc2307afa68286b');terrain_data=terrain.done();need(terrain.org+len(terrain_data)<=0x21dc30,'terrain wrapper/thunk separation')
 terrain_thunk=bytes.fromhex('f414805cdb9801')
 need(base[0x98db:0x9900]==bytes.fromhex('201893c220a52405262900c0f015890080f009e220a9800ca0118007e220a9801ca0113860'),'exact native boarding suffix')
 audio=Code(0x21dc40);audio.mark('audio_entry');audio.p('e220ad0017');audio.br('D0','fail');audio.mark('side_branch');audio.p('eaea'if side=='candidate'else'802e')
 audio.p('a9f8');audio.mark('operation_entry');audio.p('08ad031748ad021748')
 audio.mark('packet_begin');audio.p('a9018d0017a9868d0117a9118d0217a9f88d0317');audio.mark('driver_call');call(audio,0x048004);audio.mark('native_return');audio.p('688d0217688d0317a9f828');audio.mark('driver_return');audio.p('6b');audio.mark('fail');audio.p('80fe');audio_data=audio.done()
 need(0x21dc30+len(terrain_thunk)<=audio.org and audio.org+len(audio_data)<=0x21dd00,'terrain/audio private region')
 need(audio.labels['driver_return']-audio.labels['side_branch']-2==46,'silent skips complete status/parameter wrapper')
 need(audio_data[audio.labels['operation_entry']-audio.org:audio.labels['packet_begin']-audio.org]==bytes.fromhex('08ad031748ad021748'),'status beneath saved native parameter pair')
 need(audio_data[audio.labels['driver_call']-audio.org:audio.labels['native_return']-audio.org]==bytes.fromhex('22048004'),'unchanged native audio entry')
 need(audio_data[audio.labels['native_return']-audio.org:audio.labels['driver_return']-audio.org]==bytes.fromhex('688d0217688d0317a9f828'),'native pair/A/P restored before owned return')
 # Identical full route controllers; only the audio helper's two-byte branch differs.
 actor_data=[];actors=[];pos22=0x22d000;pos21=0x21ec00
 for a in ROUTES:
  org=pos22 if a<=10 else pos21;data,meta=make_actor(a,org,audio.org);actor_data.append((off(org),data));actors.append(meta)
  if a<=10:pos22+=len(data)
  else:pos21+=len(data)
 need(pos22<=0x22e000 and pos21<=0x220000,'actor code free bounds')
 s=Code(0x21e980);s.mark('scene_entry');s.p('8b0b');frame=bytes.fromhex('a55a0000000000')+b''.join(v.to_bytes(2,'little')+bytes([0])for v in DELAYS)+bytes.fromhex('963cc3695aa5');need(len(frame)==40,'stack40')
 for j in reversed(range(0,40,2)):s.p('f4'+frame[j:j+2].hex())
 s.mark('locals_ready');s.p('c220ad0b108305e220adf9108307a90148abf400182b');s.mark('loop');s.p('c220a3031a8303e220');s.mark('pump');call(s,0x008003)
 for target in [0x21e960,0x21e967,0x21e96e,0x21e975,0x21e97c,0x21e97c,0x21e97c,0x21e97c]:call(s,target)
 s.mark('controller_begin');scope(s,end,sentinel,True);s.p('c220a303c9'+le(CAP+1));s.br('B0','fail')
 for meta in actors:call(s,meta['org'])
 s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in SCRATCH:s.p('a5'+hb(a)+'48')
 s.mark('sweep_saved')
 for a in ROUTES:s.p('a9'+hb(a));call(s,0x21e983)
 s.mark('sweep_services_done')
 for a in reversed(SCRATCH):s.p('6885'+hb(a))
 s.p('2babc2307afa6828');s.mark('sweep_restored')
 for meta in actors:s.p('e220a3'+hb(meta['phase_offset'])+'c9'+hb(meta['count']));s.br('D0','not_done')
 s.mark('positive');s.p('c2203b186928001b2babe220');s.mark('scene_return');s.p('6b');s.mark('not_done');s.p('c220a303c9'+le(CAP));s.br('B0','fail');s.jump('loop');s.mark('fail');s.p('80fe');scene=s.done();need(s.org+len(scene)<=0x21ec00,'scene bound')
 # Six native thunks occupy the verified gap between audio and scene code.
 thunk_bus=0x21e950
 need(audio.org+len(audio_data)<=thunk_bus and thunk_bus+42<=s.org,'audio/thunks/scene separation')
 mapping={0x21e960+j*7:thunk_bus+j*7 for j in range(6)}
 scene=bytearray(scene)
 for old,new in mapping.items():
  a0=b'\x22'+old.to_bytes(3,'little');a1=b'\x22'+new.to_bytes(3,'little');scene=scene.replace(a0,a1)
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc397]);need(base[0x8015]==0x6b,'native RTS/RTL landing')
 edits=[(0x114400,bytes.fromhex('00ff')),(0x10e400+at,bytes([0xea])*135),(0x10e100,bytes.fromhex('5c00d221')),(0x10e800,inherited),(0x114800,script),(off(q.org),bridge_data),(off(terrain.org),terrain_data),(0x10dc30,terrain_thunk),(off(audio.org),audio_data),(off(s.org),bytes(scene)),(off(thunk_bus),thunks),*actor_data]
 ranges=sorted((a,a+len(d))for a,d in edits);need(all(ranges[i][1]<=ranges[i+1][0]for i in range(len(ranges)-1)),'nonoverlap')
 b=bytearray(base)
 for a,d in edits:
  if a not in [0x114400,0x10e400+at,0x10e100]:need(base[a:a+len(d)]==b'\xff'*len(d),'verified FF '+hex(a))
  b[a:a+len(d)]=d
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 need(b[0x2172:0x2176]==base[0x2172:0x2176]and b[0x201a:0x201e]==base[0x201a:0x201e]and b[0x1145fe:0x114600]==bytes.fromhex('00ff'),'common hooks/fallback unchanged')
 return bytes(b),dict(status='UNVERIFIED_UNIFIED_NINE_RETURN',side=side,sha256=sha(b),base_sha256=BASE,wsc_sha256=WSC,script_start=0xc800,sentinel=sentinel,tail=tail,script_end=end,initializer_bytes=len(init),local_bytes=40,frame_hex=frame.hex(),frame_cap_updates=CAP,actors=actors,bridge_labels=q.labels,scene_labels=s.labels,audio_labels=audio.labels,terrain_labels=terrain.labels,terrain_thunk=0x21dc30,thunk_bus=thunk_bus,staging_writes=staging,edits=[dict(file_offset=f'{a:06X}',bytes=len(d))for a,d in edits],new_persistent_RAM=0,new_common_hook=False,early_grants_removed=9,grant_after_all_nine_empty=True,actor06_later_staging=False,limits=['Legacy compatible pre-grant NPC_CALL lineage; no full-story claim.','Blue particles deliberately omitted; selected existing86 uses unchanged018611F8 packet.','Later F4 actor06 speaker/staging is not implemented.','No completed WSC scene claim; runtime acceptance remains pending.'])
def main():
 ap=argparse.ArgumentParser()
 for n in ['base','wsc','output']:ap.add_argument('--'+n,type=Path,required=True)
 ap.add_argument('--side',choices=['candidate','control'],required=True);a=ap.parse_args();b,m=build(a.base.read_bytes(),a.wsc.read_bytes(),a.side);a.output.mkdir(parents=True,exist_ok=True);(a.output/'probe.sfc').write_bytes(b);(a.output/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:m[k]for k in ['sha256','script_end','sentinel','initializer_bytes','frame_cap_updates']}))
if __name__=='__main__':main()
