"""Sheryl-local synchronous battle adapter. Source emitter, not release approval."""
from __future__ import annotations
import struct
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from unit9_sheryl_choice_fixture import helper as choice_helper
from unit9_sheryl_gate_reward_fixture import build_code
from unit9_sheryl_revisit_fixture import classifier, official_sources
from unit9_sheryl_mapaa_fixture import helper as counter_helper

class Code:
    def __init__(self, org):
        self.org=org; self.b=bytearray(); self.labels={}; self.fix=[]
    def p(self,h): self.b.extend(bytes.fromhex(h))
    def mark(self,n): self.labels[n]=self.org+len(self.b)
    def br(self,op,n):
        self.p({'F0':'D0','D0':'F0','90':'B0','B0':'90'}[op]+'03820000');self.fix.append((len(self.b)-2,n,'rel'))
    def jump(self,n): self.p('820000');self.fix.append((len(self.b)-2,n,'rel'))
    def call(self,n): self.p('22000021');self.fix.append((len(self.b)-3,n,'abs'))
    def done(self,external=None):
        labels=self.labels| (external or {})
        for pos,n,kind in self.fix:
            v=labels[n] if kind=='abs' else labels[n]-(self.org+pos+2)
            self.b[pos:pos+2]=v.to_bytes(2,'little',signed=kind=='rel')
        return bytes(self.b)

def record(wsc,eid):
    p,b,u,n=struct.unpack_from('<HBBH',wsc,0x4b000+eid*8)
    assert u==0
    return wsc[(b&63)*65536+p:(b&63)*65536+p+n]

def scripts(wsc):
    intro=record(wsc,0x418)
    assert intro==bytes.fromhex('1093a23f113f245b968ff7f71215')
    explanation=record(wsc,0x419)
    upper=wsc[688142:688149];lower=wsc[688151:688157]
    assert upper.hex()=='8f959c9158948b' and lower.hex()=='a89993b75c5b'
    root=bytes.fromhex('130c3020')+intro+bytes.fromhex('130c3020')+explanation
    root+=bytes.fromhex('111718')+upper+bytes.fromhex('1118')+lower+bytes.fromhex('171900ff')
    source=0xba00+len(root)
    root+=bytes.fromhex('040310151115')
    assert source==0xba4d and len(root)==0x53
    post=bytes.fromhex('130c3020')+record(wsc,0x41a).replace(b'\xfe',b'\xff')+bytes.fromhex('15')
    text,_=official_sources(wsc)
    revisit=bytes.fromhex('130c302010')+text+bytes.fromhex('1215')
    return root,post,revisit,source

def outer():
    q=Code(0xb000)
    q.p('08c23048da5a e0ff00');q.br('D0','native')
    q.p('ade01529ff0fc90200');q.br('F0','map');q.p('c9aa00');q.br('D0','native')
    q.mark('map');q.p('adf91529ff00aabd5d1429ff00c94800');q.br('D0','native')
    q.p('8a0aaabd7c14c9ff00');q.br('D0','native')
    q.p('2200c421c901');q.br('F0','offer');q.p('c903');q.br('F0','silent');q.p('c902');q.br('D0','native')
    q.p('a95a8f10ff7fa9098f11ff7fc2307afa6828220c9800')
    q.p('08c23048da5a0b8be220');q.jump('finish')
    q.mark('offer');q.p('e220a95a8f10ff7fa9008f11ff7fc2307afa6828')
    q.mark('conversation_call');q.p('220c9800');q.mark('conversation_return')
    q.p('08c23048da5a0b8be220')
    for h in ('af10ff7fc95a','af11ff7fc904','af9b127e','af9e127ec922'):
        q.p(h);q.br('D0','finish')
    q.p('c220af9c127ec953ba');q.br('D0','finish');q.p('af9f127ec953ba');q.br('D0','finish')
    q.p('e220a9008f10ff7f8f11ff7f')
    q.mark('private_call');q.p('22008220');q.mark('private_return')
    q.mark('award_call');q.p('2200c221');q.mark('award_return');q.p('c901');q.br('D0','finish')
    q.p('a95a8f10ff7fa9028f11ff7fa9200c8018a2ff00a00000220c9800')
    q.mark('finish');q.p('e220a9008f10ff7f8f11ff7fabc2302b7afa68286b')
    q.mark('silent');q.p('c2307afa68286b')
    q.mark('native');q.p('c2307afa68285c0c9800')
    return q.done(),q.labels

def bridge(private_return):
    q=Code(0x8200);q.p('08c23048da')
    # PHP+A16+X16 add five bytes above the private JSL return frame.
    q.p(f'a306c9{(private_return-1)&255:02x}{(private_return-1)>>8:02x}');q.br('D0','fallback')
    q.p('e220a308c921');q.br('D0','fallback')
    q.p('af10ff7f0f11ff7f');q.br('D0','fallback');q.p('af9b127e');q.br('D0','fallback')
    q.p('22008720a9018f00ff7fa9098f03ff7f8ff0157ea90e8ff1157ea9c78f02ff7fa9018f07ff7f')
    q.mark('delegate');q.p('c230fa6828');q.mark('native_call');q.p('22058001');q.mark('native_return')
    q.p('220087206b')
    q.mark('fallback');q.p('c230fa68285c058001')
    return q.done(),q.labels

