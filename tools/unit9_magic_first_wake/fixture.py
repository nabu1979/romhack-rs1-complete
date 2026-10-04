#!/usr/bin/env python3
"""Temporary single-wake, two-frame,56-update Unit9 fixture; never stable adoption."""
import hashlib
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
  self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,s))
 def jump(self,s):self.p('820000');self.fix.append((len(self.b)-2,s))
 def done(self):
  for i,s in self.fix:self.b[i:i+2]=((self.labels[s]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def le(v):return v.to_bytes(2,'little').hex()
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def build(stable,original,side):
 need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input identity');need(side in ['candidate','control'],'pair side')
 b=bytearray(stable);old=stable[0x114200:0x1142cf];k=old.index(bytes.fromhex('130c3024'));need(k==0xac and old[0xc6:0xc9]==bytes.fromhex('29b802'),'script anchors')
 fragment=bytearray([0x4a,10,1,0 if side=='candidate'else 0xf1])
 for a,v in [(0x116f,0),(0x1490,0xff if side=='candidate'else 0xa8),(0x1491,0 if side=='candidate'else 2),(0x1467,10 if side=='candidate'else 0x68),(0x1448,8 if side=='candidate'else 0)]:fragment+=op47(a,v)
 need(len(fragment)==24,'one24byte native definition');sentinel=0xc200+k;continuation=sentinel+2;sentinel2=continuation+len(fragment);continuation2=sentinel2+2
 insert=bytes.fromhex('00ff')+fragment+bytes.fromhex('00ff00ff');new=old[:k]+insert+old[k:];end=0xc200+len(new)
 need((len(insert),sentinel,continuation,sentinel2,continuation2,end)==(30,0xc2ac,0xc2ae,0xc2c6,0xc2c8,0xc2ed),'independent layout')
 inherited=bytearray(stable[0x10e100:0x10e21b])
 for x,y in [('a9cf8d9f12a9c28da012','a9ed8d9f12a9c28da012'),('ad9c12c9cdc2','ad9c12c9ebc2')]:
  x,y=bytes.fromhex(x),bytes.fromhex(y);need(inherited.count(x)==1,'inherited finalexit operand');inherited=inherited.replace(x,y)
 # Only two exact private registrations; next00FF remains an unexecuted stop boundary.
 q=Code(0xe100);q.p('08c23048da5a e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920']:
  q.p(code);q.br('D0','delegate')
 q.p('c220 ad9f12c9'+le(end));q.br('D0','delegate');q.p('ade01529ff0fc9f900');q.br('D0','delegate');q.p('e220 aff9107e29f0c910');q.br('D0','delegate')
 q.p('c220 ad9c12c9'+le(sentinel));q.br('F0','entry1');q.p('c9'+le(sentinel2));q.br('D0','delegate');q.jump('entry2')
 # Scene entries are fixed labels resolved after scene construction.
 q.mark('entry1');q.p('e22022');fix1=len(q.b);q.p('000021');q.mark('returned1');q.p('c220a9'+le(continuation)+'8d9c12');q.jump('resume')
 q.mark('entry2');q.p('e22022');fix2=len(q.b);q.p('000021');q.mark('returned2');q.p('c220a9'+le(continuation2)+'8d9c12')
 q.mark('resume');q.p('c2307afa6828');q.mark('resume_jump');q.p('5ca5a000');q.mark('delegate');q.p('c2307afa6828 5c00e821')
 s=Code(0xea00);frames=[];words=[]
 for call in [1,2]:
  s.mark('entry'+str(call));s.p('8b0b')
  frame=bytes.fromhex('a55a')+(call-1).to_bytes(2,'little')+b''.join((54 if call==2 and i==10 else 0).to_bytes(2,'little')+bytes([0x81 if call==1 and i==10 else (1 if side=='candidate'else 0x41)if call==2 and i==10 else 0x80,0xc7])for i in range(7,13))+bytes.fromhex('963cc3695aa5699642bd18e7')
  frames.append(frame);ww=[int.from_bytes(frame[i:i+2],'little')for i in range(0,40,2)];words.append(ww)
  for v in reversed(ww):s.p('f4'+le(v))
  s.mark('locals_ready'+str(call));s.p('e220 a90148ab f400182b');s.jump('loop')
 scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf];targets=[0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc397]
 s.mark('loop');s.p('c220a3031a');s.mark('update_write');s.p('8303e220');s.mark('pump');s.p('22038000')
 for target in targets[:5]+[0xc38d]*3:s.p('22'+le(0xe980+targets.index(target)*7)+'21')
 s.mark('pump_done');s.p('ea');s.mark('controller_begin')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920','adf910c91d']:
  s.p(code);s.br('D0','fail')
 s.p('c220')
 for code in ['ad9f12c9'+le(end),'ade01529ff0fc9f900','ad0b10c9754a']:
  s.p(code);s.br('D0','fail')
 # Five sleepers and allsix zero motion must remain original; no observer repair.
 for i in range(7,13):
  s.p('e220 ad'+le(0x1400+i));s.br('D0','busy');s.p('c220ad'+le(0x14ba+2*i)+'0d'+le(0x14f8+2*i));s.br('D0','busy')
  if i==10:continue
  for code in ['e220ad'+le(0x1165+i),'ad'+le(0x143e+i),'ad'+le(0x145d+i)+'c968','c220ad'+le(0x147c+2*i)+'c9a802','af'+le(0xa400+16*i)+'7ec901f1']:
   s.p(code);s.br('D0','fail')
 s.p('c220 ad3b11c9714a');s.br('D0','fail');s.p('e220 a313c981');s.br('F0','publication')
 # E6 candidate eligibility and explicit inactive control exposure are distinct phases.
 s.p('c9'+('01'if side=='candidate'else'41'));s.br('D0','fail');s.p('c220ad9c12c9'+le(sentinel2));s.br('D0','fail')
 for code in ['e220ad4814c9'+('08'if side=='candidate'else'00'),'ad6714c9'+('0a'if side=='candidate'else'68'),'c220ad9014c9'+('ff00'if side=='candidate'else'a802'),'afa0a47ec9'+('0100'if side=='candidate'else'01f1')]:
  s.p(code);s.br('D0','fail')
 # Candidate00 mayalreadyinitialize inordinaryservice; selectedsweep guarantees01 afterupdate2.
 s.p('e220ad6f11c9'+('02'if side=='candidate'else'01'));s.br('B0','fail')
 s.p('c220a311');s.br('F0','empty');s.p('a303c93800');s.br('B0','fail');s.p('a3113a');s.mark('R_decrement_write');s.p('8311');s.jump('controller_done')
 s.mark('empty');s.p('a303c93800');s.br('D0','fail');s.p('e220a9'+('02'if side=='candidate'else'42'));s.mark('empty_phase_write');s.p('8313');s.jump('controller_done')
 s.mark('publication');s.p('c220ad9c12c9'+le(sentinel));s.br('D0','fail');s.p('a303c90100');s.br('D0','fail');s.p('a311');s.br('D0','fail')
 for code in ['e220ad6f11','ad4814','ad6714c968','c220ad9014c9a802','afa0a47ec901f1']:
  s.p(code);s.br('D0','fail')
 s.jump('controller_done');s.mark('busy');s.p('e220');s.jump('controller_done')
 s.mark('controller_done');s.p('e220ea');s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in scratch:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved')
 for i in range(7,13):s.mark('owned_'+str(i));s.p('a9'+bytes([i]).hex()+'22a3e921')
 s.mark('sweep_services_done')
 for a in reversed(scratch):s.p('6885'+bytes([a]).hex())
 s.p('2babc2307afa6828');s.mark('sweep_restored');s.p('e220a313c981');s.br('F0','final_publication');s.p('c220a303c93800');s.br('90','loop');s.br('D0','fail')
 s.p('a311');s.br('D0','fail');s.p('e220a313c9'+('02'if side=='candidate'else'42'));s.br('D0','fail')
 # Positive virtual-empty additionallyrechecks ownedhelddefinition andzero motionafterlastsweep.
 for code in ['ad6f11c9'+('01'if side=='candidate'else'00'),'ad0a14','ad4814c9'+('08'if side=='candidate'else'00'),'ad6714c9'+('0a'if side=='candidate'else'68'),'c220ad9014c9'+('ff00'if side=='candidate'else'a802'),'ad3b11c9714a','adce14','ad0c15','afa0a47ec9'+('0100'if side=='candidate'else'01f1'),'ad9c12c9'+le(sentinel2),'ad9f12c9'+le(end)]:
  s.p(code);s.br('D0','fail')
 s.mark('positive_empty');s.p('ea');s.jump('final_source')
 s.mark('final_publication');s.p('c220a303c90100');s.br('D0','fail');s.p('a311');s.br('D0','fail');s.p('e220ad6f11');s.br('D0','fail')
 for code in ['ad4814','ad6714c968','c220ad9014c9a802','afa0a47ec901f1','ad9c12c9'+le(sentinel)]:
  s.p(code);s.br('D0','fail')
 for i in range(7,13):
  s.p('e220ad'+le(0x1400+i));s.br('D0','fail');s.p('c220ad'+le(0x14ba+2*i)+'0d'+le(0x14f8+2*i));s.br('D0','fail')
 s.mark('positive_publication');s.p('ea')
 s.mark('final_source');s.p('e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920','adf910c91d','c220ad9f12c9'+le(end),'ade01529ff0fc9f900']:
  s.p(code);s.br('D0','fail')
 s.mark('locals_done');s.p('c2203b186928001b2babe220');s.mark('scene_return');s.p('6b');s.mark('fail');s.p('80fe')
 scene=s.done();need(len(scene)<0x1500,'scene free bound');q.b[fix1:fix1+2]=s.labels['entry1'].to_bytes(2,'little');q.b[fix2:fix2+2]=s.labels['entry2'].to_bytes(2,'little');bridge=q.done();need(len(bridge)<0x300,'bridgefit')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in targets)
 edits=[(0xcfc94,bytes.fromhex('b506')),(0x114200,new),(0x10e100,bridge),(0x10e800,bytes(inherited)),(0x10e980,thunks),(0x10ea00,scene)]
 spans=sorted((off,off+len(data))for off,data in edits);need(all(spans[i][1]<=spans[i+1][0]for i in range(len(spans)-1)),'nonoverlap')
 for off,data in edits:
  if 0x10e800<=off<0x110000:need(stable[off:off+len(data)]==bytes([255])*len(data),'private free span')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 dif={i for i,(x,y)in enumerate(zip(stable,b))if x!=y};need(dif<=allowed,'unrelatedmutation');need(b[0x2172:0x2176]==stable[0x2172:0x2176],'commonhookpreserved')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_FIRST_WAKE_PROBE',side=side,stable_sha256=STABLE,output_sha256=sha(b),bridge_labels={k:0x210000+v for k,v in q.labels.items()},scene_labels={k:0x210000+v for k,v in s.labels.items()},transform=sentinel,sentinel=sentinel,continuation=continuation,sentinel2=sentinel2,continuation2=continuation2,next_unregistered_sentinel=continuation2,script_end=end,fragment_hex=fragment.hex(),insert_hex=insert.hex(),insert_bytes=len(insert),local_words=words,local_bytes=40,pump_iterations=56,frame_hex=[f.hex()for f in frames],scratch_dp=scratch,transient_sweep_stack_bytes=21,scene_bytes=len(scene),bridge_bytes=len(bridge),edits=[dict(offset=off,bytes=len(data))for off,data in edits],changed_offsets=sorted(dif),common_hook_unchanged=True,new_persistent_RAM=0)
