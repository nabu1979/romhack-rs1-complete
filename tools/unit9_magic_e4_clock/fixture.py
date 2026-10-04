#!/usr/bin/env python3
"""Temporary Unit9 official00/E4/34 prefix pair; no scene adoption."""
import hashlib,json,argparse
STABLE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,s):self.labels[s]=self.org+len(self.b)
 def br(self,op,s):
  self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+' 03 82 0000');self.fix.append((len(self.b)-2,s))
 def jump(self,s):
  self.p('820000');self.fix.append((len(self.b)-2,s))
 def done(self):
  for i,s in self.fix:self.b[i:i+2]=((self.labels[s]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def build(stable,original,side):
 need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input identity');need(side in ['candidate','control'],'pair side')
 b=bytearray(stable);old=stable[0x114200:0x1142cf];k=old.index(bytes.fromhex('130c3024'));need(k==0xac and old[0xc6:0xc9]==bytes.fromhex('29b802'),'script anchors')
 order=[(10,0x42),(9,0x34),(12,0x44),(8,0x34),(11,0x44),(7,0x32)];insert=bytearray()
 for actor,cmd in order:
  insert+=bytes([0x4a,actor,2,0,0])
  for a,v in [(0x1165+actor,0),(0x147c+2*actor,0xff),(0x147d+2*actor,0),(0x145d+actor,0xa),(0x143e+actor,8)]:insert+=op47(a,v)
 need(len(insert)==150,'six25-byte records');sentinel=0xc200+k+len(insert);continuation=sentinel+2
 new=old[:k]+insert+bytes.fromhex('00ff')+old[k:];end=0xc200+len(new)
 need((sentinel,continuation,end)==(0xc342,0xc344,0xc367),'independent boundaries')
 inherited=bytearray(stable[0x10e100:0x10e21b])
 for x,y in [('a9cf8d9f12a9c28da012','a9678d9f12a9c38da012'),('ad9c12c9cdc2','ad9c12c965c3')]:
  x,y=bytes.fromhex(x),bytes.fromhex(y);need(inherited.count(x)==1,'inherited operand');inherited=inherited.replace(x,y)
 q=Code(0xe100);q.p('08c23048da5a e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920']:
  q.p(code);q.br('D0','delegate')
 q.p('c220 ad9f12c967c3');q.br('D0','delegate')
 q.p('ade01529ff0fc9f900');q.br('D0','delegate')
 q.p('e220 aff9107e29f0c910');q.br('D0','delegate')
 q.p('c220 ad9c12c942c3');q.br('D0','delegate')
 q.mark('entry1');q.p('e220 2200ea21');q.mark('returned1');q.p('c220 a944c38d9c12')
 q.mark('resume');q.p('c2307afa6828');q.mark('resume_jump');q.p('5ca5a000')
 q.mark('delegate');q.p('c2307afa6828 5c00e821')
 bridge=q.done();need(len(bridge)<0x300,'bridge fit')
 s=Code(0xea00);s.p('8b0b')
 # Existing40-byte frame: header signature/counter, sixR16/phase/canary records.
 # Actor08 phase0=leading00,1=En initialization,2=active delay,3=released,4=control-held.
 # Otherfive phases80 are held. R08 lives at stack+09;phase08 atstack+0B.
 frame=bytes.fromhex('a55a0000')+b''.join(bytes([0,0,0 if i==8 else 0x80,0xc7])for i in range(7,13))+bytes.fromhex('963cc3695aa5699642bd18e7')
 words=[int.from_bytes(frame[i:i+2],'little')for i in range(0,40,2)]
 for v in reversed(words):s.p('f4'+v.to_bytes(2,'little').hex())
 s.mark('locals_ready');s.p('e220 a90148ab f400182b')
 scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
 s.mark('loop');s.p('c220 a303 1a');s.mark('update_write');s.p('8303 e220')
 s.mark('pump');s.p('22038000')
 for target in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc38d,0xc38d,0xc38d]:
  thunk=0xef00+[0x815d,0xef27,0xd836,0xd2dc,0xc38d].index(target)*7;s.p('22'+thunk.to_bytes(2,'little').hex()+'21')
 s.mark('pump_done');s.p('ea');s.mark('controller_begin')
 # No controller pushes or calls. Exact root/scope andownedpayload guards precede any local progression.
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920','adf910c91d','ad6514c90a','ad4614c908']:
  s.p(code);s.br('D0','fail')
 s.p('c220')
 for code in ['ad9c12c942c3','ad9f12c967c3','ade01529ff0fc9f900','ad3711c9794b','ad8c14c9ff00','ad0b10c9754a','af80a47ec90200']:
  s.p(code);s.br('D0','fail')
 s.p('e220 af82a47e');s.br('D0','fail')
 # Cursor0 is admitted only for the first leading00 opportunity; subsequenthold cursor1.
 s.p('a30b');s.br('F0','leading_cursor')
 s.p('ad6d11c901');s.br('D0','fail');s.jump('eligible')
 s.mark('leading_cursor');s.p('ad6d11');s.br('D0','fail')
 s.mark('eligible');s.p('ad0814');s.br('D0','busy')
 s.p('c220 adca140d0815');s.br('D0','busy')
 s.p('e220 a30b');s.br('F0','leading')
 s.p('c901');s.br('F0','initialize')
 s.p('c902');s.br('D0','fail')
 s.p('c220 a309');s.br('F0','release')
 s.mark('decrement');s.p('3a');s.mark('R_decrement_write');s.p('8309');s.jump('controller_done')
 s.mark('leading');s.p('c220 a309');s.br('D0','fail');s.p('a303c90100');s.br('D0','fail')
 s.p('e220 a901');s.mark('leading_phase_write');s.p('830b');s.jump('controller_done')
 s.mark('initialize');s.p('c220 a309');s.br('D0','fail');s.p('a303c90200');s.br('D0','fail')
 s.p('a92400');s.mark('R_initialize_write');s.p('8309 e220 a902');s.mark('delay_phase_write');s.p('830b c220 a309');s.jump('decrement')
 s.mark('release');s.p('a303c92600');s.br('D0','fail');s.p('e220')
 # Identical onebyte release-enable constant distinguishes candidateandstandingcontrol.
 s.mark('release_enable');s.p('a9'+('01'if side=='candidate'else'00'));s.br('F0','control_held')
 s.p('a934');s.mark('queue_release_write');s.p('8f81a47e a903');s.mark('released_phase_write');s.p('830b');s.jump('controller_done')
 s.mark('control_held');s.p('a904');s.mark('held_phase_write');s.p('830b');s.jump('controller_done')
 s.mark('busy');s.p('e220');s.jump('controller_done')
 s.mark('controller_done');s.p('e220 ea')
 s.mark('sweep_before');s.p('08 c230 48 da 5a 8b 0b e220')
 for a in scratch:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved')
 for actor in range(7,13):
  s.mark('owned_'+str(actor));s.p('a9'+bytes([actor]).hex()+'2223ef21')
 s.mark('sweep_services_done')
 for a in reversed(scratch):s.p('68 85'+bytes([a]).hex())
 s.p('2b ab c230 7a fa 68 28')
 s.mark('sweep_restored');s.p('ea c220 a303c92600');s.br('90','loop');s.br('D0','fail')
 # Cap38 is notsuccess. Validate actualR0,exactphase,queue,nativecoordinate/interpolation.
 s.p('a309');s.br('D0','fail');s.p('e220 a30bc9'+('03'if side=='candidate'else'04'));s.br('D0','fail')
 for code in ['ad6d11c901','ad0814','ad6514c90a','ad4614c9'+('0a'if side=='candidate'else'08')]:
  s.p(code);s.br('D0','fail')
 s.p('c220')
 for code in ['ad3711c9'+('784b'if side=='candidate'else'794b'),'adca14','ad0815c9'+('1000'if side=='candidate'else'0000'),'af80a47ec9'+('0233'if side=='candidate'else'0200')]:
  s.p(code);s.br('D0','fail')
 s.p('e220 af82a47e');s.br('D0','fail')
 s.mark('positive_final');s.p('ea')
 s.mark('locals_done');s.p('c220 3b18 6928001b 2bab e220');s.mark('scene_return');s.p('6b')
 s.mark('fail');s.p('80fe')
 scene=s.done();need(len(scene)<0x500,'scene fit')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc397])
 edits=[(0xcfc94,bytes.fromhex('b506')),(0x114200,new),(0x10e100,bridge),(0x10e800,bytes(inherited)),(0x10ea00,scene),(0x10ef00,thunks)]
 spans=sorted((off,off+len(data))for off,data in edits)
 need(all(spans[i][1]<=spans[i+1][0]for i in range(len(spans)-1)),'nonoverlapping private code/data spans')
 for off,data in edits:
  if off>=0x10e800 and off<0x110000:need(stable[off:off+len(data)]==bytes([255])*len(data),'private free span')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 dif={i for i,(x,y)in enumerate(zip(stable,b))if x!=y};need(dif<=allowed,'unrelated mutation');need(b[0x2172:0x2176]==stable[0x2172:0x2176],'common hook preserved')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_OFFICIAL_E4_PREFIX_PROBE',side=side,stable_sha256=STABLE,output_sha256=sha(b),bridge_labels={k:0x210000+v for k,v in q.labels.items()},scene_labels={k:0x210000+v for k,v in s.labels.items()},transform=0xc2ac,sentinel=sentinel,continuation=continuation,script_end=end,insert_hex=insert.hex(),insert_bytes=len(insert),local_words=words,local_bytes=40,pump_iterations=38,frame_hex=frame.hex(),scratch_dp=scratch,transient_sweep_stack_bytes=21,scene_bytes=len(scene),bridge_bytes=len(bridge),changed_offsets=sorted(dif),common_hook_unchanged=True,new_persistent_RAM=0)
