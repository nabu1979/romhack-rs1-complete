#!/usr/bin/env python3
"""Temporary six-wake prefix with a thirteenth337th-opportunity barrier."""
import hashlib,struct
STABLE='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
ORIGINAL='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
CODE_BANK=0x21
DELEGATE=0xe800
MASK_B9=False
FOUR=False
CONTACT_TABLE=0xfd50
CONTACT_XY=(0x4a75,0x4974,0x4875,0x4976)
LAYOUT=(0xc7,0xd8,0xc7,0xb8)
def progress_test():return 'adf91029f0c910' if MASK_B9 else 'adf910c91d'
def bank():return bytes([CODE_BANK]).hex()
def bus(a):return (CODE_BANK<<16)+a
ORDER=[10,9,12,8,11,7]
XY={7:0x4a79,8:0x4b79,9:0x4c79,10:0x4a71,11:0x4b71,12:0x4c71}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def le(v):return v.to_bytes(2,'little').hex()
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[];self.absfix=[]
 def p(self,s):self.b.extend(bytes.fromhex(s))
 def mark(self,s):need(s not in self.labels,'unique label');self.labels[s]=self.org+len(self.b)
 def br(self,op,s):self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,s))
 def jump(self,s):self.p('820000');self.fix.append((len(self.b)-2,s))
 def long(self,op,label,offset=0):self.p(op+'0000'+bank());self.absfix.append((len(self.b)-3,label,offset))
 def done(self,external=None):
  labels=self.labels| (external or {})
  for i,s in self.fix:self.b[i:i+2]=((labels[s]-self.org-i-2)&65535).to_bytes(2,'little')
  for i,s,off in self.absfix:self.b[i:i+2]=(labels[s]+off).to_bytes(2,'little')
  return bytes(self.b)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def lookup(q,prefix,fail):
 q.p('c230a20000');q.mark(prefix+'_loop');q.p('ad9c12');q.long('df','registration_table');q.br('F0',prefix+'_found')
 q.p('8a18691000aae0d000');q.br('D0',prefix+'_loop');q.jump(fail);q.mark(prefix+'_found')
def scope(q,end,fail):
 q.p('e220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920',progress_test()]:
  q.p(code);q.br('D0',fail)
 q.p('c220')
 for code in ['ad9f12c9'+le(end),'ade01529ff0fc9f900']+([] if FOUR else ['ad0b10c9754a']):
  q.p(code);q.br('D0',fail)
 if FOUR:contact(q,fail)
def contact(q,fail):
 # Caller has X16 and owns any saved X; no push, call or new scratch.
 q.p('e220aff9157ec906');q.br('D0',fail)
 q.p('affa157ec904');q.br('B0',fail)
 q.p('c22029ff000aaaaf0b107edf'+le(CONTACT_TABLE)+bank());q.br('D0',fail)
 q.p('af05187e');q.br('D0',fail)
def hardware(q,prefix,strict=False):
 for i in range(7,13):
  q.p('e220ad'+le(0x1400+i));q.br('D0','fail' if strict else 'busy')
  q.p('c220ad'+le(0x14ba+2*i)+'0d'+le(0x14f8+2*i));q.br('D0','fail' if strict else 'busy')
  q.p('ad'+le(0x1127+2*i)+'c9'+le(XY[i]));q.br('D0','fail')
  q.p('e220');q.long('bf','registration_table',11);q.p('89'+bytes([1<<(i-7)]).hex());q.br('F0',prefix+'_sleep'+str(i))
  for code in ['ad'+le(0x143e+i)+'c908','ad'+le(0x145d+i)+'c90a','c220ad'+le(0x147c+2*i)+'c9ff00','af'+le(0xa400+16*i)+'7ec90100']:
   q.p(code);q.br('D0','fail')
  q.p('e220ad'+le(0x1165+i)+'c9'+('01' if strict else '02'));q.br('D0' if strict else 'B0','fail');q.jump(prefix+'_actor_done'+str(i))
  q.mark(prefix+'_sleep'+str(i))
  for code in ['ad'+le(0x1165+i),'ad'+le(0x143e+i),'ad'+le(0x145d+i)+'c968','c220ad'+le(0x147c+2*i)+'c9a802','af'+le(0xa400+16*i)+'7ec901f1']:
   q.p(code);q.br('D0','fail')
  q.mark(prefix+'_actor_done'+str(i))
