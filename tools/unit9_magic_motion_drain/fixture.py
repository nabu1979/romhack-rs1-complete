#!/usr/bin/env python3
"""Temporary Unit9 native0A first-leg terminal versus interpolation drain, not scene implementation."""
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
 def done(self):
  for i,s in self.fix:self.b[i:i+2]=((self.labels[s]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def build(stable,original,side,exposure=None):
 need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input identity');need(side in ['candidate','control'],'pair side')
 b=bytearray(stable);old=stable[0x114200:0x1142cf];k=old.index(bytes.fromhex('130c3024'));need(k==0xac and old[0xc6:0xc9]==bytes.fromhex('29b802'),'script anchors')
 order=[(10,0x42),(9,0x34),(12,0x44),(8,0x34),(11,0x44),(7,0x32)];insert=bytearray()
 for actor,cmd in order:
  insert+=bytes([0x4a,actor,2,cmd if side=='candidate'and actor==10 else 0,0])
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
 # S-relative +1..8 header, +9..32 six records(delay16,phase8,terminalcursor8), +33..40 canaries.
 frame=bytearray(bytes.fromhex('a55a000000000800')+bytes(24)+bytes.fromhex('963cc3695aa56996'));frame[23]=2;frame=bytes(frame)
 words=[int.from_bytes(frame[i:i+2],'little')for i in range(0,40,2)]
 for v in reversed(words):s.p('f4'+v.to_bytes(2,'little').hex())
 s.mark('locals_ready');s.p('e220 a90148ab f400182b')
 s.mark('pump');s.p('22038000')
 for target in [0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc38d,0xc38d,0xc38d]:
  if target==0xc38d:s.p('a9008306 ad7e18c90a d004 a3178306')
  thunk=0xef00+[0x815d,0xef27,0xd836,0xd2dc,0xc38d].index(target)*7;s.p('22'+thunk.to_bytes(2,'little').hex()+'21')
  # C38D normal epilogue increments187E after its wrap-normalized service. No extra native call.
  if target==0xc38d:s.p('ad7e183a8305')
 s.mark('pump_done');s.p('c220 a3031a8303 e220')
 # All native predicate code is inline; the 40-byte frame lifetime is unchanged.
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920','aff9107fc910']:
  if code=='aff9107fc910':code='aff9107e29f0c910'
  s.p(code);s.br('D0','predicate_fail')
 s.p('c220 ad9f12c967c3');s.br('D0','predicate_fail')
 s.p('ad9c12c942c3');s.br('D0','predicate_fail')
 s.p('ade01529ff0fc9f900');s.br('D0','predicate_fail')
 s.p('ad9014c9ff00');s.br('D0','predicate_fail')
 s.p('e220 ad6714c90a');s.br('D0','predicate_fail')
 s.p('ad481429fcc908');s.br('D0','predicate_fail')
 s.p('afa0a47ec902');s.br('D0','predicate_fail')
 s.p('afa2a47e');s.br('D0','predicate_fail')
 s.p('ad6f118940');s.br('D0','predicate_fail')
 s.p('ad6f11c903');s.br('B0','predicate_fail')
 s.p('ad3c11c94a');s.br('D0','predicate_fail')
 if side=='control':
  need(isinstance(exposure,int) and 1<=exposure<=35,'control observed exposure required')
  s.p('c220 a303c9'+exposure.to_bytes(2,'little').hex()+' e220');s.br('90','pump')
  s.mark('exposure_done')
 else:
  # Queue payload40 remains at its terminal slot while00 stalls at cursor02.
  s.p('afa1a47ec943');s.br('B0','predicate_fail')
  s.p('c940');s.br('90','predicate_fail')
  s.p('ad3b11c974');s.br('B0','predicate_fail')
  s.p('c971');s.br('90','predicate_fail')
  s.p('ad6f11c902');s.br('D0','continue_pending')
  s.p('afa1a47ec940');s.br('D0','predicate_fail')
  s.p('ad3b11c973');s.br('D0','predicate_fail')
  s.p('a9018317 a9028318')
  s.mark('terminal_seen');s.p('ad0c150d0d150dce140dcf14');s.br('D0','continue_pending')
  s.p('a9028317 a9008307 a9088308')
  s.mark('motion_drained')
 s.mark('locals_done');s.p('c220 3b18 6928001b 2bab e220');s.mark('scene_return');s.p('6b')
 s.mark('predicate_fail');s.p('80fe')
 s.mark('continue_pending');s.p('c220 a303c92300 e220');s.br('90','pump');s.br('B0','predicate_fail')
 scene=s.done();need(len(scene)<0x500,'scene fit')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in [0x815d,0xef27,0xd836,0xd2dc,0xc38d])
 edits=[(0xcfc94,bytes.fromhex('b506')),(0x114200,new),(0x10e100,bridge),(0x10e800,bytes(inherited)),(0x10ea00,scene),(0x10ef00,thunks)]
 for off,data in edits:
  if off>=0x10e800 and off<0x110000:need(stable[off:off+len(data)]==bytes([255])*len(data),'private free span')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 dif={i for i,(x,y)in enumerate(zip(stable,b))if x!=y};need(dif<=allowed,'unrelated mutation');need(b[0x2172:0x2176]==stable[0x2172:0x2176],'common hook preserved')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_MOTION_DRAIN_PROBE',side=side,stable_sha256=STABLE,output_sha256=sha(b),bridge_labels={k:0x210000+v for k,v in q.labels.items()},scene_labels={k:0x210000+v for k,v in s.labels.items()},transform=0xc2ac,sentinel=sentinel,continuation=continuation,script_end=end,insert_hex=insert.hex(),insert_bytes=len(insert),local_words=words,local_bytes=40,control_exposure=exposure,max_pumps=35,frame_hex=frame.hex(),scene_bytes=len(scene),bridge_bytes=len(bridge),changed_offsets=sorted(dif),common_hook_unchanged=True,new_persistent_RAM=0)
