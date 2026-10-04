#!/usr/bin/env python3
"""Strict read-only evidence checker for ONE fresh six-wake candidate/control pair.

Never starts an emulator, edits a ROM, or accepts cap/exhaustion as success. Raw
ledgers remain private; published output contains counts, hashes and boundaries.
Every check uses explicit exceptions, so python -O has identical semantics.
"""
import argparse
import collections
import csv
import hashlib
import json
import struct
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DESIGN_SHA = '203ae2a107277a6f7faba14488cab909df5a46372ff5b04379bf8cf29845a509'
SIDES = ('candidate', 'control')
ORDER = (10, 9, 12, 8, 11, 7)
BASE = 0x1ed9
SCRATCH = {0x1800+i for i in (0x7e,0x90,0x92,0x98,0x9c,0x9d,0xaa,0xac,0xca,0xce,0xcf)}
PENDING = {0x18f0,0x18f1,0x18f6,0x18f7,0x180a,0x180b,0x15f9,0x15fd,0x11ad,0x1832}
CUT = [0x6000+0x80*y+0x67 for y in range(0x48,0x68)]
QUIET = {0x1600,0x1620,0x16bd,0x19a0,0x1686}
PROTECTED = PENDING | set(range(0x1000,0x1100)) | set(range(0x1ff00,0x1ff42)) | set(range(0x1883,0x1888)) | set(range(0xa300,0xa310)) | set(CUT) | {0x18e4,0x18e5}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    return json.loads(path.read_text())

def hx(value):
    return int(str(value).replace(':',''),16)

def word(data, offset):
    return int.from_bytes(data[offset:offset+2],'little')

def fields(line):
    return dict(x.split('=',1) for x in line.split('\t') if '=' in x)

def rows(text, tag):
    return [fields(x)|{'_line':x} for x in text.splitlines() if x.startswith(tag+'\t')]

def diff(a,b):
    need(len(a)==len(b),'equal byte-image lengths')
    return {i for i,(x,y) in enumerate(zip(a,b)) if x!=y}

def cpu(row):
    z=dict(row);z['ps']=z.get('ps',z.get('p'));z['dbr']=z.get('dbr',z.get('db'))
    names=('a','x','y','ps','d','dbr','sp')
    need(all(z.get(k) is not None for k in names),'complete native caller/sweep CPU image')
    return {k:hx(z[k]) for k in names}

def cleanrow(row):
    return {k:v for k,v in row.items() if not k.startswith('_')}

def actor_record(data,actor):
    return dict(xy=data[0x1127+2*actor:0x1129+2*actor].hex().upper(),
                cursor=data[0x1165+actor], settings=data[0x143e+actor], kind=data[0x145d+actor],
                event=word(data,0x147c+2*actor), motion=data[0x1400+actor],
                vertical=word(data,0x14ba+2*actor),horizontal=word(data,0x14f8+2*actor),
                queue=data[0xa400+16*actor:0xa410+16*actor].hex().upper())

def expected_frame(side, stage, mode, count=None):
    """Independent immutable template and complete post-controller frame oracle."""
    before=56*(stage-1)+mode
    count=before if count is None else count
    current=ORDER[stage-1]
    past=set(ORDER[:stage-1])
    out=bytearray(bytes.fromhex('A55A')+count.to_bytes(2,'little'))
    for actor in range(7,13):
        R=0; phase=0x80
        if actor in past:
            phase=2 if side=='candidate' else 0x42
        if actor==current:
            if mode==0:
                phase=0x81
            else:
                R=max(56*stage-1-count,0)
                phase=(2 if side=='candidate' else 0x42) if count==56*stage else (1 if side=='candidate' else 0x41)
        out+=R.to_bytes(2,'little')+bytes([phase,0xc7])
    out+=bytes.fromhex('963CC3695AA5699642BD18E7')
    need(len(out)==40,'independent frame length')
    return bytes(out)

def row_for_tick(tick):
    stage=(tick-1)//56+1
    return stage,0 if tick==56*(stage-1)+1 else 1

