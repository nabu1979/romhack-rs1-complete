#!/usr/bin/env python3
"""Read-only source contract for Unit9 Magic six NPCs; never builds a ROM."""
import argparse, hashlib, json
from pathlib import Path
SFC='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'
WSC='82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'
CURRENT='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise ValueError(msg)
def records(b,p):
    out=[];template=None;actor=6
    while b[p]!=255:
        start=p
        if b[p]==254:
            need(template is not None,'FE without template')
            r=bytearray(template);r[1:4]=b[p+1:p+4];p+=4
        else:
            n=9+b[p+8];r=bytearray(b[p:p+n]);template=bytes(r);p+=n
        out.append(dict(actor=f'{actor:02X}',record=f'{start:06X}',expanded=r.hex().upper(),condition=f'{r[0]:02X}',range=f'{r[1]:02X}',xy=r[2:4].hex().upper(),settings=r[4:6].hex().upper(),event=f'{int.from_bytes(r[6:8],"little"):04X}',payload=r[9:].hex().upper()))
        actor+=1
    return out,p

def check(s,w,c):
    for b,h,n in ((s,SFC,'SFC'),(w,WSC,'WSC'),(c,CURRENT,'current')):need(sha(b)==h,n+' identity')
    need(s[0xc01f2:0xc01f4]==bytes.fromhex('f0f6'),'SFC mapF9 pointer')
    need(w[0x54672:0x54674]==bytes.fromhex('e4cf'),'WSC mapF9 pointer')
    sr,se=records(s,0xc7702);wr,we=records(w,0x5cffa)
    sd={int(r['actor'],16):r for r in sr};wd={int(r['actor'],16):r for r in wr}
    need(se==0xc7747 and we==0x5d067,'record boundaries')
    for i in range(7,13):
        need(sd[i]['xy']==wd[i]['xy'] and sd[i]['settings']=='0068' and sd[i]['event']=='02A8','sleeping correspondence')
    need(len(sr)==13 and len(wr)==20,'record counts')
    # Parse the entire official six-pair replacement block.
    p=0xa25ee;swaps=[]
    for old,new in ((0xa,0x10),(9,0xf),(0xc,0x12),(8,0xe),(0xb,0x11),(7,0xd)):
        need(w[p:p+3]==bytes((0x4a,old,4)) and w[p+7:p+10]==bytes((0x4a,new,4)),'pair commands')
        need(w[p+3]==w[p+10]==2 and w[p+6]==w[p+13]==0xe6 and w[p+14:p+16]==bytes.fromhex('0f01'),'pair timing')
        need(w[p+11:p+13].hex().upper()==wd[old]['xy'],'new at old coordinate')
        swaps.append(dict(offset=f'{p:06X}',old=f'{old:02X}',new=f'{new:02X}',old_relocation=w[p+4:p+6].hex().upper(),new_xy=w[p+11:p+13].hex().upper(),delay='E6',blocking='0F01'));p+=16
    need(p==0xa264e and w[p:p+3]==bytes.fromhex('1b041f'),'display child after replacements')
    p=0xa2667;queues={i:bytearray() for i in range(0xd,0x13)}
    while w[p]==0x4a:
        actor,n=w[p+1:p+3];need(actor in queues,'unexpected exit actor');queues[actor]+=w[p+3:p+3+n];p+=3+n
    need(p==0xa26c8 and w[p:p+5]==bytes.fromhex('0f0129c002'),'wait then completion')
    expected={0x10:'004212421402808000',0xe:'00e4341602808000',0x12:'00e4e4441602808000',0xf:'00e4e4e4341602808000',0x11:'00e4e4e4e4441602808000',0xd:'00e4e4e4e4e43212321402808000'}
    for i,h in expected.items():need(queues[i].hex()==h,'exit queue '+hex(i))
    # Native 4A stores count and payload at base + actor * 16, never appends.
    need(s[0x32ba:0x3300].startswith(bytes.fromhex('fa206ba1daa200a3c920f010c220291f000a0a0a0a186900a4aae220861cfaa97e851e206ba1871cc220e61c')),'native queue address/copy')
    need(s[0xc3e7:0xc3f1]==bytes.fromhex('bf00a47ef01585cac220'),'native zero payload stalls')
    need(int.from_bytes(s[0xc404+0xe*2:0xc406+0xe*2],'little')==0xc424 and s[0xc424]==0x60,'native E handler is RTS')
    need(s[0x2f68:0x2f7b]==bytes.fromhex('fa206ba18523206ba18522206ba192224cd2a0'),'native47 writes supplied address')
    # Official group24 addition refers to an established SFC descriptor.
    ss=s[0xcfc80:0xcfcb0];ww=w[0x50480:0x504b0]
    differences=[i for i,(a,b) in enumerate(zip(ss,ww)) if a!=b]
    need(differences==[20,21] and ww[20:22]==bytes.fromhex('b506'),'descriptor-only difference')
    refs=[i for i in range(0xcf800,0xcfe00,2) if s[i:i+2]==bytes.fromhex('b506')]
    need(len(refs)==16 and refs[0]==0xcf81a,'established SFC descriptor references')
    need(s[0xd1a9:0xd1c4].startswith(bytes.fromhex('bf00f819da297f00894000d019eb0a18690080aaa9ff01547f0d')),'native source pointer and MVN')
    asset=0xd*0x8000+(((0x35*512)+0x8000)&0x7fff)
    need(asset==0x6ea00 and len(set(s[asset:asset+512]))>1,'resident original graphics')
    need(c[0xc76f0:0xc7748]==s[0xc76f0:0xc7748] and c[0xcf800:0xd0000]==s[0xcf800:0xd0000],'current actor data unchanged')
    def chunk(b,a,n):return dict(offset=f'{a:06X}',bytes=n,sha256=sha(b[a:a+n]))
    source_segments={'SFC':[chunk(s,0x32ba,64),chunk(s,0xc384,0x41),chunk(s,0xd18e,0x5d),chunk(s,0xda41,0x62)],'WSC':[chunk(w,0x384797,0x64),chunk(w,0x382f87,0x499),chunk(w,0x3e1350,0x110)]}
    return dict(status='STATIC_CONTRACT_ONLY_NO_ROM_CHANGE_NO_RUNTIME',identities=dict(original_sfc=SFC,original_wsc=WSC,current_fixture=CURRENT),sfc_map_records=sr,wsc_map_records=wr,replacement_order=swaps,exit_queues={f'{i:02X}':b.hex().upper() for i,b in queues.items()},exit_start_order=['10','0E','12','0F','11','0D'],completion_after='0A26C8 blocking 0F01; then 0A26CA C0=2',source_segments=source_segments,asset=dict(descriptor='06B5',sfc_target='0CFC94',wsc_source='050494',other_sfc_references=[f'{i:06X}' for i in refs],loader='01:D18E..D1C3',resolved_asset=chunk(s,asset,512),nonzero_bytes=sum(v!=0 for v in s[asset:asset+512]),wsc_pixel_identity_verified=False),limits=['No SFC implementation selected','No new actor slots or RAM allocated','No timing in rendered frames verified','No graphics refresh or native47 conversion executed','No map-reload/persistence verification','No Unit9/Magic overall PASS'])
def main():
    ap=argparse.ArgumentParser()
    for key in ('sfc','wsc','current','output'):ap.add_argument('--'+key,type=Path,required=True)
    a=ap.parse_args();m=check(a.sfc.read_bytes(),a.wsc.read_bytes(),a.current.read_bytes());a.output.write_text(json.dumps(m,indent=2)+'\n');print(m['status'])
if __name__=='__main__':main()