def startup():
    q=Code(0x8400);q.p('08c23048dae220af07ff7f482240872068c901');q.br('D0','consume')
    for h in ('af02ff7fc9c7','af00ff7fc901','af03ff7fc909','aff0157ec909','aff1157ec90e','af10ff7f0f11ff7f','a571c91d','c220a56fc9e280e220'):
        q.p(h);q.br('D0','consume')
    q.p('22008421eaeaa9018f05ff7fa9098f06ff7f')
    q.mark('consume');q.p('a9008f02ff7fc230fa6828220080026b')
    return q.done(),q.labels

def npc(native_return,private_return):
    q=Code(0xb700);q.p('08c23048')
    # Native C139 frame offsets 1=JSR,3=DP,5=DB,6=bridge,9=outer.
    # This helper adds PHP+A16 (three bytes).
    for off,val in [(4,0xbec8),(6,0x1200),(9,native_return-1),(12,private_return-1)]:
        q.p(f'a3{off:02x}c9{val&255:02x}{val>>8:02x}');q.br('D0','native')
    q.p('e220a308');q.br('D0','native')
    q.p('a30bc920');q.br('D0','native');q.p('a30ec921');q.br('D0','native')
    q.p('c22068285c5ec101')
    q.mark('native');q.p('c2206828adf21589015c3ec101')
    return q.done(),q.labels

def resolver(root,post,revisit):
    q=Code(0xb200);q.p('08c22048e220af10ff7fc95a');q.br('D0','native')
    q.p('e0ff00');q.br('D0','native');q.p('c00000');q.br('D0','native')
    for phase,label in [(0,'root'),(2,'post'),(9,'revisit')]:
        q.p(f'af11ff7fc9{phase:02x}');q.br('F0',label)
    q.p('820000');q.fix.append((len(q.b)-2,'native','rel'))
    for name,start,data,phase in [('root',0xba00,root,1),('post',0xb100,post,3),('revisit',0xbc00,revisit,10)]:
        q.mark(name);end=start+len(data)
        q.p(f'c2206828a9{phase:02x}8f11ff7fa9{start&255:02x}999c12a9{start>>8:02x}999d12a922999e12a9{end&255:02x}999f12a9{end>>8:02x}99a012bb5c70a000')
    q.mark('native');q.p('c2206828daaf1ea61c5c1fa000')
    return q.done(),q.labels

def award(return_site,reward):
    q=Code(0xc200);q.p('08c23048da5ae220')
    # Seven saved bytes before native caller return.
    q.p(f'c220a308c9{(return_site-1)&255:02x}{(return_site-1)>>8:02x}');q.br('D0','fail')
    q.p('e220a30ac921');q.br('D0','fail')
    q.p('aff2157e2901');q.br('F0','fail')
    q.p(f'22{reward&255:02x}{reward>>8:02x}21c901');q.br('D0','fail')
    q.p('c2307afa6828e220a9016b')
    q.mark('fail');q.p('c2307afa6828e220a9006b')
    return q.done(),q.labels

def emit(wsc):
    root,post,revisit,source=scripts(wsc)
    wr,wl=outer();br,bl=bridge(wl['private_return']);st,sl=startup();np,nl=npc(bl['native_return'],wl['private_return'])
    rs,rl=resolver(root,post,revisit)
    gate,gl=build_code(org=0xbe00,callable_gate=True);gate=bytearray(gate)
    off=gl['stop_reward']-0xbe00;gate[off:off+3]=bytes.fromhex('6beaea')
    aw,al=award(wl['award_return'],gl['reward'])
    counter,cl=counter_helper()
    blocks=[(0x10b000,wr,'sheryl_outer'),(0x100200,br,'private_battle_bridge'),(0x100400,st,'native_startup'),(0x10b700,np,'retain_sheryl_actor'),(0x10b200,rs,'sheryl_resolver'),(0x10bc00,choice_helper(source,0xba52,0xba53),'choice_close'),(0x10be00,bytes(gate),'gate_and_storage'),(0x10c200,aw,'private_award'),(0x10c400,classifier(),'sheryl_classifier'),(0x10d000,counter,'counter_contact'),(0x113a00,root,'choice_script'),(0x113100,post,'post_script'),(0x113c00,revisit,'revisit_script')]
    assert len(wr)<0x200 and len(rs)<0x200 and len(st)<0x100 and len(br)<0x200 and len(np)<0x100 and len(aw)<0x100
    return blocks, {'outer':wl,'bridge':bl,'startup':sl,'npc':nl,'resolver':rl,'award':al,'gate':gl,'counter':cl}
