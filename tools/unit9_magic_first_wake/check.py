#!/usr/bin/env python3
"""Read-only checker of one saved first-wake pair. Never starts an emulator."""
import argparse
import collections
import json
from pathlib import Path
from fixture import build, sha, need, STABLE, ORIGINAL
from replay import PINS
from semantics import check as semantic_check, frame, BASE


def read(p):
    return json.loads(p.read_text())


def rows(t, tag):
    return [x for x in t.splitlines() if x.startswith(tag + '\t')]


def fields(x):
    return dict(z.split('=', 1) for z in x.split('\t') if '=' in z)


def diff(a, b):
    need(len(a) == len(b), 'equal byte-image lengths')
    return {i for i, (x, y) in enumerate(zip(a, b)) if x != y}


def word(b, a):
    return int.from_bytes(b[a:a+2], 'little')


def actor_record(b, actor):
    return dict(xy=b[0x1127+2*actor:0x1129+2*actor].hex().upper(),
                cursor=b[0x1165+actor], settings=b[0x143e+actor], kind=b[0x145d+actor],
                event=word(b,0x147c+2*actor), motion=b[0x1400+actor],
                vertical=word(b,0x14ba+2*actor), horizontal=word(b,0x14f8+2*actor),
                queue=b[0xa400+16*actor:0xa410+16*actor].hex().upper())


def source_checks(stable, original, wsc, source, design, roms):
    ids=design['input_identities']
    need(sha(stable)==STABLE==ids['stable_sha256'] and sha(original)==ORIGINAL==ids['original_sfc_sha256'] and sha(wsc)==ids['original_wsc_sha256'], 'exact three input identities')
    need(source['private_controller']['sha256']==sha(Path(__file__).with_name('fixture.py').read_bytes()), 'emitted fixture source pin')
    checked=[]
    for q in design['sfc_source_spans']:
        lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16)
        need(sha(original[lo:hi])==q['sha256'] and stable[lo:hi]==original[lo:hi], 'design original/native span '+q['name'])
        for rom,_ in roms.values():
            need(rom[lo:hi]==original[lo:hi], 'probe preserves native span '+q['name'])
        checked.append(dict(domain='SFC',name=q['name'],sha256=q['sha256']))
    for q in design['wsc_source_spans']:
        lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16)
        need(sha(wsc[lo:hi])==q['sha256'], 'WSC design span '+q['name'])
        checked.append(dict(domain='WSC',name=q['name'],sha256=q['sha256']))
    q=design['wsc_first_pair'];lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16)
    need(wsc[lo:hi]==bytes.fromhex(q['bytes']), 'exact official replacement pair bytes')
    for q in source.get('anchors',[]):
        off=int(q['file_offset'],16);b=bytes.fromhex(q['bytes'])
        need(stable[off:off+len(b)]==original[off:off+len(b)]==b, 'native contract anchor')
        for rom,_ in roms.values():
            need(rom[off:off+len(b)]==b, 'probe native anchor')
    for q in source.get('source_spans',[]):
        lo,hi=int(q['file_start'],16),int(q['file_end_exclusive'],16)
        need(sha(stable[lo:hi])==q.get('stable_sha256',q.get('sha256')), 'inherited native source span '+q['name'])
        if q.get('original_equal',True):
            need(stable[lo:hi]==original[lo:hi], 'inherited original span')
        for rom,_ in roms.values():
            need(rom[lo:hi]==stable[lo:hi], 'inherited source unchanged')
    for q in source.get('wsc_anchors',[]):
        off=int(q['file_offset'],16);b=bytes.fromhex(q['bytes'])
        need(wsc[off:off+len(b)]==b, 'inherited WSC anchor')
    for q in source.get('wsc_source_spans',[]):
        need(sha(wsc[int(q['file_start'],16):int(q['file_end_exclusive'],16)])==q['sha256'], 'inherited WSC source span')
    need(stable[0x1142cf:0x1142ed]==bytes([255])*30,'original newly occupied event extension is all FF')
    for side,(rom,m) in roms.items():
        need((m['sentinel'],m['continuation'],m['sentinel2'],m['continuation2'],m['script_end'])==(0xc2ac,0xc2ae,0xc2c6,0xc2c8,0xc2ed), 'independent two-sentinel layout')
        fragment=bytes.fromhex('4A0A010047116F00471490FF471491004714670A47144808' if side=='candidate' else '4A0A01F147116F00471490A8471491024714676847144800')
        need(bytes.fromhex(m['fragment_hex'])==fragment and rom[0x1142ac:0x1142ca]==bytes.fromhex('00FF')+fragment+bytes.fromhex('00FF00FF'), 'native publication and unregistered next sentinel bytes')
        need(rom[0x2172:0x2176]==stable[0x2172:0x2176], 'unchanged common hook')
        need(m['local_bytes']==40 and m['transient_sweep_stack_bytes']==21 and m['new_persistent_RAM']==0 and m['pump_iterations']==56,'private resource contract')
        for call in (1,2):
            expected=bytes.fromhex('A55A')+(call-1).to_bytes(2,'little')+b''.join((54 if call==2 and i==10 else 0).to_bytes(2,'little')+bytes([0x81 if call==1 and i==10 else (1 if side=='candidate' else 0x41) if call==2 and i==10 else 0x80,0xc7]) for i in range(7,13))+bytes.fromhex('963CC3695AA5699642BD18E7')
            need(bytes.fromhex(m['frame_hex'][call-1])==expected,'independent complete initial frame')
    return checked