def expected_hardware(entry, side, tick, *, publication_done=False):
    awake=set(ORDER[:(tick-1)//56])
    if publication_done or tick%56!=1:
        awake.add(ORDER[(tick-1)//56])
    answer={}
    for actor in range(7,13):
        z=actor_record(entry,actor)
        if side=='candidate' and actor in awake:
            z.update(settings=8,kind=10,event=255,cursor=0 if publication_done and actor==ORDER[(tick-1)//56] else 1,
                     queue='0100'+z['queue'][4:])
        answer[actor]=z
    return answer

def check_hardware(data, entry, side, tick, publication_done=False, cursor_pending=False):
    for actor,want in expected_hardware(entry,side,tick,publication_done=publication_done).items():
        got=actor_record(data,actor)
        if cursor_pending and side=='candidate' and actor==ORDER[(tick-1)//56]:
            want['cursor']=got['cursor'];need(got['cursor'] in (0,1),'bounded native cursor before first supplemental sweep')
        need(got==want,f'all-six full hardware predicate {side} update{tick} actor{actor:02X}: {got} != {want}')

def source_checks(stable,original,wsc,source,design,background,roms,design_path,background_path):
    need(sha(design_path.read_bytes())==DESIGN_SHA,'pinned six-wake design')
    ids=design['input_identities']
    need([sha(x) for x in (stable,original,wsc)]==[ids[k] for k in ('stable_sha256','original_sfc_sha256','original_wsc_sha256')],'three pinned input identities')
    need(source['design_contract_sha256']==DESIGN_SHA and source['background_contract_sha256']==sha(background_path.read_bytes()),'source contract design/cut pins')
    checked=[]
    for name,pin in source['tool_sha256'].items():need(sha(Path(__file__).with_name(name).read_bytes())==pin,'frozen emitted-code tool pin '+name)
    for q in source['source_spans']:
        lo,hi=hx(q['file_start']),hx(q['file_end_exclusive'])
        need(sha(stable[lo:hi])==q['sha256'],'stable source span '+q['name'])
        if q.get('original_equal',True):need(stable[lo:hi]==original[lo:hi],'original source span '+q['name'])
        for rom,_ in roms.values():need(rom[lo:hi]==stable[lo:hi],'preserved native source span '+q['name'])
        checked.append(q['name'])
    for q in source['wsc_source_spans']:
        need(sha(wsc[hx(q['file_start']):hx(q['file_end_exclusive'])])==q['sha256'],'WSC source span')
    for collection,buf in (('anchors',stable),('wsc_anchors',wsc)):
        for q in source[collection]:
            lo=hx(q['file_offset']);b=bytes.fromhex(q['bytes']);need(buf[lo:lo+len(b)]==b,'source anchor')
            if collection=='anchors':
                need(original[lo:lo+len(b)]==b,'original native anchor')
                for rom,_ in roms.values():need(rom[lo:lo+len(b)]==b,'preserved native anchor')
    for q in source['native_exact_writer_anchors']:
        off=hx(q['file_start']);op=bytes.fromhex(q['instruction'])
        need(original[off:off+len(op)]==stable[off:off+len(op)]==op,'exact native core-service writer instruction')
        for rom,_ in roms.values():need(rom[off:off+len(op)]==op,'preserved exact native core-service writer instruction')
    pt=background['lookup']['property_table'];p0=hx(pt['file_start'])
    need(sha(stable[p0:p0+pt['bytes']])==pt['sha256'] and stable[p0:p0+256]==original[p0:p0+256],'immutable property table')
    need(sha(wsc[0xa25ee:0xa264e])==design['wsc_clock']['six_pairs_sha256'],'all six exact official WSC pairs')
    need(sha(stable[0x114200:0x1142cf])==design['event_layout']['original_body_sha256'],'original event body')
    need(stable[0x1142cf:0x114400]==b'\xff'*(0x400-0x2cf),'entire newly occupied event tail and remaining slot are original FF')
    for side,(rom,m) in roms.items():
        reg=m['registrations'];need(len(reg)==12,'exactly twelve registrations; stop is unregistered')
        need(m['script_end']==0xc379 and m['pump_iterations']==336 and m['local_bytes']==40 and m['transient_sweep_stack_bytes']==21 and m['new_persistent_RAM']==0,'independent resource/layout contract')
        insert=b''
        for stage,q in enumerate(design['actors'],1):
            for mode in (0,1):
                k=2*(stage-1)+mode;r=reg[k]
                expect=dict(source=0xc2ac+28*(stage-1)+26*mode,continuation=0xc2ae+28*(stage-1)+26*mode,actor=ORDER[stage-1],mask=(hx(q['prior_mask']) if not mode else hx(q['awake_mask'])) if side=='candidate' else 0,mode=mode,before=56*(stage-1)+mode,last=56*(stage-1)+(56 if mode else 1),R_offset=5+4*(ORDER[stage-1]-7))
                need(all(r[n]==v for n,v in expect.items()),f'independent registration {side}/{k+1}')
                need(bytes.fromhex(r['frame_hex'])==expected_frame(side,stage,mode),'independent full40 template')
                need(r['frame_words']==[word(expected_frame(side,stage,mode),i) for i in range(0,40,2)],'full frame word order')
                table=native_offset(m['scene_labels']['registration_table'])+16*k
                serialized=struct.pack('<HHHHHBBBBH',r['source'],r['continuation'],r['frame_tail'],r['before'],r['last'],r['actor'],r['mask'],r['mode'],0,r['R_offset'])
                need(rom[table:table+16]==serialized,'actual immutable16-byte registration row with fullword R offset')
                foff=native_offset(0x210000+r['frame_offset'])
                need(rom[foff:foff+40]==expected_frame(side,stage,mode) and r['frame_tail']==r['frame_offset']+38,'actual immutable40-byte frame in ROM')
            fragment=bytes.fromhex(q[side+'_fragment']);need(len(fragment)==24,'24-byte native fragment')
            insert+=b'\x00\xff'+fragment+b'\x00\xff'
        insert+=b'\x00\xff'
        need(len(insert)==170 and rom[0x1142ac:0x114356]==insert,'six independent exact fragments and unregistered C354')
        need(rom[0x114200:0x1142ac]==stable[0x114200:0x1142ac] and rom[0x114356:0x114379]==stable[0x1142ac:0x1142cf],'original event prefix/tail preservation')
        need(rom[0x114379:0x114400]==stable[0x114379:0x114400] and rom[0x114400:0x114600]==stable[0x114400:0x114600],'slot bound/occupied return event unchanged')
        need(rom[0x2172:0x2176]==stable[0x2172:0x2176],'unchanged common hook')
        bridge=rom[0x10e100:0x10e400];inherited=rom[0x10e800:0x10e91b]
        expected_inherited=stable[0x10e100:0x10e21b].replace(bytes.fromhex('A9CF8D9F12A9C28DA012'),bytes.fromhex('A9798D9F12A9C38DA012')).replace(bytes.fromhex('AD9C12C9CDC2'),bytes.fromhex('AD9C12C977C3'))
        need(inherited==expected_inherited,'exact inherited handler only two independent operand substitutions')
        need(m['bridge_bytes']<0x300 and 0x10ea00+m['scene_bytes']<=0x10ff00,'bridge/helper/table disjoint fit')
        for lo,hi in ((0x10e800,0x10e91b),(0x10e980,0x10e9aa),(0x10ea00,0x10ea00+m['scene_bytes'])):
            need(stable[lo:hi]==b'\xff'*(hi-lo),'all helper/handler/thunk/table storage originally FF')
        need(bytes.fromhex('A9798D9F12A9C38DA012') in inherited and bytes.fromhex('AD9C12C977C3') in inherited,'both inherited operand high and low bytes updated independently')
        need(bytes.fromhex('5CA5A000')==rom[native_offset(m['bridge_labels']['resume_jump']):native_offset(m['bridge_labels']['resume_jump'])+4],'normal resume jump')
        need(m['scene_bytes']<0x1500,'emitted helper/table placement bound')
        need(rom[0x10e980:0x10e9aa]==roms['candidate'][0][0x10e980:0x10e9aa],'shared immutable native thunks')
    return dict(native_spans=len(checked),WSC_spans=len(source['wsc_source_spans']),property_table_sha256=pt['sha256'],event_bytes=377,end='C379',final_exit='C377',registrations=12)


def load_writes(path):
    with path.open(newline='') as f:
        reader=csv.DictReader(f,delimiter='\t')
        need(reader.fieldnames==['seq','address','before','value','nextpc','tick','call','owner','actor'],'complete ordered whole-WRAM write schema')
        for seq,z in enumerate(reader,1):
            q={k:int(z[k]) for k in ('seq','tick','call')}
            q.update({k:hx(z[k]) for k in ('address','before','value','nextpc','actor')});q['owner']=z['owner']
            need(q['seq']==seq and 0<=q['address']<0x20000,'continuous complete WRAM ledger sequence')
            yield q


def native_offset(pc):
    bank,low=pc>>16,pc&65535
    return bank*0x8000+(low&0x7fff) if low>=0x8000 else None


def source_writer(q,m,source,side,live_frame=False):
    """Address-class and exact publication/controller writer enforcement."""
    a,pc,tick,call=q['address'],q['nextpc'],q['tick'],q['call']
    current=ORDER[(call-1)//2] if 1<=call<=12 else None
    if a in PROTECTED or a in QUIET or a==0x18020:
        need(q['before']==q['value'],'no transient protected/cut/hero/E4 write')
        return 'immutable_same_value'
    if BASE<=a<BASE+40 and (live_frame or pc==m['scene_labels']['template_load']+5):
        need(call in range(1,13),'allocated frame has actual helper call')
        reg=m['registrations'][call-1];labels=m['scene_labels'];offset=a-BASE
        if pc==labels['template_load']+5:
            need(q['value']==bytes.fromhex(reg['frame_hex'])[offset] and tick==reg['before'],'actual template push value and lifetime')
            return 'private_frame_initialization'
        if pc==labels['update_write']+2:
            need(offset in (2,3) and q['value']==((tick+1)>>(8*(offset-2)))&255,'exact local globalcount writer')
            return 'private_local_count'
        roff=reg['R_offset']-1
        if pc==labels['R_decrement_write']+4:
            need(offset in (roff,roff+1) and reg['mode']==1 and reg['before']<tick<reg['last'],'exact dynamic R writer route/window')
            need(q['value']==(max(reg['last']-1-tick,0)>>(8*(offset-roff)))&255,'exact dynamic R decrement byte')
            return 'private_local_R'
        need(pc==labels['empty_phase_write']+4 and offset==roff+2 and reg['mode']==1 and tick==reg['last'] and q['value']==(2 if side=='candidate' else 0x42),'exact dynamic positive phase writer route')
        return 'private_local_phase'
    if 0x1e00<=a<0x2000:
        need(0x1ea2<=a<=0x1f0d,'conditional stack write bounds')
        return 'stack'
    for actor in range(7,13):
        if a in (0x1127+2*actor,0x1128+2*actor,0x1400+actor,0x14ba+2*actor,0x14bb+2*actor,0x14f8+2*actor,0x14f9+2*actor):
            need(q['before']==q['value'],'owned coordinates/motion cannot transiently change');return 'owned_immutable'
        if a in (0x1165+actor,0x143e+actor,0x145d+actor,0x147c+2*actor,0x147d+2*actor):
            if pc==0x00af78:
                need(actor==current and call%2==1 and tick==56*((call-1)//2)+1,'exact native47 stage window')
                return 'native_definition' if a!=0x1165+actor else 'native_cursor'
            need(a==0x1165+actor and side=='candidate' and pc==0x01c3d3 and q['before']==0 and q['value']==1 and tick==56*ORDER.index(actor)+2,'exact native00 initialization source-class')
            return 'native_cursor'
        if 0xa400+16*actor<=a<0xa410+16*actor:
            need(actor==current and call%2==1 and tick==56*((call-1)//2)+1 and (a,pc) in ((0xa400+16*actor,0x00b2e2),(0xa401+16*actor,0x00b2ee)),'native4A exact full-queue writer class')
            return 'native_queue'
    for actor in range(13,19):
        if a in (0x1127+2*actor,0x1128+2*actor):
            need(pc in (0x01cb5b,0x01cb9b,0x01cbe6,0x01cc22) and q['owner']=='ordinary','nativeF4-only coordinate writer')
            need(abs(q['value']-q['before'])<=1,'nativeF4 unit step');return 'background_coordinate'
    if 0x129b<=a<=0x12a0:
        need(a in (0x129c,0x129d),'VM slot/bank/end immutable during window')
        allowed={0x00a3d9,m['bridge_labels']['return_lookup_found']+7}
        # Actual bridge store instruction is verified against emitted bytes by caller.
        if pc>>16==0x21:
            need(pc in allowed,'exact emitted bridge source-store endpoint')
            need(call in range(1,13) and tick==m['registrations'][call-1]['last'],'VM source write only after positive helper return')
            return 'native_VM_source'
        need(pc in allowed and call%2==1 and tick==m['registrations'][call-1]['last'],'native fragment pointer increment source')
        return 'native_VM_source'
    for anchor in source['native_exact_writer_anchors']:
        if pc==hx(anchor['next_pc']) and a in {hx(v) for v in anchor['addresses']}:
            return anchor['source_class']
    if 0x1800<=a<=0x18ff:
        if pc>>16==0x21:
            need(a in SCRATCH and pc in {m['scene_labels']['sweep_services_done']+3*i for i in range(1,12)},'exact emitted private selected restoration only eleven scratch bytes');return 'restored_ordinary_scratch'
        category='native_scratch'
    elif 0x1a00<=a<0x1c20:
        need(pc>>16==1 and 0xd2dc<=(pc&65535)<=0xe414,'native OAM writer source-class');category='native_render_OAM'
    elif 0xb580<=a<0xb5c0 or 0xb780<=a<0xb7c0 or 0xfe00<=a<0xfe04 or a==0xff01:
        need(pc>>16==1 and 0xf425<=(pc&65535)<=0xf5f6,'native effect61 writer source-class');category='native_effect61'
    else:
        category='other_preserved_native'
    off=native_offset(pc)
    need(off is not None and any(hx(z['file_start'])<=off<=hx(z['file_end_exclusive']) for z in source['source_spans']),f'unclassified native writer {a:05X} <- {pc:06X}')
    return category


def replay_wram(directory,text,entry,m,source,side):
    snapshots=rows(text,'SNAPSHOT');need(snapshots and snapshots[0]['name']=='entry','explicit entry write ordinal')
    local_starts=rows(text,'LOCALS');local_ends=rows(text,'LOCALS_CLOSED')
    need(len(local_starts)==len(local_ends)==12,'twelve actual allocated-frame lifetimes')
    lifetimes=[(int(x['writes']),int(y['writes'])) for x,y in zip(local_starts,local_ends)]
    need(all(a<=b for a,b in lifetimes) and all(lifetimes[i][1]<lifetimes[i+1][0] for i in range(11)),'separate frame lifetimes including partial template loading')
    ordered=collections.defaultdict(list)
    for z in snapshots:ordered[int(z['writes'])].append(z['name'])
    current=bytearray(entry);last={};saved={};counts=collections.Counter();stage_changes={};sweep_images={}
    checkpoints=collections.defaultdict(list)
    for tag in ('CALLER','RETURN_CPU','LOCALS','SWEEP_BEFORE','SWEEP_RESTORED'):
        for i,z in enumerate(rows(text,tag),1):
            checkpoints[int(z['writes'])].append((tag,i,z))
    def boundary(seq):
        for tag,i,z in checkpoints.get(seq,[]):
            if 'live' in z:
                need(current[hx(z['sp'])+1:0x2000].hex().upper()==z['live'],'wholeWRAM ledger verifies '+tag+' actual live stack')
            if tag=='LOCALS':
                need(current[BASE:BASE+40].hex().upper()==z['frame'],'wholeWRAM ledger verifies full template frame')
            elif tag.startswith('SWEEP_'):
                need(bytes(current[a] for a in sorted(SCRATCH)).hex().upper()==z['scratch'],'wholeWRAM ledger verifies all scratch log bytes')
                need(current[BASE:BASE+40].hex().upper()==z['locals'],'wholeWRAM ledger verifies all40 sweep local bytes')
                check_hardware(current,entry,side,i,cursor_pending=(tag=='SWEEP_BEFORE' and i%56==2))
                if tag=='SWEEP_BEFORE':sweep_images[i]=bytes(current)
                else:
                    delta=diff(sweep_images.pop(i),current)-set(range(0x1e00,0x2000))
                    want={0x1165+ORDER[(i-1)//56]} if side=='candidate' and i%56==2 else set()
                    need(delta==want,'full-WRAM exact supplemental native footprint')
        for name in ordered.get(seq,[]):
            p=directory/(name+'.ram')
            need(p.is_file(),'each declared RAM snapshot exists')
            need(bytes(current)==p.read_bytes(),'whole WRAM ledger reproduces snapshot '+name)
            for suffix in ('.mss','.png'):need((directory/(name+suffix)).is_file() and (directory/(name+suffix)).stat().st_size>0,'boundary state/image exists without extra execution')
            if name=='entry' or name=='final' or name.startswith('stage_') or name.startswith('publication_') or name.startswith('first_service_') or name.startswith('exhausted_'):
                saved[name]=(bytes(current),dict(last))
                delta=diff(entry,current);groups=collections.Counter();detail=[]
                for address in sorted(delta):
                    wr=last.get(address);need(wr is not None and wr['value']==current[address],'every entry-to-boundary difference has actual lastwriter')
                    groups[wr['category']]+=1;detail.append([address,current[address],wr['seq'],wr['nextpc'],wr['category']])
                stage_changes[name]=dict(changed_bytes=len(delta),source_classes=dict(sorted(groups.items())),lastwriter_attribution_sha256=sha(json.dumps(detail,separators=(',',':')).encode()),unclassified_bytes=0)
    boundary(0);total=0
    for q in load_writes(directory/'all_writes.tsv'):
        total=q['seq'];a=q['address'];need(current[a]==q['before'],f'wholeWRAM write-before chain at{total}/{a:05X}')
        category=source_writer(q,m,source,side,any(lo<total<=hi for lo,hi in lifetimes));counts[category]+=1
        current[a]=q['value'];last[a]=q|{'category':category};boundary(total)
    need(all(n<=total for n in ordered) and all(n<=total for n in checkpoints) and not sweep_images,'all snapshot/checkpoint ordinals covered')
    need(counts['private_frame_initialization']==480 and counts['private_local_count']==672 and counts['private_local_R']==648 and counts['private_local_phase']==6,'exact12 frame initializations336 counts324 R decrements6 empty phases')
    need(bytes(current)==(directory/'final.ram').read_bytes(),'full final WRAM exactly reproduced by entire write ledger')
    need(all(k in saved for k in ['entry','final']+[f'{prefix}_{s}' for s in range(1,7) for prefix in ('stage','publication_before','publication_after','first_service','exhausted')]),'all stage/publication/first-service/exhaustion snapshots')
    return saved,dict(total_writes=total,source_classes=dict(sorted(counts.items())),entry_to_boundary_changed_bytes=stage_changes,unclassified_writes=0)


def timing_checks(text,side,m,entry):
    before,after=rows(text,'TIMER_BEFORE'),rows(text,'TIMER_AFTER')
    need(len(before)==len(after)==336,'exact 336 controller opportunities')
    boundary=[]
    for tick,(x,y) in enumerate(zip(before,after),1):
        stage,mode=row_for_tick(tick);call=2*stage-1+mode;r=m['registrations'][call-1]
        Roff=4+4*(ORDER[stage-1]-7);post=expected_frame(side,stage,mode,tick)
        expected_before_R=0 if not mode else 56*stage-tick
        expected_before_phase=0x81 if not mode else 1 if side=='candidate' else 0x41
        pre=bytearray(post);pre[Roff:Roff+2]=expected_before_R.to_bytes(2,'little');pre[Roff+2]=expected_before_phase
        need(bytes.fromhex(x['locals'])==bytes(pre) and bytes.fromhex(y['locals'])==post and hx(x['R_address'])==hx(y['R_address'])==BASE+Roff,'complete per-update frame and dynamic actor-local address')
        for z in (x,y):need(int(z['update'])==tick and int(z['call'])==call and int(z['stage'])==stage and hx(z['source'])==r['source'],'exact stage source/count routing')
        need(int(x['R'])==expected_before_R and int(x['phase'])==expected_before_phase,'pre-controller E6 state')
        need(int(y['R'])==word(post,Roff) and int(y['phase'])==post[Roff+2],'post-controller R54 decrement and separate empty recognition')
        need(y['xy']==actor_record(entry,ORDER[stage-1])['xy'] and y['motion']=='00/0000/0000','controller exact owned coordinates/zero motion')
        need(y['queue'].startswith('0100' if side=='candidate' and mode else '01F1'),'controller native queue predicate')
        if tick%56 in (0,1,2,55):boundary.append(cleanrow(y))
    se,sr=rows(text,'SELECTED_ENTRY'),rows(text,'SELECTED_RETURN');need(len(se)==len(sr)==3360,'complete3360 selected interior entries/returns')
    visits={f'{a:02X}':[] for a in range(13,19)};initialized=[]
    for idx,(x,y) in enumerate(zip(se,sr)):
        tick,j=idx//10+1,idx%10;owner='ordinary' if j<4 else 'owned';actor=(2+4*(tick-1)+j)%31 if j<4 else j+3
        need((int(x['tick']),x['owner'],hx(x['actor']))==(tick,owner,actor),'ordinary modulo31 and owned07..0C exact interleaved order')
        need(all(x[k]==y[k] for k in ('tick','owner','actor')),'selected native return pairing')
        if owner=='ordinary' and actor>=13 and actor<=18:visits[f'{actor:02X}'].append(tick)
        if 7<=actor<=12:
            need(all(x[k]==y[k] for k in ('xy','motion','queue')),'selected owned full queue/motion preservation')
            first=56*ORDER.index(actor)+2
            if side=='candidate' and tick==first and owner=='owned':
                need(x['cursor']=='00' and y['cursor']=='01','first native00 initialization occurs once in selected sweep');initialized.append(actor)
            else:need(x['cursor']==y['cursor'],'no other owned native cursor change')
    need(all(len(v)==43 for v in visits.values()),'all six backgrounds exactly43 ordinary visits')
    need(initialized==list(ORDER) if side=='candidate' else not initialized,'six ordered actual cursor initializations')
    return dict(updates=336,E6_per_stage=54,positive_empty_updates=list(range(56,337,56)),boundary_rows=boundary,ordinary_calls=1344,owned_calls=2016,native_interior_entries=3360,background_visits={k:dict(count=len(v),first=v[0],last=v[-1],schedule_sha256=sha(json.dumps(v).encode())) for k,v in visits.items()})


def abi_checks(text,side,m):
    callers,returns=rows(text,'CALLER'),rows(text,'RETURN_CPU')
    pos,closed,nrtn=rows(text,'POSITIVE_FINAL'),rows(text,'LOCALS_CLOSED'),rows(text,'NORMAL_RETURN')
    need(all(len(v)==12 for v in (callers,returns,pos,closed,nrtn,rows(text,'LOCALS'))),'twelve actual independent helper lifetimes')
    bridge,helper=rows(text,'BRIDGE_ROW'),rows(text,'HELPER_ENTRY')
    need(len(bridge)==len(helper)==12,'all twelve actual source-to-ROM-template bridge routes')
    result=[]
    for i,(c,r,p,z,n,loc) in enumerate(zip(callers,returns,pos,closed,nrtn,rows(text,'LOCALS')),1):
        reg=m['registrations'][i-1];stage=(i+1)//2;mode=(i-1)%2
        need(int(c['call'])==int(r['call'])==int(p['call'])==int(z['call'])==int(n['call'])==i,'ordered12 helper entry/return pairing')
        br,he=bridge[i-1],helper[i-1]
        need(int(br['call'])==int(he['call'])==i and hx(br['source'])==hx(he['source'])==reg['source'],'runtime source/row/helper sequence')
        need(hx(br['x'])==(i-1)*16 and hx(br['sp'])==hx(c['sp'])-7 and hx(br['ps'])&0x30==0,'actual16bit registration row index and bridge stack')
        need(hx(he['x'])==hx(he['frame_tail'])==reg['frame_tail'] and hx(he['sp'])==hx(c['sp'])-10 and hx(he['ps'])&0x30==0,'actual16bit ROM template-tail argument and single JSL')
        need(cpu(c)==cpu(r) and r.get('emulation')=='false','every actual caller full10 CPU-byte restoration')
        need(c['live']==r['live'],'every actual caller entire live-stack restoration')
        need(int(p['update'])==int(n['pump'])==reg['last'] and hx(n['source'])==reg['continuation'],'positive exact continuation and no extra pump')
        need(hx(n['cursor'])==(2+4*reg['last'])%31,'ordinary cursor continuity across every frame')
        need(hx(loc['base'])==BASE and bytes.fromhex(loc['frame'])==expected_frame(side,stage,mode),'fresh ROM-indexed full40 frame loading')
        result.append(dict(call=i,stage=stage,mode=mode,update=reg['last'],source=f"{reg['source']:04X}",continuation=f"{reg['continuation']:04X}",full_CPU_and_live_stack_restored=True))
    sb,sa,ss=rows(text,'SWEEP_BEFORE'),rows(text,'SWEEP_RESTORED'),rows(text,'SWEEP_SAVED')
    cb,ca=rows(text,'SWEEP_CPU_BEFORE'),rows(text,'SWEEP_CPU_AFTER')
    need(all(len(v)==336 for v in (sb,sa,ss,cb,ca)),'336 complete selected snapshot records')
    for tick,(b,a,s,breg,areg) in enumerate(zip(sb,sa,ss,cb,ca),1):
        stage,mode=row_for_tick(tick);frame=expected_frame(side,stage,mode,tick).hex().upper()
        need(cpu(breg)==cpu(areg) and breg.get('emulation')==areg.get('emulation')=='false','all ten selected CPU bytes restored')
        need(b['scratch']==a['scratch'] and len(b['scratch'])==22,'all eleven scratch bytes restored')
        need(b['locals']==a['locals']==frame,'all40 local bytes/canaries preserved by each selected sweep')
        need(b['live']==a['live'],'complete above-idle selected live stack preserved')
        need(hx(b['sp'])==hx(a['sp'])==BASE-1 and hx(s['sp'])==BASE-22,'exact21-byte transient snapshot')
    need(not rows(text,'NEXT_FETCH') and not rows(text,'BUSY') and not rows(text,'FAILURE_PENDING') and not rows(text,'FAIL'),'no failure/busy/next fetch accepted')
    end=rows(text,'END');need(len(end)==1 and hx(end[0]['pc'])==m['bridge_labels']['resume_jump'] and end[0]['pumps']=='336','actual final PC before normal JML and before next opcode fetch')
    return dict(helper_frames=12,callers=result,selected_snapshots=336,snapshot_bytes=21,stop='Restored sixth wait caller at emitted resume_jump before JML00:A0A5; C354 is unfetched and unregistered.')


def interrupt_checks(text,observer):
    need('for bank=0,0xbf do if bank<=0x3f or bank>=0x80 then' in observer and 'local address=bank*0x10000+0x4200' in observer,'all128 CPU-visible NMITIMEN mirror registrations')
    mirrors=rows(text,'NMITIMEN_MIRRORS');need(len(mirrors)==1 and int(mirrors[0]['count'])==128,'explicit successful all1284200 registration')
    need(not rows(text,'NMITIMEN_WRITE'),'no NMITIMEN write during active bound')
    irq=rows(text,'IRQ_STATE');need(len(irq)>=336*7+12,'fresh actual hardware IRQ samples')
    need(all('enableHorizontalIrq=false' in z['_line'] and 'enableVerticalIrq=false' in z['_line'] and z.get('irqSource')=='0' for z in irq),'hardware IRQ disabled/no pending source')
    ne,nr,na=rows(text,'NMI_ENTRY'),rows(text,'NMI_RTI'),rows(text,'NMI_AFTER_RTI');need(len(ne)==len(nr)==len(na)==336,'336 NMI entries/RTI/actual returns')
    for i,(e,r,a) in enumerate(zip(ne,nr,na),1):
        need(int(e['seq'])==int(r['seq'])==int(a['seq'])==i,'NMI sequence')
        need(int(e['master'])<int(r['master'])<int(a['master']) and int(a['master'])-int(e['master'])==int(a['duration']),'actual NMI clocks')
        need(hx(a['pc'])==hx(r['target']),'actual RTI target reached')
        if i<336:need(int(a['master'])<int(ne[i]['master']),'NMI nonnested nonoverlap')
    for tag in ('NMI_PENDING_AT_RTI','NMI_PENDING_AFTER_RTI'):
        rr=rows(text,tag);need(len(rr)==336 and all(z['needNmi']=='false' and z['irqSource']=='0' for z in rr),'no pending interrupt at actual return')
    dma=[z for z in rows(text,'DMA_CHANNEL') if '\tSTART_' in z['_line']]
    counts=collections.Counter((int(z['channel']),int(z['bytes'])) for z in dma)
    need(counts=={(6,544):336,(4,64):42,(5,64):42},'full channel6/channel4/channel5 DMA counts')
    need(all(z['source']=='00:1A00' and z['baddr']=='04' for z in dma if z['channel']=='6'),'native544byte OAM DMA source')
    assigned=[]
    for z in rows(text,'DMA_SNAPSHOT'):
        if '\tSTART_' not in z['_line']:continue
        clock=int(z['master']);matches=[i+1 for i,(e,a) in enumerate(zip(ne,na)) if int(e['master'])<clock<int(a['master'])]
        need(len(matches)==1 and z['nmi_depth']=='1','each DMA start belongs to exactly one actual NMI')
        assigned.append((matches[0],z['mask']))
    need(len(assigned)==420,'exact420 DMA starts')
    need([n for n,mask in assigned if mask=='40']==list(range(1,337)),'one OAM DMA every NMI')
    for mask in ('10','20'):need([n for n,m in assigned if m==mask]==list(range(8,337,8)),'effect DMA on following NMI')
    total=sum(int(z['bytes']) for z in dma);need(total==188160,'full DMA byte total')
    durations=[int(z['duration']) for z in na]
    return dict(NMI_entries=336,RTI_and_actual_returns=336,IRQ_samples=len(irq),all_NMITIMEN_mirrors=128,NMITIMEN_writes=0,DMA_starts=420,DMA_bytes=total,channel_counts={str(k):v for k,v in sorted(counts.items())},NMI_duration_master_clocks=dict(min=min(durations),max=max(durations)),first_return=cleanrow(na[0]),last_return=cleanrow(na[-1]))


def geometry_checks(text,entry,background):
    need(bytes(entry[a] for a in CUT).hex().upper()==background['cut']['bytes_ascending_y'],'entry exact32 actual bottom-plane cut bytes')
    for z in background['entry_fields']:
        off=hx(z['raw_wram_offset']);b=bytes.fromhex(z['bytes']);need(entry[off:off+len(b)]==b,'geometry entry field '+z['name'])
    guards=rows(text,'GEOMETRY_GUARDS');need(guards,'fresh continuous cut guard registration')
    need(all(z['cut']==background['cut']['bytes_ascending_y'] and z['hero']=='754A' and z['E4']=='000F' and hx(z['mask0D'])==0xff and z['properties']=='E000,E000,E000' for z in guards),'actual cut/property/hero/table-selector guards')
    geo=rows(text,'BACKGROUND_GEOMETRY');need(len(geo)==2016,'all336 renderer six-background geometry samples')
    for idx,z in enumerate(geo):
        need(int(z['pump'])==idx//6+1 and hx(z['actor'])==13+idx%6,'background sample schedule')
        need(hx(z['x'])<=0x66 and int(z['dx'])==0x75-hx(z['x'])>=15,'source-cut native offscreen invariant')
        if 'y' in z:need(0x48<=hx(z['y'])<=0x67,'source-cut native y interval')
    look=rows(text,'BACKGROUND_LOOKUP');need(look,'fresh native movement/lookup source-condition trace')
    for z in look:
        need(hx(z['d'])==0x1800 and hx(z['mask0D'])==0xff and z['high']=='00/00/00/00','native DP and all coordinate high bytes')
        need(hx(z['actor']) in range(13,19) and hx(z['command'])==0xf4,'F4-only reached native lookup')
        need(hx(z['E4'])==0x0f00,'native property selector stays0F00')
        if hx(z['pc']) in (0x01a20e,0x01a21e):
            need(hx(z['db'])==0x7e and hx(z['lookupX'])<=0x67 and 0x48<=hx(z['y'])<=0x67,'actual map lookup DB7E and source-bound target coordinates')
        if hx(z['pc'])==0x01a21e:
            need(hx(z['ptr'])==(((hx(z['y'])<<7)+hx(z['lookupX'])+hx(z['base81']))&65535),'actual native map pointer formula')
    actual=rows(text,'ACTUAL_COMMAND')
    need(all(z['command']=='F4' and hx(z['actor']) in range(13,19) for z in actual if '\t01C3FC\t' in z['_line']),'native dispatched background F4 only')
    trans=rows(text,'TRANSITIVE_BOUNDARY');need(all(z['_line'].split('\t')[1] in ('019531','21D000') for z in trans),'no visible/contact/event dispatch opened')
    quiet=rows(text,'QUIET_008003');need(len(quiet)==336 and all(z['_line'].endswith('00,00,00,00,00') for z in quiet),'all336 original quiet pump guards')
    effects=rows(text,'EF27_SELECTED');need(len(effects)==336 and [i+1 for i,z in enumerate(effects) if z['descriptor']=='61']==list(range(7,336,8)) and all(z['descriptor'] in ('00','61') for z in effects),'42 native61 effect updates')
    for tag in ('PENDING_WRITE','QUIET_WRITE','OPTIONAL_8020_WRITE','GFX_HEADER_WRITE','GEOMETRY_WRITE'):
        need(not rows(text,tag),'no transient guarded writes '+tag)
    return dict(cut_bytes=32,cut_sha256=background['cut']['sha256'],renderer_samples=2016,native_lookup_samples=len(look),minimum_observed_x_distance=min(int(z['dx']) for z in geo),effect61_updates=42,first_effect_update=7,last_effect_update=335)


def publication_checks(text,saved,entry,side,design):
    pub=rows(text,'NATIVE_PUBLICATION');stores=rows(text,'PUBLICATION_STORE');need(len(pub)==36 and len(stores)==30,'six4A/thirty47 exact publication count')
    answer=[]
    for stage,actor in enumerate(ORDER,1):
        tick=56*(stage-1)+1;src=0xc2ae+28*(stage-1)
        expect=[('4A',src,0x00b2ba)]+[('47',src+4+4*i,0x00af68) for i in range(5)]
        need([(z['op'],hx(z['source']),hx(z['pc'])) for z in pub[6*(stage-1):6*stage]]==expect,'independent six-fragment native operation order')
        need(all(int(z['pump'])==tick for z in pub[6*(stage-1):6*stage]),'no pump inside native publication')
        vals=[0,255,0,10,8] if side=='candidate' else [0,0xa8,2,0x68,0]
        addrs=[0x1165+actor,0x147c+2*actor,0x147d+2*actor,0x145d+actor,0x143e+actor]
        need([(hx(z['address']),hx(z['value']),hx(z['nextpc'])) for z in stores[5*(stage-1):5*stage]]==[(a,v,0x00af78) for a,v in zip(addrs,vals)],'native47 exact source class/settings last')
        b=saved[f'publication_before_{stage}'][0];a=saved[f'publication_after_{stage}'][0]
        need(word(b,0x129c)==src and word(a,0x129c)==src+24 and b[0x187e]==a[0x187e]==(2+4*tick)%31,'publication exact source and ordinary clock continuity')
        need(b[0x181d]==a[0x181d],'publication has no hidden effect pump')
        check_hardware(b,entry,side,tick);check_hardware(a,entry,side,tick,publication_done=True)
        check_hardware(saved[f'first_service_{stage}'][0],entry,side,tick+1)
        check_hardware(saved[f'exhausted_{stage}'][0],entry,side,tick+54)
        check_hardware(saved[f'stage_{stage}'][0],entry,side,56*stage)
        need(word(saved[f'stage_{stage}'][0],0x129c)==src+26,'positive wait continuation at every stage')
        answer.append(dict(stage=stage,actor=f'{actor:02X}',publication_update=tick,first_selected_service=tick+1,R_zero_still_busy=tick+54,positive_empty_return=tick+55,native4A=1,native47=5,all_six_records_verified=True))
    return answer


def pair_attribution(saved,entries):
    output=[]
    for name in ['entry']+[f'stage_{i}' for i in range(1,7)]+['final']:
        aa,bb=(saved[s][name][0] for s in SIDES);ds=diff(aa,bb);counts=collections.Counter();items=[]
        for a in sorted(ds):
            rec={'address':f'{a:05X}'};categories=[]
            for s,b in zip(SIDES,(aa,bb)):
                wr=saved[s][name][1].get(a)
                need(wr is not None or b[a]==entries[s][a],'difference last-writer or unchanged-entry attribution')
                need(wr is None or wr['value']==b[a],'last-writer exact boundary byte')
                if wr:categories.append(wr['category'])
                rec[s]=dict(value=f'{b[a]:02X}',last_writer='unchanged_entry' if wr is None else dict(seq=wr['seq'],nextpc=f"{wr['nextpc']:06X}",tick=wr['tick'],call=wr['call'],source_class=wr['category']))
            allowed={'native_definition','native_cursor','native_queue','native_render_OAM','native_scratch','restored_ordinary_scratch','private_frame_initialization','private_local_phase','stack'}
            need(set(categories)<=allowed,'pair residual confined to six-wake definition/cursor/queue/OAM/ordinaryscratch/disposedframe/stack source classes')
            cls=categories[0] if len(set(categories))==1 else '+'.join(sorted(set(categories)));counts[cls]+=1;items.append(rec)
        need(sum(counts.values())==len(ds),'disjoint complete wholeWRAM difference attribution')
        output.append(dict(boundary=name,different_bytes=len(ds),source_classes=dict(sorted(counts.items())),attribution=items))
    need(output[0]['different_bytes']==0,'identical naturally reached wholeWRAM entry')
    need(output[-1]['different_bytes']==output[-2]['different_bytes'],'final stop equals sixth positive return')
    return output


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ('stable','original','wsc','output'):p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--source',type=Path,default=ROOT/'source-contract.json')
    p.add_argument('--design',type=Path,default=ROOT/'design-contract.json')
    p.add_argument('--background',type=Path,default=ROOT/'background-contract.json')
    p.add_argument('--work',type=Path)
    p.add_argument('--source-only',action='store_true')
    a=p.parse_args()
    from fixture import build
    stable,original,wsc=(x.read_bytes() for x in (a.stable,a.original,a.wsc))
    source,design,background=(read(x) for x in (a.source,a.design,a.background))
    roms={s:build(stable,original,s) for s in SIDES}
    source_summary=source_checks(stable,original,wsc,source,design,background,roms,a.design,a.background)
    report=dict(checker_sha256=sha(Path(__file__).read_bytes()),status='SIX_WAKE_SOURCE_AND_REBUILD_VERIFIED_RUNTIME_NOT_CHECKED',source=source_summary,probe_sha256={s:sha(b) for s,(b,m) in roms.items()},design_sha256=DESIGN_SHA,source_contract_sha256=sha(a.source.read_bytes()))
    if a.source_only:
        a.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(report['status']);return
    need(a.work is not None,'--work is required for runtime evidence')
    from replay import PINS
    saved={};entries={};entrycpu={};runtime={};artifacts={}
    for side,(rom,m) in roms.items():
        g=a.work/f'guard_{side}';d=a.work/f'pair_{side}';gi=read(g/'identity.json');di=read(d/'identity.json')
        t=(d/'abi.tsv').read_text();observer=(d/'observer.lua').read_text()
        for label,path,ids,mode in ((f'guard_{side}',g,gi,'guard'),(f'pair_{side}',d,di,'active')):
            need(ids['exit_code']==0 and ids['diagnostic_count']==0 and (path/'runner.log').read_text()=='','four canonical clean zero-diagnostic processes')
            need((path/'probe.sfc').read_bytes()==rom and read(path/'build.json')==m,'independent exact build replay')
            need((path/'observer.lua').read_bytes()==Path(__file__).with_name(mode+'.lua').read_bytes(),'published observer exactly canonical runtime observer')
            for k,file in (('rom','probe.sfc'),('observer','observer.lua'),('job','job.lua')):need(ids[k]['sha256']==sha((path/file).read_bytes()),'saved runtime artifact identity')
            for k in ('core','runner'):need(ids[k]['sha256']==PINS[k],'pinned emulator runtime')
            if mode=='active' or 'capture_helper' in ids:
                helper=(path/'capture.lua').read_bytes()
                need(helper==Path(__file__).with_name('capture.lua').read_bytes() and sha(helper)==ids['capture_helper']['sha256']=='450203b2f6f381f417c9e7b92271465a4b3d4a4cd65ff29055d582fa8c4a6aa7','exact saved shared capture/terminal helper identity')
                need(set(re.findall(r'emu\.(\w+)\s*\(',helper.decode()))=={'read','takeScreenshot','createSavestate','stop'},'capture helper read-only game/CPU API surface')
                need(helper.decode().count('emu.createSavestate()')==1,'one savestate call per explicit capture')
            artifacts[label]={f.name:dict(bytes=f.stat().st_size,sha256=sha(f.read_bytes())) for f in sorted(path.iterdir()) if f.is_file()}
        need(read(g/'result.json')==dict(result='NATURAL_ACTIVE_ENTRY_OBSERVED_NO_PUMP',frame=985,scheduler=2,gfx_reload=1,native47=0,native4a=0),'natural independent Y/B native reload lineage')
        need(gi['state']['sha256']==PINS['state'] and gi['state_ram']['sha256']==PINS['state_ram'],'pinned approach state')
        setup=(g/'setup_writes.tsv').read_text().splitlines()[1:];need(len(setup)==130 and sum(x.split('\t')[1]!=x.split('\t')[2] for x in setup)==9,'declared natural approach setup only')
        need(di['state']['sha256']==sha((g/'entry.mss').read_bytes()) and di['state_ram']['sha256']==sha((g/'entry.ram').read_bytes()),'own-ROM fresh guard entry; no failed/cross-ROM substitution')
        need(di['setup_game_writes']==0 and 'emu.write' not in observer and 'emu.setState' not in observer,'active observer never mutates gameRAM or CPU')
        for ext in ('ram','mss','png'):
            need((d/('final.'+ext)).read_bytes()==(d/('stage_6.'+ext)).read_bytes(),'final aliases exactly reuse sixth positive-boundary capture')
        snaprows=rows(t,'SNAPSHOT');finalrows=[z for z in snaprows if z['name']=='final'];stage6rows=[z for z in snaprows if z['name']=='stage_6']
        need(len(finalrows)==len(stage6rows)==1 and finalrows[0]['writes']==stage6rows[0]['writes'],'no WRAM execution between stage6 and final alias')
        e=(d/'entry.ram').read_bytes();f=(d/'final.ram').read_bytes();need(len(e)==len(f)==0x20000 and e==(g/'entry.ram').read_bytes(),'full independent natural WRAM entry')
        entries[side]=e;entrycpu[side]=read(g/'entry_cpu.json')
        for actor in range(7,13):
            er=actor_record(e,actor);target=next(z for z in design['actors'] if hx(z['native'])==actor)
            need(er['xy']==target['xy'] and er['cursor']==er['settings']==er['motion']==er['vertical']==er['horizontal']==0 and er['kind']==0x68 and er['event']==0x2a8 and er['queue'].startswith('01F1'),'exact six natural original sleepers')
        need(e[0x187e]==2 and f[0x187e]==13 and e[0x181d]==f[0x181d]==2,'336 original ordinary/effect cursor continuity')
        need(word(e,0x129c)==0xc2ac and word(f,0x129c)==0xc354 and e[0x10f9]==f[0x10f9]==0x1d,'C354 unfetched stop and B8/B9 unchanged')
        result=read(d/'result.json')
        need(result['helper_calls']==result['helper_closed']==12,'all twelve helpers normally closed')
        need(result['result']==('ALL_SIX_WAKE_E6_EMPTY_POSITIVE_RETURN' if side=='candidate' else 'EQUAL336_INACTIVE_EXPOSURE_CONTROL_RETURN'),'positive sixth return marker')
        for k,v in dict(frames=336,nmi=336,irq=0,pumps=336,calls=2688,thunk_returns=4704,services=1344).items():need(result[k]==v,'exact runtime count '+k)
        need(0x1ea2<=result['observed_min_sp']<=0x1ed8 and result['stack_write_min']>=0x1ea2 and result['stack_write_max']==0x1f0d,'recomposed conditional stack bound')
        saved[side],writes=replay_wram(d,t,e,m,source,side)
        need(result['all_writes']==writes['total_writes'],'result covers complete entire WRAM write ledger')
        sw=[z.split('\t') for z in (d/'stack_writes.tsv').read_text().splitlines()]
        need(len(sw)==result['stack_writes'] and min(hx(z[0]) for z in sw)==result['stack_write_min'] and max(hx(z[0]) for z in sw)==result['stack_write_max'],'complete actual stack write bounds/count')
        runtime[side]=dict(result=result,timing=timing_checks(t,side,m,e),ABI=abi_checks(t,side,m),interrupts=interrupt_checks(t,observer),background=geometry_checks(t,e,background),publications=publication_checks(t,saved[side],e,side,design),WRAM=writes)
    need(entrycpu['candidate']==entrycpu['control'] and entries['candidate']==entries['control'],'identical actual natural candidate/control CPU and WRAM')
    pairrom=diff(roms['candidate'][0],roms['control'][0]);allowed=set(range(0x7fdc,0x7fe0))|set(range(0x10ea00,0x10ea00+roms['candidate'][1]['scene_bytes']))
    for i in range(6):allowed.update(range(0x1142ae+28*i,0x1142c6+28*i))
    need(pairrom<=allowed,'pair ROM differences only six publications/private immutable template data/checksum')
    from semantics import check as semantic_check
    semantic=semantic_check(roms,entries['candidate'])
    report.update(status='BOUNDED_SIX_WAKE_336_UPDATE_PAIR_VERIFIED',runtime=runtime,whole_WRAM_pair_attribution=pair_attribution(saved,entries),offline_semantics=semantic,pair_ROM_changed_bytes=len(pairrom),private_raw_artifact_manifest_sha256=sha((json.dumps(artifacts,indent=2,sort_keys=True)+'\n').encode()),limits=['One fresh bounded candidate/control pair; no multiplied738-case suite.','336 eligible game updates; no WSC/SFC seconds or pixel timing equivalence.','R0 on55/111/167/223/279/335 is busy; only separate positive empty returns56/112/168/224/280/336 complete.','Six official wake replacements only; C354 remains unregistered and unfetched. No337,041F,text,route,hide,B8 completion,map reload,Unit10 or stable adoption.','Offline negative mutations are not runtime busy/interruption tests.','Conditional stack composition under observed quiet/source/IRQ/NMI guards is not a global reservation claim.','Images require separate actual visual review.'])
    manifest=a.output.with_name(a.output.stem+'.private-artifacts.json');manifest.write_text(json.dumps(artifacts,indent=2,sort_keys=True)+'\n')
    report['images']={s:{f'stage_{i}':sha((a.work/f'pair_{s}'/f'stage_{i}.png').read_bytes()) for i in range(1,7)} for s in SIDES}
    need(all(report['images']['candidate'][f'stage_{i}']!=report['images']['control'][f'stage_{i}'] for i in range(1,7)),'all six actual stage candidate/control images differ; visual interpretation remains separate')
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n');print(report['status'])

if __name__=='__main__':
    main()
