"""Final return speaker source emitter; no prebuilt nine-return input."""
import hashlib,struct
SCRATCH=[0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def le(n):return(n&65535).to_bytes(2,'little').hex()
def hb(n):return f'{n&255:02x}'
def off(n):return(n>>16)*0x8000+(n&0x7fff)
class Code:
 def __init__(self,org):self.org=org;self.b=bytearray();self.labels={};self.fix=[]
 def p(self,h):self.b.extend(bytes.fromhex(h))
 def mark(self,n):need(n not in self.labels,'unique label');self.labels[n]=self.org+len(self.b)
 def br(self,op,n):self.p({'D0':'F0','F0':'D0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,n))
 def jump(self,n):self.p('820000');self.fix.append((len(self.b)-2,n))
 def done(self):
  for i,n in self.fix:need(self.labels[n]>>16==self.org>>16,'branch bank');self.b[i:i+2]=((self.labels[n]-self.org-i-2)&65535).to_bytes(2,'little')
  return bytes(self.b)
def check(q,ss,fail='fail'):
 for s in ss:q.p(s);q.br('D0',fail)
def jsl(q,a):q.p('22'+a.to_bytes(3,'little').hex())
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def emit_speaker(wsc,returning):
 old=returning
 need(len(old)==66 and old[-12:]==bytes.fromhex('1b007229b8031115101500ff'),'source tail')
 first=old[:old.index(bytes.fromhex('121015'))+3]
 p,b,_,n=struct.unpack_from('<HBBH',wsc,0x4b000+0x40e*8);e=wsc[(b&63)*65536+p:(b&63)*65536+p+n]
 speech=e[e.index(bytes.fromhex('10b595')):e.index(bytes.fromhex('1e81'))].replace(b'\xfe',b'\xff');need(speech.startswith(bytes.fromhex('10b595')) and speech.endswith(bytes.fromhex('10143015')),'source timed later dialogue')
 writes=[(0x1406,0),(0x14c6,0),(0x14c7,0),(0x1504,0),(0x1505,0),(0x1133,0x80),(0x1134,0x80),(0x1488,0xff),(0x1489,0),(0x1463,0x14),(0x1444,4)]
 init=b''.join(op47(a,v)for a,v in writes)+bytes.fromhex('4a06050000000000')+op47(0x116b,0);need(len(init)==56,'native initializer56')
 script=bytearray(first+bytes.fromhex('1415')+init);stage=0xcb00+len(script);script+=bytes.fromhex('00ff');west=0xcb00+len(script)
 script+=bytes.fromhex('141110130c30b81420')+speech[1:]+bytes.fromhex('0f31');west_end=0xcb00+len(script);script+=bytes.fromhex('00ff');east=0xcb00+len(script)
 script+=bytes.fromhex('141510130c30481420')+speech[1:]+bytes.fromhex('0f41');east_end=0xcb00+len(script);script+=bytes.fromhex('00ff');exit_at=0xcb00+len(script);script+=old[-12:];end=0xcb00+len(script)
 need(end<=0xd000,'future script window');q=Code(0x21dd00);q.mark('gateway');q.p('08c23048da5ae220')
 q.mark('guards');check(q,['ad9b12','ad9e12c922','af10ff7fc95a','af11ff7fc921'],'delegate');q.p('c220ad9c12')
 for ptr,label in [(0xca41,'entry'),(stage,'staged'),(west_end,'step_done'),(east_end,'step_done'),(end-2,'final')]:q.p('c9'+le(ptr));q.br('F0',label)
 q.jump('delegate')
 def domain(fail='fail'):check(q,['c220ade01529ff0fc9f400','e220adf91029f0c920','adfc10c903','ad80182980','ad0518','c220ad0b10cd2b11'],fail)
 def install(ptr):q.p('c220a9'+le(ptr)+'8d9c12a9'+le(end)+'8d9f12');q.jump('resume')
 q.mark('entry');check(q,['ad9f12c983ca'],'delegate');domain('delegate');q.mark('compatibility_transition');install(0xcb00)
 q.mark('staged');check(q,['c220ad9f12c9'+le(end)]);domain();check(q,['c220ad3311c98080','adc6140d0415','ad8814c9ff00','e220ad6314c914','ad4414c904','ad6b11','af60a47ec905'])
 q.mark('actor_entry');jsl(q,0x21fd00);q.mark('actor_return');q.p('e220ad0b10c931');q.br('90','west_text');install(east);q.mark('west_text');install(west)
 q.mark('step_done');domain();check(q,['c220ad9f12c9'+le(end),'e220ad6b11c905']);q.p('c220ad9c12c9'+le(west_end));q.br('D0','east_step')
 check(q,['e220ad0b10186903cd3311','ad0c10cd3411','ad4414c906']);q.jump('outward_drained')
 q.mark('east_step');check(q,['e220ad0b101869fdcd3311','ad0c10cd3411','ad4414c907'])
 q.mark('outward_drained');install(exit_at)
 q.mark('final');check(q,['c220ad9f12c9'+le(end),'ade015c91500','e220adf91029f0c930']);q.p('a9008f10ff7f8f11ff7f');q.jump('delegate')
 q.mark('resume');q.p('c2307afa68285ca5a000');q.mark('delegate');q.p('c2307afa68285c00d221');q.mark('fail');q.p('80fe');gateway=q.done();need(q.org+len(gateway)<=0x21e000,f'gateway verified window: {len(gateway)} bytes')
 s=Code(0x21fd00);s.mark('entry');s.p('8b0b');frame=bytes.fromhex('a55a00000000090000005aa5');need(len(frame)==12,'stack12')
 for i in reversed(range(0,12,2)):s.p('f4'+frame[i:i+2].hex())
 s.mark('locals_ready');s.p('c220ad0b108305e220ad0b10c931');s.br('90','face_west');s.p('a940');s.jump('face_ready');s.mark('face_west');s.p('a930');s.mark('face_ready');s.p('830aa90148abf400182b')
 s.mark('loop');s.p('c220a3031a8303e220');s.mark('pump');jsl(s,0x008003)
 for target in [0x21e950,0x21e957,0x21e95e,0x21e965,0x21e96c,0x21e96c,0x21e96c,0x21e96c]:jsl(s,target)
 s.mark('controller_begin');check(s,['e220ad80182980','ad0518','ad0614','c220adc6140d0415','ad0b10c305','ad2b11c305','ad8814c9ff00','e220ad6314c914','ad441429fcc904','af60a47ec905','c220ad9c12c9'+le(stage),'ad9f12c9'+le(end)])
 s.p('a303c90e00');s.br('B0','fail');s.p('e220a309');s.br('F0','spawn');s.p('c901');s.br('F0','face');s.p('c902');s.br('F0','wait');s.p('c903');s.br('F0','empty');s.jump('fail')
 s.mark('spawn');check(s,['c220ad3311c98080','e220af61a47e']);s.p('ad6b11c902');s.br('B0','fail');s.p('a30ac930');s.br('F0','spawn_west');s.p('a3051869fe');s.jump('spawn_x');s.mark('spawn_west');s.p('a305186902');s.mark('spawn_x');s.p('8f62a47ea3068f63a47ea902');s.mark('publish_spawn');s.p('8f61a47ea9018309');s.jump('sweep')
 s.mark('face');check(s,['e220ad6b11c904','af64a47e']);s.p('a30a');s.mark('publish_face');s.p('8f64a47ea9028309');s.jump('sweep')
 s.mark('wait');s.p('c220a307');s.br('F0','terminal');s.p('3a8307');s.jump('sweep');s.mark('terminal');s.p('e220a903');s.mark('terminal_zero');s.p('8309');s.jump('sweep')
 s.mark('empty');check(s,['e220ad6b11c905']);s.p('a904');s.mark('empty_ack');s.p('8309')
 s.mark('sweep');s.mark('sweep_before');s.p('08c23048da5a8b0be220')
 for a in SCRATCH:s.p('a5'+hb(a)+'48')
 s.mark('sweep_saved');s.p('a906');jsl(s,0x21e973)
 for a in reversed(SCRATCH):s.p('6885'+hb(a))
 s.p('2babc2307afa6828');s.mark('sweep_restored');s.p('e220a309c904');s.br('D0','loop');check(s,['c220a303c90d00']);s.mark('positive');s.p('c2203b18690c001b2babe220');s.mark('return');s.p('6b');s.mark('fail');s.p('80fe');body=s.done();need(s.org+len(body)<=0x220000,'actor controller verified window')
 return {'later_script':(0x114b00,bytes(script)),'speaker_gateway':(off(q.org),gateway),'speaker_controller':(off(s.org),body)},dict(source=0xcb00,stage=stage,west=west,west_end=west_end,east=east,east_end=east_end,exit=exit_at,end=end,gateway_labels=q.labels,actor_labels=s.labels)