def cpu_fields(row):
    f=fields(row)
    f['ps']=f.get('ps',f.get('p'));f['dbr']=f.get('dbr',f.get('db'))
    names=('a','x','y','ps','d','dbr','sp')
    need(all(f.get(k) is not None for k in names),'saved complete CPU registers')
    return {k:f[k] for k in names}


def main():
    p=argparse.ArgumentParser()
    for n in ('stable','original','wsc','work','source','output'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--design',type=Path,default=Path(__file__).resolve().parent.parent/'design-contract.json')
    a=p.parse_args();stable=a.stable.read_bytes();original=a.original.read_bytes();wsc=a.wsc.read_bytes();source=read(a.source);design=read(a.design);w=a.work
    roms={s:build(stable,original,s) for s in ('candidate','control')}
    source_spans=source_checks(stable,original,wsc,source,design,roms)
    scratch={0x1800+i for i in (0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf)}
    pending=(0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832)
    artifacts={};results={};entries={};finals={};entry_cpus={};last={};timers={};sweeps={};nmis={};dmas={};background={};publications={};abi={}
    for side,(rom,m) in roms.items():
        g=w/('guard_'+side);d=w/('pair_'+side);gi=read(g/'identity.json');di=read(d/'identity.json');t=(d/'abi.tsv').read_text();o=(d/'observer.lua').read_text()
        for label,dr,ids,mode in [('guard_'+side,g,gi,'guard'),('pair_'+side,d,di,'active')]:
            need(ids['exit_code']==0 and ids['diagnostic_count']==0 and (dr/'runner.log').read_text()=='','clean runtime '+label)
            need((dr/'probe.sfc').read_bytes()==rom and read(dr/'build.json')==m,'exact independently rebuilt ROM '+label)
            need((dr/'observer.lua').read_bytes()==Path(__file__).with_name(mode+'.lua').read_bytes(),'published observer equals saved observer '+label)
            for k,f in [('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')]:
                need(sha((dr/f).read_bytes())==ids[k]['sha256'],'saved runtime hash '+label+'/'+k)
            for k in ('core','runner'):
                need(ids[k]['sha256']==PINS[k],'runtime core/runner pin')
            artifacts[label]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes())) for f in sorted(dr.iterdir()) if f.is_file()}
        gr=read(g/'result.json')
        need(gr==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=0,native4a=0),'natural independently reached first sleeping entry')
        need(gi['state']['sha256']==PINS['state'] and gi['state_ram']['sha256']==PINS['state_ram'],'source state pins')
        setup=(g/'setup_writes.tsv').read_text().splitlines()[1:]
        need(len(setup)==130 and sum(x.split('\t')[1]!=x.split('\t')[2] for x in setup)==9,'declared approach setup only')
        need(di['state']['sha256']==sha((g/'entry.mss').read_bytes()) and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'own-ROM saved-entry lineage')
        need(di['setup_game_writes']==0 and 'emu.write' not in o and 'emu.setState' not in o,'active observer read-only')
        need('for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then' in o and 'local address=bank*0x10000+0x4200' in o, 'all 128 CPU-visible 4200 mirror observer registration')
        rr=read(d/'result.json')
        need(rr['result']==('FIRST_WAKE_E6_EMPTY_POSITIVE_RETURN' if side=='candidate' else 'EQUAL56_INACTIVE_EXPOSURE_CONTROL_RETURN'),'positive success marker; cap alone is not success')
        for k,v in dict(frames=56,nmi=56,irq=0,pumps=56,calls=448,thunk_returns=784,services=224).items():
            need(rr[k]==v,'runtime count '+k)
        need(0x1ea2<=rr['observed_min_sp']<=0x1ed8 and 0x1ea2<=rr['stack_write_min'] and rr['stack_write_max']==0x1f0d,'conditional stack bound')
        e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();need(len(e)==len(f)==0x20000,'full WRAM images')
        entries[side],finals[side],entry_cpus[side]=e,f,read(g/'entry_cpu.json')
        need(e==(g/'entry.ram').read_bytes(),'active entry exactly own guard WRAM')
        need(e[0x187e]==2 and f[0x187e]==9 and e[0x181d]==2 and f[0x181d]==2,'natural ordinary/effect cursor continuity')
        need(e[0x10f9]==f[0x10f9]==0x1d and word(e,0x129c)==0xc2ac and word(f,0x129c)==0xc2c8,'bounded B8 and stop before next unregistered sentinel')
        need(all(e[q]==f[q] for q in pending),'protected pending bytes')
        for lo,hi in ((0x1000,0x1100),(0x1ff00,0x1ff42),(0x1883,0x1888),(0xa300,0xa310)):
            need(e[lo:hi]==f[lo:hi],'protected full source span')
        for i in range(7,13):
            r=actor_record(e,i)
            need(r['cursor']==r['settings']==r['motion']==r['vertical']==r['horizontal']==0 and r['kind']==0x68 and r['event']==0x2a8 and r['queue'].startswith('01F1'),'all six natural sleepers')
            if i!=10:
                need(actor_record(f,i)==r,'entire inactive actor record and full16-byte queue unchanged')
        for tick in range(1,57):
            for tag in ('before','after'):
                b=(d/f'sweep_{tag}_{tick}.ram').read_bytes()
                for i in (7,8,9,11,12):
                    need(actor_record(b,i)==actor_record(e,i),'five inactive records unchanged at every sweep boundary')
        before=[fields(x) for x in rows(t,'TIMER_BEFORE')];after=[fields(x) for x in rows(t,'TIMER_AFTER')]
        need(len(before)==len(after)==56,'exact56 timer opportunities');timers[side]=[]
        for tick,(x,y) in enumerate(zip(before,after),1):
            expected=frame(m,tick);R=int.from_bytes(expected[16:18],'little');ph=expected[18]
            need(int(x['update'])==int(y['update'])==tick and int(y['R'])==R and int(y['phase'])==ph,'R54 consumed2..55; empty phase56 only')
            need(int(x['R'])==(0 if tick==1 else 56-tick) and int(x['phase'])==(0x81 if tick==1 else 1 if side=='candidate' else 0x41),'exact pre-controller timer/phase')
            q='0100' if tick>1 and side=='candidate' else '01F1'
            need(y['queue'].startswith(q) and y['xy']=='714A' and y['motion']=='00/0000/0000','timer has native held definition and zero motion')
            timers[side].append(dict(update=tick,before_R=int(x['R']),after_R=R,phase=ph,queue=y['queue'],cursor=y['cursor']))
        se=[fields(x) for x in rows(t,'SELECTED_ENTRY')];sr=[fields(x) for x in rows(t,'SELECTED_RETURN')]
        need(len(se)==len(sr)==560,'complete native selected ledger');ordinary=[];visits={f'{i:02X}':[] for i in range(13,19)}
        for idx,(x,y) in enumerate(zip(se,sr)):
            tick,j=idx//10+1,idx%10;owner='ordinary' if j<4 else 'owned';actor=(2+(tick-1)*4+j)%31 if j<4 else j+3
            need((int(x['tick']),x['owner'],int(x['actor'],16))==(tick,owner,actor),'all56 exact native service order')
            need(all(x[k]==y[k] for k in ('tick','owner','actor')),'native service/return pairing')
            if owner=='ordinary':
                ordinary.append(actor)
                if 13<=actor<=18:visits[f'{actor:02X}'].append(tick)
            if 7<=actor<=12:
                need(all(x[k]==y[k] for k in ('xy','motion','queue')),'owned actors retain coordinate/motion/queue through native service')
                if actor==10 and side=='candidate' and tick==2 and owner=='owned':
                    need(x['cursor']=='00' and y['cursor']=='01','candidate native00 initializes once at first owned update2')
                else:
                    need(x['cursor']==y['cursor'],'no other owned cursor change')
        need(len(ordinary)==224 and visits==design['finite_native_gate']['service_updates'],'exact original0D..12 seven-visit schedule')
        sb=rows(t,'SWEEP_BEFORE');sz=rows(t,'SWEEP_RESTORED');ss=rows(t,'SWEEP_SAVED')
        need(len(sb)==len(sz)==len(ss)==56,'56 full snapshot/restoration pairs');sweeps[side]=[]
        for tick in range(1,57):
            b=(d/f'sweep_before_{tick}.ram').read_bytes();z=(d/f'sweep_after_{tick}.ram').read_bytes()
            need(all(b[q]==z[q] for q in scratch),'all11 scratch bytes restored')
            need(cpu_fields(rows(t,'SWEEP_CPU_BEFORE')[tick-1])==cpu_fields(rows(t,'SWEEP_CPU_AFTER')[tick-1]),'all10 CPU bytes restored')
            need(fields(rows(t,'SWEEP_CPU_BEFORE')[tick-1])['emulation']==fields(rows(t,'SWEEP_CPU_AFTER')[tick-1])['emulation']=='false','native mode preserved')
            need(fields(sb[tick-1])['scratch']==fields(sz[tick-1])['scratch'],'logged scratch restoration')
            need(int(fields(ss[tick-1])['sp'],16)==0x1ed8-21,'21-byte selected snapshot only')
            need(b[BASE:BASE+40]==z[BASE:BASE+40]==frame(m,tick),'all40 locals/canaries preserved')
            ds=diff(b,z)-set(range(0x1e00,0x2000));want={0x116f} if tick==2 and side=='candidate' else set()
            need(ds==want,'exact selected-sweep nonstack footprint')
            need(b[0x1ed9:0x2000]==z[0x1ed9:0x2000],'live-above-idle stack remains unchanged')
            sweeps[side].append(dict(update=tick,nonstack_changed_offsets=[f'{v:05X}' for v in sorted(ds)],full_CPU_10_bytes_and_scratch_11_bytes_restored=True,full40byte_frame_preserved=True))
        pos=[fields(x) for x in rows(t,'POSITIVE_FINAL')];closed=[fields(x) for x in rows(t,'LOCALS_CLOSED')];nrtn=[fields(x) for x in rows(t,'NORMAL_RETURN')]
        need([(int(x['call']),int(x['update'])) for x in pos]==[(1,1),(2,56)] and [int(x['call']) for x in closed]==[1,2],'two positive closed frames')
        need([(int(x['call']),int(x['pump']),x['source'],x['cursor']) for x in nrtn]==[(1,1,'C2AE','06'),(2,56,'C2C8','09')],'both real VM continuations and scheduler continuity')
        caller=[rows(t,'ENTRY')[0],rows(t,'SECOND_CALLER')[0]]
        for i in range(2):
            need(cpu_fields(caller[i])==cpu_fields(rows(t,'RETURN_CPU')[i]),'each native VM caller fully restored')
            need(fields(rows(t,'RETURN_CPU')[i])['emulation']=='false','native caller mode restored')
        abi[side]=dict(callers=[fields(v) for v in caller],returns=nrtn,local_frames=2,selected_snapshot_bytes=21,final_stop='Restored bridge resume-jump boundary21:E197, before JML00:A0A5; C2C8 next00FF is not fetched.')
        pb=(d/'publication_before.ram').read_bytes();pa=(d/'publication_after.ram').read_bytes()
        need(word(pb,0x129c)==0xc2ae and word(pa,0x129c)==0xc2c6 and pb[0x187e]==pa[0x187e]==6 and pb[0x181d]==pa[0x181d]==3,'native publication has no hidden shared pump')
        expected_actor=actor_record(pb,10);need(expected_actor==actor_record(e,10),'full sleeping prepublication actor')
        for i in (7,8,9,11,12):
            need(actor_record(pb,i)==actor_record(pa,i)==actor_record(e,i),'five full sleepers unchanged during publication')
        pub=[fields(x) for x in rows(t,'NATIVE_PUBLICATION')];stores=[fields(x) for x in rows(t,'PUBLICATION_STORE')]
        need([(x['op'],x['source'],x['pc'],x['pump']) for x in pub]==[('4A','C2AE','00B2BA','1')]+[('47',f'{v:04X}','00AF68','1') for v in range(0xc2b2,0xc2c6,4)],'exact one4A/five47 VM sequence')
        values=[0,255,0,10,8] if side=='candidate' else [0,0xa8,2,0x68,0]
        need([(int(x['address'],16),int(x['value'],16),x['nextpc']) for x in stores]==[(q,v,'00:AF78') for q,v in zip((0x116f,0x1490,0x1491,0x1467,0x1448),values)],'native47 order/provenance with settings last')
        target=actor_record(pa,10)
        need(target['xy']=='714A' and target['cursor']==0 and target['motion']==target['vertical']==target['horizontal']==0,'no transient state invented by publication')
        need(target['settings']==(8 if side=='candidate' else 0) and target['kind']==(10 if side=='candidate' else 0x68) and target['event']==(255 if side=='candidate' else 0x2a8),'one in-place standing definition')
        need(target['queue']==('0100'+expected_actor['queue'][4:] if side=='candidate' else expected_actor['queue']),'only native queue payload publication')
        fin=actor_record(f,10);need(fin|{'cursor':0}==target and fin['cursor']==(1 if side=='candidate' else 0),'final held00 or inactive01F1 predicate')
        pubs_diff=diff(pb,pa)
        allowed_pub={0x1219,0x121c,0x121d,0x121e,0x1222,0x1223,0x129c,0x129d,0x116f,0x1490,0x1491,0x1467,0x1448,0xa4a0,0xa4a1}|set(range(0x1800,0x1900))|set(range(0x1ea2,0x1f0e))
        need(pubs_diff<=allowed_pub,'no unrelated publication footprint')
        publications[side]=dict(native_operations=pub,definition_stores=stores,before=expected_actor,after=target,final=fin,full_WRAM_changed_offsets=[f'{q:05X}' for q in sorted(pubs_diff)])
        need(len(rows(t,'SWEEP_CPU_BEFORE'))==len(rows(t,'SWEEP_CPU_AFTER'))==56 and len(rows(t,'RETURN_CPU'))==2,'complete CPU trace arrays')
        need(not any(rows(t,k) for k in ('PENDING_WRITE','QUIET_WRITE','NMITIMEN_WRITE','OPTIONAL_8020_WRITE','GFX_HEADER_WRITE')),'no pending/quiet/4200/config writes')
        irqs=rows(t,'IRQ_STATE');need(len(irqs)==401 and all('enableHorizontalIrq=false' in x and 'enableVerticalIrq=false' in x and 'irqSource=0' in x for x in irqs),'actual IRQ disabled at all sampled boundaries')
        need(len(rows(t,'QUIET_008003'))==56 and all(x.endswith('00,00,00,00,00') for x in rows(t,'QUIET_008003')),'all56 original quiet pumps')
        ef=[fields(x) for x in rows(t,'EF27_SELECTED')]
        need(len(ef)==56 and [i+1 for i,x in enumerate(ef) if x['descriptor']=='61']==[7,15,23,31,39,47,55] and all(x['descriptor'] in ('00','61') for x in ef),'seven native61 effects')
        trans=rows(t,'TRANSITIVE_BOUNDARY');need(all(x.split('\t')[1] in ('019531','21D000') for x in trans),'no excluded dispatch/contact')
        geo=[fields(x) for x in rows(t,'BACKGROUND_GEOMETRY')];need(len(geo)==336,'all56 renderer geometry samples')
        for j,x in enumerate(geo):
            need(int(x['pump'])==j//6+1 and int(x['actor'],16)==13+j%6 and int(x['dx'])==0x75-int(x['x'],16)>=12,'native background stays west/outside visible band')
        initial_dx=[0x75-e[0x1127+2*i] for i in range(13,19)];need(initial_dx==[26,19,16,19,20,21],'exact initial background geometry')
        background[side]=dict(ordinary_visits=visits,initial_x_distances=initial_dx,minimum_observed_x_distance=min(int(x['dx']) for x in geo),effect61_updates=[7,15,23,31,39,47,55],contact_prechecks=sum('019531' in x for x in trans),inherited_fallbacks=sum('21D000' in x for x in trans),contact_or_event_dispatches=0)
        ns=[fields(x) for x in rows(t,'NMI_ENTRY')];nt=[fields(x) for x in rows(t,'NMI_RTI')];na=[fields(x) for x in rows(t,'NMI_AFTER_RTI')]
        need(len(ns)==len(nt)==len(na)==56,'complete56 NMI to RTI to actual-return ledger')
        for i,(en,rt,ret) in enumerate(zip(ns,nt,na)):
            need(int(en['seq'])==int(rt['seq'])==int(ret['seq'])==i+1,'NMI sequence pairing')
            need(int(en['master'])<int(rt['master'])<int(ret['master']) and int(ret['master'])-int(en['master'])==int(ret['duration']),'actual NMI timing')
            need(ret['pc'].replace(':','')==rt['target'],'RTI target actually reached')
            if i<55:need(int(ret['master'])<int(ns[i+1]['master']),'NMI nonnested/nonoverlapping')
        for tag in ('NMI_PENDING_AT_RTI','NMI_PENDING_AFTER_RTI'):
            v=rows(t,tag);need(len(v)==56 and all('needNmi=false\tirqSource=0' in x for x in v),'no pending interrupt '+tag)
        dma=[fields(x) for x in rows(t,'DMA_CHANNEL') if '\tSTART_' in x];counts=collections.Counter((x['channel'],x['bytes']) for x in dma)
        need(counts=={('6','544'):56,('4','64'):7,('5','64'):7},'actual seven effect DMA4/5 plus56 OAM transfers')
        need(all(x['source']=='00:1A00' and x['baddr']=='04' for x in dma if x['channel']=='6'),'actual544-byte OAM DMA source is native buffer')
        nmis[side]=[dict(sequence=i+1,duration_master_clocks=int(x['duration']),return_pc=x['pc'],entry_master_clock=int(ns[i]['master']),return_master_clock=int(x['master'])) for i,x in enumerate(na)]
        dma_nmi=[]
        for line in rows(t,'DMA_SNAPSHOT'):
            if '\tSTART_' not in line:continue
            x=fields(line);clock=int(x['master']);matched=[i+1 for i,(lo,hi) in enumerate(zip(ns,na)) if int(lo['master'])<clock<int(hi['master'])]
            need(len(matched)==1 and x['nmi_depth']=='1','each DMA belongs to exactly one actual NMI')
            dma_nmi.append(dict(NMI=matched[0],mask=x['mask'],master_clock=clock))
        need([x['NMI'] for x in dma_nmi if x['mask']=='40']==list(range(1,57)),'one actual OAM DMA perNMI')
        for mask in ('10','20'):
            need([x['NMI'] for x in dma_nmi if x['mask']==mask]==[8,16,24,32,40,48,56],'effect DMA is followingNMI after61 service')
        need(len(dma_nmi)==70,'exact70 DMA starts')
        dmas[side]=dict(counts=[dict(channel=int(k[0]),bytes=int(k[1]),selections=v) for k,v in sorted(counts.items())],total_bytes=sum(int(x['bytes']) for x in dma),NMI_assignment=dma_nmi)
        aw=[x.split('\t') for x in (d/'actor_writes.tsv').read_text().splitlines()];native=[x.split('\t') for x in (d/'native_writes.tsv').read_text().splitlines()];sw=[x.split('\t') for x in (d/'stack_writes.tsv').read_text().splitlines()]
        render_tile=[x for x in native if int(x[0],16)==0x1aa2]
        need(len(render_tile)==56 and all(fields('\t'.join(x))['tick']==str(i+1) for i,x in enumerate(render_tile)),'native renderer covers every update')
        need(all(x[2]==('00' if side=='candidate' and i>=1 else 'E0') and x[3]=='01:DF73' for i,x in enumerate(render_tile)),'standing tile first published by native renderer atupdate2')
        publications[side]['visibility']={'first_postpublication_D836_update':2,'first_native_standing_OAM_write_update':2 if side=='candidate' else None,'first_following_native_OAM_DMA_NMI':3,'rendered_image_timing_equivalence_claim':False}
        need(not any(int(x[0],16) in {0x1127+2*i+j for i in range(7,13) for j in (0,1)} for x in aw),'no owned coordinate writes')
        queuewrites=[x for x in native if int(x[0],16) in (0xa4a0,0xa4a1)]
        need(len(queuewrites)==2 and [(int(x[0],16),x[3],x[4]) for x in queuewrites]==[(0xa4a0,'00:B2E2','tick=1'),(0xa4a1,'00:B2EE','tick=1')],'native4A exact two-byte publication writer PCs')
        need({int(x[0],16):int(x[2],16) for x in queuewrites}=={0xa4a0:1,0xa4a1:0 if side=='candidate' else 0xf1},'native4A queue data')
        need(rr['observed_min_sp']==rr['stack_write_min']==0x1eb5,'observed same composed minimum for saved pair')
        need(len(sw)==rr['stack_writes'] and min(int(x[0],16) for x in sw)==rr['stack_write_min'] and max(int(x[0],16) for x in sw)==rr['stack_write_max'],'complete bounded stack-write ledger')
        allowedlocal={BASE+2,BASE+3,BASE+16,BASE+17,BASE+18}
        writers={f"21:{(m['scene_labels'][k]+2)&65535:04X}" for k in ('update_write','R_decrement_write','empty_phase_write')}
        initwriters={f"21:{(m['scene_labels']['entry'+str(c)]+5+3*i)&65535:04X}" for c in (1,2) for i in range(20)}
        localwrites=[x for x in sw if BASE<=int(x[0],16)<BASE+40]
        need(len(localwrites)==80+112+108+1,'exact two frame initializations plus56counts54decrements1phase')
        need(sum(x[2] in initwriters for x in localwrites)==80 and all(x[2] in initwriters or (int(x[0],16) in allowedlocal and x[2] in writers) for x in localwrites),'all local byte-writer provenance')
        last[side]={int(x[0],16):dict(before=x[1],value=x[2],next_pc=x[3],context=x[4:]) for x in aw+native}
        last[side].update({int(x[0],16):dict(value=x[1],next_pc=x[2],sp=x[3]) for x in sw})
        # VM pointer writers are logged in the same instruction-observation trace.
        for line in rows(t,'SOURCE_WRITE'):
            parts=line.split('\t');addr=int(parts[1],16);v=parts[2].split('->');ff=fields(line)
            last[side][addr]=dict(before=v[0],value=v[1],next_pc=ff['pc'],context=['pump='+ff['pump']])
        results[side]=rr
    need(entry_cpus['candidate']==entry_cpus['control'] and entries['candidate']==entries['control'],'pair starts from identical naturally reached CPU and WRAM')
    pair_rom=diff(roms['candidate'][0],roms['control'][0]);need(pair_rom<=set(range(0x7fdc,0x7fe0))|set(range(0x1142ae,0x1142c6))|set(range(0x10ea00,0x10ea00+roms['candidate'][1]['scene_bytes'])),'pair ROM differences limited to publication/controller side and checksum')
    ds=diff(finals['candidate'],finals['control'])
    need(ds=={0x116f,0x1448,0x1467,0x1490,0x1491,0xa4a1,0x1aa2,0x1aa3,0x1aa6,0x1aa7,0x1aaa,0x1aab,0x1aae,0x1aaf,0x1eeb,0x1ed6},'exact16 fullWRAM pair differences')
    categories={'native_definition':{0x1448,0x1467,0x1490,0x1491},'native_cursor':{0x116f},'native_queue':{0xa4a1},'native_render_OAM':set(range(0x1a00,0x1c20)),'restored_ordinary_scratch':set(range(0x1800,0x1900)),'disposed_local_phase':{BASE+18},'dead_call_stack':set(range(0x1ea2,0x1f0e))-{BASE+18}}
    need(ds<=set().union(*categories.values()),'all full-WRAM pair differences have bounded expected categories')
    need({0x1448,0x1467,0x1490,0x1491,0x116f,0xa4a1,BASE+18}<=ds,'required one-wake pair changes present')
    attribution=[];counts={}
    for cat,addrs in categories.items():
        selected=ds & addrs;counts[cat]=len(selected)
        for addr in sorted(selected):
            item=dict(category=cat,address=f'{addr:05X}')
            for side in roms:
                val=finals[side][addr];wr=last[side].get(addr)
                need(wr is not None or val==entries[side][addr],'pair last-writer or unchanged-entry attribution')
                need(wr is None or int(wr['value'],16)==val,'pair last-writer exact final value')
                item[side]=dict(value=f'{val:02X}',last_writer=wr or 'unchanged entry value')
            attribution.append(item)
    need(sum(counts.values())==len(ds),'difference categories are disjoint')
    images={s:sha((w/('pair_'+s)/'final.png').read_bytes()) for s in roms}
    need(images['candidate']!=images['control'],'actual first standing image differs from inactive control')
    failed=w.parent/'failed_attempts/candidate_observer_pc_typo'
    report=read(failed/'FAIL.json')
    need(report['exit_code']==124 and report['incorrect_expected_next_pc']=='01:C3D2' and report['correct_next_pc']=='01:C3D3','preserved noncanonical failure report')
    for name,record in report['artifacts'].items():
        need(sha((failed/name).read_bytes())==record['sha256'],'preserved failed-attempt artifact hash')
    need((failed/'probe.sfc').read_bytes()==roms['candidate'][0],'failed attempt did not use a different ROM')
    old=(failed/'observer.lua').read_text();current=Path(__file__).with_name('active.lua').read_text()
    need(old.count('0xc3d2')==1 and old.replace('0xc3d2','0xc3d3')==current,'retry changed only observer nextPC typo')
    historical_failure={'canonical':False,'counts_toward_clean_four_processes':False,'status':report['status'],'exit_code':124,'last_completed_update':1,'partial_update':2,'incorrect_observer_next_PC':'01:C3D2','correct_original_store_next_PC':'01:C3D3','same_ROM_verified':True,'only_observer_typo_correction_verified':True,'report_sha256':sha((failed/'FAIL.json').read_bytes()),'description':'Report-only preserved failed attempt: cursor-write callback guard used C3D2; attempted save in a write callback failed and runner timed out124. The canonical retry loads its own clean guard entry, not a partial failed state.'}
    result={'status':'BOUNDED_FIRST_WAKE_E6_EMPTY_PAIR_VERIFIED','input_sha256':{'stable':STABLE,'original':ORIGINAL,'wsc':sha(wsc)},'probe_sha256':{s:sha(b) for s,(b,m) in roms.items()},'source_spans':source_spans,'pair_ROM_changed_offsets':[f'{v:06X}' for v in sorted(pair_rom)],'runtime':results,'native_publication':publications,'per_update_timer':timers,'sweeps':sweeps,'ABI':abi,'background':background,'NMI_ledger':nmis,'DMA_ledger':dmas,'pair_WRAM_difference':dict(bytes=len(ds),categories=counts,attribution=attribution),'offline_semantics':semantic_check(roms,entries['candidate']),'stack':{'idle_SP':'1ED8','helper_frame_bytes':40,'selected_snapshot_bytes':21,'conditional_selected_plus_one_NMI':44,'conditional_quiet_plus_one_NMI':54,'conditional_floor':'1EA2','native_VM_fragment_baseline_SP':'1F0D','native_VM_fragment_peak_without_NMI':7,'native_VM_fragment_peak_with_one_NMI':25,'native_VM_fragment_conditional_floor':'1EF4','native_VM_fragment_serial_after_first_frame_disposed':True,'observed_minimum_SP':{s:f"{results[s]['observed_min_sp']:04X}" for s in roms},'global_reservation_claim':False},'pixels':{'final_sha256':images,'candidate_control_identical':False,'visually_inspected_by_this_checker':False,'rendered_frame_equivalence_claim':False},'source_contract_sha256':sha(a.source.read_bytes()),'design_contract_sha256':sha(a.design.read_bytes()),'limits':['Exactly one in-place WSC0A-to10 replacement represented by native0A; five other sleepers remain original.','Exactly56 eligible shared updates, not measured WSC/SFC seconds or rendered-frame equivalence.','Private held00 count1/cursor1 is a virtual-empty predicate; native queue count does not become0.','R0 at55 does not complete; separate positive empty recognition occurs at56.','No next publication sentinel,041F,wake text,route,exit,B8completion,Unit10,stable adoption or fullUnit9 completion.','Offline busy/corruption tests do not prove runtime busy/interruption timing.','Saved states and screenshots add no emulated execution.','Image hashes prove different outputs; human visual review of one standing/five sleeping remains separate.'],'artifacts':artifacts,'preserved_noncanonical_failure':historical_failure}
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(result['status'])

if __name__=='__main__':
    main()