def record_pointer(q):
 q.p('c2303b18');q.long('7f','registration_table',14);q.p('aa')
def build(stable,original,side):
 need(sha(stable)==STABLE and sha(original)==ORIGINAL,'input identity');need(side in ['candidate','control'],'pair side')
 b=bytearray(stable);old=stable[0x114200:0x1142cf];need(sha(old)=='d6177b3c7cf7f5ad8284c6fa1ff5da76a7b405545b7852abd2d857d063b147b9','event identity');need(old[0xac:0xb0]==bytes.fromhex('130c3024'),'wake anchor');need(old[0x80:0x89]==bytes.fromhex('4a0603027f7f1b0174'),'cue immediately before native hide');old=old[:0x80]+bytes.fromhex('00ff0ff114010ff01401')+old[0x80:]
 rows=[];insert=bytearray();mask=0;fragments=[]
 for stage,actor in enumerate(ORDER):
  awake=mask|(1<<(actor-7));source=0xc2b6+len(insert);fragment=bytearray([0x4a,actor,1,0 if side=='candidate' else 0xf1])
  for a,v in [(0x1165+actor,0),(0x147c+2*actor,0xff if side=='candidate' else 0xa8),(0x147d+2*actor,0 if side=='candidate' else 2),(0x145d+actor,10 if side=='candidate' else 0x68),(0x143e+actor,8 if side=='candidate' else 0)]:fragment+=op47(a,v)
  need(len(fragment)==24,'native fragment length');fragments.append(fragment.hex());insert+=bytes.fromhex('00ff')+fragment+bytes.fromhex('00ff')
  for mode in [0,1]:
   before=stage*56+mode;last=stage*56+(56 if mode else 1);rsource=source+(26 if mode else 0)
   frame=bytes.fromhex('a55a')+before.to_bytes(2,'little')
   for i in range(7,13):
    phase=(2 if side=='candidate' else 0x42) if mask&(1<<(i-7)) else 0x80
    R=0
    if i==actor:phase=((1 if side=='candidate' else 0x41) if mode else 0x81);R=54 if mode else 0
    frame+=R.to_bytes(2,'little')+bytes([phase,0xc7])
   frame+=bytes.fromhex('963cc3695aa5699642bd18e7');need(len(frame)==40,'frame size')
   rows.append(dict(source=rsource,continuation=rsource+2,actor=actor,mask=(awake if mode else mask) if side=='candidate' else 0,mode=mode,before=before,last=last,R_offset=5+4*(actor-7),frame_hex=frame.hex(),frame_words=[int.from_bytes(frame[i:i+2],'little')for i in range(0,40,2)],stage=stage+1))
  mask=awake
 # One next-interpreter-opportunity barrier after the final empty sweep.
 # All six native queues are empty; actor07 R=0 transitions phase1 to empty2.
 frame=bytes.fromhex('a55a5001')+b''.join(bytes.fromhex('0000')+bytes([1 if a==7 else 2,0xc7])for a in range(7,13))+bytes.fromhex('963cc3695aa5699642bd18e7')
 rows.append(dict(source=0xc35e,continuation=0xc360,actor=7,mask=63,mode=1,before=336,last=337,R_offset=5,frame_hex=frame.hex(),frame_words=[int.from_bytes(frame[i:i+2],'little')for i in range(0,40,2)],stage=7))
 insert+=bytes.fromhex('00ff');new=old[:0xb6]+insert+old[0xb6:];end=0xc200+len(new)
 need(len(insert)==170 and len(new)==387 and end==0xc383 and new[0x15e:0x160]==bytes.fromhex('00ff'),'six independent layout')
 need(stable[0x1142cf:0x114383]==bytes([255])*(0x383-0x2cf),'new event tail FF')
 inherited=bytearray(stable[0x10e100:0x10e21b])
 for x,y in [('a9cf8d9f12a9c28da012','a9838d9f12a9c38da012'),('ad9c12c9cdc2','ad9c12c981c3')]:
  x,y=bytes.fromhex(x),bytes.fromhex(y);need(inherited.count(x)==1,'inherited finalexit operand');inherited=inherited.replace(x,y)
 q=Code(0xfda0 if FOUR else 0xe100);q.mark('entry');q.p('08c23048da5ae220')
 for code in ['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc920']:
  q.p(code);q.br('D0','delegate')
 q.p('c220ad9f12c9'+le(end));q.br('D0','delegate');q.p('ade01529ff0fc9f900');q.br('D0','delegate');q.p('e220aff9107e29f0c910');q.br('D0','delegate')
 if FOUR:
  q.p('c220ad9c12c961c3');q.br('D0','check_cue');q.mark('layout_entry');contact(q,'delegate')
  q.p('e220bf'+le(CONTACT_TABLE+8)+bank()+'290f8d9412bf'+le(CONTACT_TABLE+9)+bank()+'8d9312')
  q.p('c220a963c38d9c12c2307afa6828');q.mark('layout_resume');q.p('5ca5a000');q.mark('check_cue')
 q.p('c220ad9c12c980c2');q.br('D0','ordinary_lookup');q.p('e220'+progress_test());q.br('D0','delegate')
 if FOUR:contact(q,'delegate')
 else:q.p('c220ad0b10c9754a');q.br('D0','delegate')
 q.long('22','cue_entry');q.p('c220a982c28d9c12c2307afa6828');q.mark('cue_resume');q.p('5ca5a000');q.mark('ordinary_lookup')
 lookup(q,'bridge_lookup','delegate');q.mark('registered');q.long('bf','registration_table',4);q.p('aa');q.long('22','entry_helper');q.mark('returned');lookup(q,'return_lookup','delegate');q.long('bf','registration_table',2);q.p('8d9c12c2307afa6828');q.mark('resume_jump');q.p('5ca5a000');q.mark('delegate');q.p('c2307afa6828 5c'+le(DELEGATE)+'21')
 s=Code(0xea00);s.mark('entry');s.mark('entry_helper');s.p('8b0bc230a01400');s.mark('template_load');s.p('bf0000'+bank()+'48caca88');s.br('D0','template_load');s.mark('locals_ready');s.p('e220a90148abf400182b')
 scratch=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf];targets=[0x815d,0xef27,0xd836,0xd2dc,0xc38d,0xc397]
 s.mark('loop');s.p('c220a3031a');s.mark('update_write');s.p('8303e220');s.mark('pump');s.p('22038000')
 for target in targets[:5]+[0xc38d]*3:s.p('22'+le(0xe980+targets.index(target)*7)+bank())
 s.mark('pump_done');s.p('ea');s.mark('controller_begin');scope(s,end,'fail');lookup(s,'controller_lookup','fail');hardware(s,'before')
 # Re-lookup is not needed after straight-line hardware checks: X remains row index.
 s.p('c220a303');s.long('df','registration_table',8);s.br('B0','count_maybe_last');s.jump('count_below_last');s.mark('count_maybe_last');s.br('D0','fail');s.mark('count_below_last');s.long('df','registration_table',6);s.br('90','fail');s.br('F0','fail')
 s.p('e220');s.long('bf','registration_table',12);s.br('F0','publication')
 s.p('c220');s.long('bf','registration_table',8);s.p('38e303a8');record_pointer(s);s.p('98df000000');s.br('D0','fail');s.p('e220bf020000c9'+('01'if side=='candidate'else'41'));s.br('D0','fail');s.p('c220bf000000');s.br('F0','empty');s.p('3a');s.mark('R_decrement_write');s.p('9f000000');s.jump('controller_done')
 s.mark('empty');s.p('e220a9'+('02'if side=='candidate'else'42'));s.mark('empty_phase_write');s.p('9f020000');s.jump('controller_done')
 s.mark('publication');s.p('c220a303');s.long('df','registration_table',8);s.br('D0','fail');record_pointer(s);s.p('bf000000');s.br('D0','fail');s.p('e220bf020000c981');s.br('D0','fail');s.jump('controller_done')
 s.mark('busy');s.p('e220');s.jump('controller_done');s.mark('controller_done');s.p('e220ea');s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in scratch:s.p('a5'+bytes([a]).hex()+'48')
 s.mark('sweep_saved')
 for i in range(7,13):s.mark('owned_'+str(i));s.p('a9'+bytes([i]).hex()+'22a3e9'+bank())
 s.mark('sweep_services_done')
 for a in reversed(scratch):s.p('6885'+bytes([a]).hex())
 s.p('2babc2307afa6828');s.mark('sweep_restored');lookup(s,'final_lookup','fail');hardware(s,'after',strict=True)
 s.p('c220a303');s.long('df','registration_table',8);s.br('90','loop');s.br('D0','fail');s.p('e220');s.long('bf','registration_table',12);s.br('F0','final_publication')
 record_pointer(s);s.p('bf000000');s.br('D0','fail');s.p('e220bf020000c9'+('02'if side=='candidate'else'42'));s.br('D0','fail');s.mark('positive_empty');s.p('ea');s.jump('final_source')
 s.mark('final_publication');record_pointer(s);s.p('bf000000');s.br('D0','fail');s.p('e220bf020000c981');s.br('D0','fail');s.mark('positive_publication');s.p('ea')
 s.mark('final_source');scope(s,end,'fail');s.mark('locals_done');s.p('c2203b186928001b2babe220');s.mark('scene_return');s.p('6b');s.mark('fail');s.p('80fe')
 t=Code(0xe220);t.mark('registration_table');table_at=t.labels['registration_table'];t.b.extend(bytes(len(rows)*16));f=Code(0xf4c0 if FOUR else (0xf444 if MASK_B9 else 0xf440));f.mark('frame_templates')
 for row in rows:
  row['frame_offset']=f.org+len(f.b);row['frame_tail']=row['frame_offset']+38;f.b.extend(bytes.fromhex(row['frame_hex']))
 for j,row in enumerate(rows):
  data=struct.pack('<HHHHHBBBBH',row['source'],row['continuation'],row['frame_tail'],row['before'],row['last'],row['actor'],row['mask'],row['mode'],0,row['R_offset']);need(len(data)==16,'registration descriptor size');off=table_at-t.org+j*16;t.b[off:off+16]=data
 scene=s.done(t.labels);bridge=q.done(s.labels|t.labels|{'cue_entry':0xe300});tables=t.done();templates=f.done();need(s.org+len(scene)<=f.org and f.org+len(templates)<=0xf6e0 and t.org+len(tables)<=0xe400,'code and table free bounds');need(q.org+len(bridge)<=(0x10000 if FOUR else t.org),'bridge fits owned region')
 thunks=b''.join(bytes.fromhex('f414805c')+a.to_bytes(2,'little')+bytes([1])for a in targets)
 edits=[(0xcfc94,bytes.fromhex('b506')),(0x114200,new),(0x100000+q.org,bridge),(0x10e800,bytes(inherited)),(0x10e980,thunks),(0x10ea00,scene),(0x10e220,tables),(0x100000+f.org,templates)]
 if FOUR:
  # One word per direction; the second table is low-Y/high-X pairs.
  edits.append((0x100000+CONTACT_TABLE,b''.join(x.to_bytes(2,'little') for x in CONTACT_XY)+bytes(v for operand in LAYOUT for v in (operand&15,operand>>4))))
 spans=sorted((off,off+len(data))for off,data in edits);need(all(spans[i][1]<=spans[i+1][0]for i in range(len(spans)-1)),'nonoverlap')
 for off,data in edits:
  if 0x10e220<=off<0x110000:need(stable[off:off+len(data)]==bytes([255])*len(data),'private free span')
  b[off:off+len(data)]=data
 b[0x7fdc:0x7fe0]=bytes(4);cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little')
 allowed=set(range(0x7fdc,0x7fe0))
 for off,data in edits:allowed.update(range(off,off+len(data)))
 dif={i for i,(x,y)in enumerate(zip(stable,b))if x!=y};need(dif<=allowed,'unrelated mutation');need(b[0x2172:0x2176]==stable[0x2172:0x2176],'common hook preserved')
 return bytes(b),dict(status='UNVERIFIED_TEMPORARY_ALL_WAKE_PROBE',side=side,stable_sha256=STABLE,output_sha256=sha(b),bridge_labels={k:bus(v) for k,v in q.labels.items()},scene_labels={k:bus(v) for k,v in(s.labels|t.labels|f.labels).items()},registrations=rows,transform=0xc2b6,sentinel=0xc2b6,continuation=0xc2b8,next_unregistered_sentinel=0xc35e,script_end=end,fragment_hex=fragments,insert_hex=insert.hex(),insert_bytes=len(insert),local_words=[r['frame_words']for r in rows],local_bytes=40,pump_iterations=337,frame_hex=[r['frame_hex']for r in rows],scratch_dp=scratch,transient_sweep_stack_bytes=21,scene_bytes=len(scene),bridge_bytes=len(bridge),registration_bytes=208,template_bytes=520,edits=[dict(offset=off,bytes=len(data))for off,data in edits],changed_offsets=sorted(dif),common_hook_unchanged=True,new_persistent_RAM=0)
