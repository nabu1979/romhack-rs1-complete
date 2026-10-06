"""Final six-mage departure controller and native speech fragments."""
import magic_prefix_sources as prefix
from magic_prefix_sources import need,le,Code,XY,bank,bus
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
def emit_departure(pm):
 side="candidate";exposure=344
 fragments=b''.join(bytes([0x4a,a,COUNTS[a]])+bytes(COUNTS[a]-3)+bytes.fromhex('808000')+prefix.op47(0x1165+a,0) for a in range(7,13))
 need(len(fragments)==82,'six native fragments82')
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
 return {'departure_gateway':(g.org,gateway),'departure_scene':(s.org,scene),'departure_controller':(q.org,controller)},dict(gateway_labels={k:bus(v)for k,v in g.labels.items()},labels={k:bus(v)for k,v in(s.labels|q.labels).items()},fragments=fragments,script_end=END,sentinel=SENTINEL)
