#!/usr/bin/env python3
"""Portable, stdlib-only source checker for bounded Unit9 six-actor procession.
Reads exact original WSC/SFC; never builds, patches or runs a ROM. Checks remain
active under python -O. Output is a deterministic numeric/source manifest.
Static source interpretations are explicitly distinct from runtime findings.
"""
import argparse
import hashlib
import json
from pathlib import Path

IDENTITIES = {
    'sfc': (1048576, 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'),
    'wsc': (4194304, '82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412'),
}
PREFIXES = [(0xA2667,0x10,0),(0xA266B,0x0E,1),(0xA2670,0x12,2),
            (0xA2676,0x0F,3),(0xA267D,0x11,4),(0xA2685,0x0D,5)]
ROUTES = [
    (0x0D,0xA2645,0xA268E,(0x79,0x4A),[0x32,0x12,0x32,0x14]),
    (0x0E,0xA2625,0xA2699,(0x79,0x4B),[0x34,0x16]),
    (0x0F,0xA2605,0xA26A2,(0x79,0x4C),[0x34,0x16]),
    (0x10,0xA25F5,0xA26AB,(0x71,0x4A),[0x42,0x12,0x42,0x14]),
    (0x11,0xA2635,0xA26B6,(0x71,0x4B),[0x44,0x16]),
    (0x12,0xA2615,0xA26BF,(0x71,0x4C),[0x44,0x16]),
]
SPANS = [
    ('wsc','initial_coordinate_commands',0xA25F5,0xA264C),
    ('wsc','six_prefixes_routes_wait_and_commit',0xA2667,0xA26CD),
    ('wsc','actor_busy_delay_fetch',0x382FD2,0x38309F),
    ('wsc','tail_and_movement_delay_dispatch',0x383273,0x383420),
    ('sfc','selected_entry',0xC397,0xC404),
    ('sfc','dispatch_table_and_return',0xC404,0xC425),
    ('sfc','native02',0xC425,0xC456),
    ('sfc','native1n',0xC46F,0xC4DD),
    ('sfc','native3n',0xC54D,0xC5BD),
    ('sfc','native4n',0xC5BD,0xC62B),
    ('sfc','native3n_motion_gate',0xCAC1,0xCADC),
]
ANCHORS = [
    ('sfc',0xC397,'c220250d85ceaae220','Actor A masked with DP0D and bound in DPCE word'),
    ('sfc',0xC3FC,'fc04c4e67e60','Only dispatch JSR followed by shared cursor increment and RTS'),
    ('sfc',0xC40A,'4dc5','3n dispatch table target C54D'),
    ('sfc',0xC54D,'a5ca290ff04b','3n zero nibble branches to cursor advance'),
    ('sfc',0xC562,'20c1ca','3n only direct JSR is motion gate CAC1'),
    ('sfc',0xCAC1,'bdba14c904b013bdbb14c904b00cbdf814c908b005bdf914c90260','Four native motion thresholds'),
    ('wsc',0x38305E,'fe8f8cf2','Eligible NPC delay counter decremented once'),
    ('wsc',0x38333D,'fe8f6bf2','Command low nibble decremented once on dispatch'),
    ('wsc',0x3833B7,'c6878cf208','E command initializes delay counter to eight'),
    ('wsc',0x3833F6,'80fce074b6','E high nibble branches to eight-counter initializer'),
    ('wsc',0xA26C8,'0f0129c002','One wait, then bit C0 commit value02'),
]


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def hx(data):
    return bytes(data).hex().upper()


def source_command(wsc,offset,actor,payload):
    expected=bytes([0x4A,actor,len(payload)]+list(payload))
    need(wsc[offset:offset+len(expected)]==expected,f'WSC command at {offset:06X}')
    return {'file_offset':f'{offset:06X}','raw':hx(expected),'payload':hx(payload),
            'count':len(payload),'file_end_exclusive':f'{offset+len(expected):06X}'}


def decode_native(sfc,start,end):
    # Complete linear instruction decoder for the two reviewed routines only.
    # Every immediate-width instruction is resolved from REP/SEP in source.
    fixed={0x25:2,0x85:2,0xA5:2,0xA6:2,0x86:2,0xE6:2,0x05:2,
           0xBD:3,0x9D:3,0x1D:3,0xC5:2,0x65:2,0xBF:4,0x9F:4,
           0x20:3,0xFC:3,0xC2:2,0xE2:2,
           0xF0:2,0xD0:2,0xB0:2,0x90:2,0x80:2,
           0xAA:1,0x8A:1,0x0A:1,0x4A:1,0x3A:1,0x1A:1,0x18:1,0x60:1}
    immediate={0x29,0x69,0x09,0x89,0xA9}
    pc=start;m8=True;decoded=[];calls=[];dpwrites=[];indexedwrites=[]
    while pc<end:
        op=sfc[pc]
        n=(2 if m8 else 3) if op in immediate else fixed.get(op)
        need(n is not None,f'Unreviewed native opcode {op:02X} at {pc:06X}')
        need(pc+n<=end,'Native instruction exceeds span')
        data=sfc[pc:pc+n]
        decoded.append({'file_offset':f'{pc:06X}','bytes':hx(data)})
        if op in (0x20,0xFC):calls.append({'file_offset':f'{pc:06X}',
           'target_or_table':f'{int.from_bytes(data[1:],"little"):04X}',
           'indirect_indexed':op==0xFC,'stack_bytes':2})
        if op in (0x85,0x86,0xE6):
            width=2 if op==0x86 else (1 if op==0xE6 or m8 else 2)
            dpwrites.extend(range(0x1800+data[1],0x1800+data[1]+width))
        if op in (0x9D,0x9F):indexedwrites.append({'file_offset':f'{pc:06X}',
            'base':f'{int.from_bytes(data[1:],"little"):06X}', 'width':1 if m8 else 2})
        if op==0xC2 and data[1]&0x20:m8=False
        if op==0xE2 and data[1]&0x20:m8=True
        pc+=n
    return {'instructions':decoded,'calls':calls,'direct_page_write_bytes':sorted(set(dpwrites)),
            'indexed_writes':indexedwrites}


def build(sfc,wsc):
    roms={'sfc':sfc,'wsc':wsc}
    for role,(length,digest) in IDENTITIES.items():
        need(len(roms[role])==length and sha(roms[role])==digest,f'{role} input identity')
    anchors=[]
    for role,offset,raw,meaning in ANCHORS:
        data=bytes.fromhex(raw)
        need(roms[role][offset:offset+len(data)]==data,f'{role} anchor {offset:06X}')
        anchors.append({'role':role,'file_offset':f'{offset:06X}','bytes':hx(data),'meaning':meaning})
    prefixes={}
    for offset,actor,count in PREFIXES:
        prefixes[actor]=source_command(wsc,offset,actor,[0]+[0xE4]*count)
        prefixes[actor]['E4_count']=count
    actors=[]
    for actor,initial_offset,route_offset,start,moves in ROUTES:
        initial=source_command(wsc,initial_offset,actor,[2,*start,0xE6])
        route=source_command(wsc,route_offset,actor,moves+[2,0x80,0x80,0])
        prefix=prefixes[actor];R=36*prefix['E4_count'];x,y=start
        corners=[list(start)];unit_tiles=[];legs=[];tile_count=0
        for slot,cmd in enumerate(moves,1):
            direction=cmd>>4;count=cmd&15
            need(direction in (1,3,4) and count>0,'Supported official movement')
            before=[x,y]
            for _ in range(count):
                x+=(-1 if direction==3 else 1 if direction==4 else 0)
                y+=(1 if direction==1 else 0)
                unit_tiles.append([x,y])
            tile_count+=count;corners.append([x,y])
            legs.append({'native_slot':slot,'opcode':f'{cmd:02X}','unit_tiles':count,
                'start':before,'endpoint':[x,y],
                'drained_endpoint_update_prediction':2+R+16*tile_count})
        need(tile_count==10 and [x,y]==[0x75,0x50+(actor-0x0D)%3],'Official endpoint and distance')
        native_count=len(moves)+4
        actors.append({'wsc_actor':actor,'sfc_actor':actor-6,'initial_source':initial,
            'prefix_source':prefix,'route_source':route,
            'concatenated_wsc_payload':prefix['payload']+route['payload'],
            'concatenated_wsc_count':prefix['count']+route['count'],
            'R':R,'native_queue_count':native_count,
            'native_initial_count_plus_parked_payload':hx([native_count]+[0]*(len(moves)+1)+[0x80,0x80,0]),
            'native_publication_slots':{str(i+1):f'{cmd:02X}' for i,cmd in enumerate(moves+[2])},
            'native_hide_operands_slots':[len(moves)+2,len(moves)+3],
            'native_terminal_cursor':native_count,
            'corners':corners,'unit_tile_endpoints':unit_tiles,'unit_tile_count':tile_count,'legs':legs,
            'eligible_update_predictions':{'leading00':1,'first_movement':2+R,
                'route_drained_and_hide':162+R,'trailing00':163+R,'empty_acknowledgment':164+R}})
    entry=decode_native(sfc,0xC397,0xC404);left=decode_native(sfc,0xC54D,0xC5BD)
    need(left['calls']==[{'file_offset':'00C562','target_or_table':'CAC1','indirect_indexed':False,'stack_bytes':2}], '3n calls exactly motion gate')
    scratch=sorted(set(entry['direct_page_write_bytes']+left['direct_page_write_bytes']))
    expected=[0x187E,0x1890,0x1892,0x1898,0x189C,0x189D,0x18AA,0x18AC,0x18CA,0x18CE,0x18CF]
    need(scratch==expected,'Selected3n scratch fits existing eleven saved bytes')
    return {
      'status':'ORIGINAL_SOURCE_CHECKED_RUNTIME_NOT_EXECUTED',
      'input_identities':{k:{'bytes':v[0],'sha256':v[1]} for k,v in IDENTITIES.items()},
      'mapping':{'wsc_range':[13,18],'sfc_range':[7,12],'sfc_equals_wsc_minus':6},
      'prefix_publication_order_sfc':[a-6 for _,a,_ in PREFIXES],
      'append_publication_order_sfc':[a[0]-6 for a in ROUTES],
      'actors':actors,
      'total_unit_tiles':sum(a['unit_tile_count'] for a in actors),
      'E4_arithmetic':{'nibble':4,'dispatch_opportunity':1,'following_delay_opportunities':8,
          'per_E4_eligible_opportunities':36,
          'reason':'Each of four low-nibble decrements installs delay08; the decrement opportunity plus eight following delay opportunities consumes nine. A zero timer permits later command work only on a subsequent eligible opportunity.',
          'combined_R_equivalence_conditions':['Consecutive E4 commands only','No motion busy opportunity decrements R','Leading00 is a separate opportunity','R initialized then first unit consumed in that opportunity','R1 to0 consumes an opportunity without fetching a successor','Uninitialized0 and exhausted0 are distinct phases']},
      'wait_and_commit':{'wait_file_offset':'0A26C8','wait_bytes':'0F01','wait_count_in_departure_span':1,
          'commit_file_offset':'0A26CA','commit_bytes':'29C002','commit_target':'C0','commit_value':2,
          'completion_requirement':'All six trailing00 and subsequent empty acknowledgments; cap alone is not completion'},
      'selected3n_abi':{'entry':'01:C397','native_handler':'01:C54D','DP':'1800','DB':'01','M':8,'X':16,'mask_DP0D':'00FF',
          'actor_identity':'DPCE word is set from masked entry A; never infer identity from rotating DP7E',
          'scratch_addresses':[f'{a:04X}' for a in scratch],'scratch_bytes':len(scratch),'extra_scratch_bytes':0,
          'native_stack_ledger':[{'part':'Existing RTS/RTL native adapter','bytes':5},
              {'part':'C397 indexed indirect JSR through C404','bytes':2},
              {'part':'3n JSR CAC1 motion test','bytes':2}],
          'native_peak_bytes':9,'CPU_and_scratch_save_bytes':21,'selected_peak_bytes':30,
          'one_nonnested_NMI_bytes':18,'selected_plus_NMI_conditional_bytes':48,
          'prior_quiet_plus_NMI_conditional_bytes':54,
          'stack_conditions':['Existing adapter/frame unchanged','No new controller-held stack at native calls','Fresh guards for entire long window','IRQ disabled and one nonnested NMI assumption freshly validated','No inference from prior38-update run to full344-update run'],
          'contact_footprint':{'terrain_calls':[],'actor_contact_calls':[],'event_reservation_calls':[],
              'reason':'3n body contains exactly one direct JSR, to motion-only CAC1; no9661,9531,C1AD or event-service call. This says nothing about ordinary pump/background actors.'},
          'movement_writes':{'x':'1127+2i decreases one','left_interpolation':'14F8+2i increases10hex',
              'direction':'143E+i low2 becomes2','queue':'7E:A400+16i+cursor decrements opcode low nibble'},
          'native_motion_gate_thresholds':{'14BA+2i':4,'14BB+2i':4,'14F8+2i':8,'14F9+2i':2},
          'controller_boundary_requirement':'Publish next leg or02 only after all four motion bytes are zero, exact previous endpoint and terminal opcode/cursor/count predicates hold.',
          'source_decoder':{'entry':entry,'left':left}},
      'conditional_max_update_prediction':max(a['eligible_update_predictions']['empty_acknowledgment'] for a in actors),
      'prediction_conditions':['One complete ordinary pump before each controller/supplementary sweep','All source-prefix opportunities eligible','Direction bits may change but settings08 motion-drain class remains','Every unit needs sixteen total motion drains','No additional busy or lost opportunities','Previous leg fully drained before next opcode publication','No visual/seconds equivalence claim'],
      'anchors':anchors,
      'source_spans':[{'role':role,'name':name,'file_start':f'{start:06X}','file_end_exclusive':f'{end:06X}',
          'sha256':sha(roms[role][start:end])} for role,name,start,end in SPANS],
      'limits':['No emulator/runtime execution','No ROM write or patch','No stable adoption','No global stack or long-window contact proof','No Unit9 or whole-scene completion claim','Byte identity, tiny instruction decoder and arithmetic checks support human static interpretations; they do not emulate source semantics']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--sfc',type=Path,required=True);p.add_argument('--wsc',type=Path,required=True)
    p.add_argument('--output',type=Path);p.add_argument('--check',type=Path)
    a=p.parse_args();result=build(a.sfc.read_bytes(),a.wsc.read_bytes())
    encoded=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.check:need(a.check.read_text()==encoded,'Saved numeric/source manifest differs')
    if a.output:a.output.write_text(encoded)
    print(json.dumps({'status':result['status'],'actors':len(result['actors']),
        'total_unit_tiles':result['total_unit_tiles'],'conditional_max_updates':result['conditional_max_update_prediction'],
        'scratch_bytes':result['selected3n_abi']['scratch_bytes'],'native_peak_bytes':result['selected3n_abi']['native_peak_bytes'],
        'manifest_sha256':sha(encoded.encode())},sort_keys=True))

if __name__=='__main__':main()
