#!/usr/bin/env python3
"""Recheck saved Unit10 strengthened Magic evidence, without launching a game.

Default verifies exact published JSON; --write replaces only that compact report.
--prefix-only excludes the still-unreviewed recovery terminal and must be written
outside the publication evidence directory. All recorded private source paths are
required. Missing logs/captures never become PASS. Explicit checks survive -O.
No subprocess, emulator, Git action, game mutation, or binary publication.
"""
from pathlib import Path
import argparse
from collections import Counter
import hashlib
import json
import re
import sys

PUB = Path(__file__).resolve().parents[2]
NAME = 'UNIT10_STRENGTHENED_MAGIC_ROUTE_2026-10-06.json'
CANDIDATE = 'ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b'
PREPARATION = '0f11ff9606b5c502491519055787cbcaf8fd606e84ba7b711d922780a10c5393'
READ_APIS = {'addEventCallback','addMemoryCallback','createSavestate','getAccessCounters','getState','loadSavestate','read','removeMemoryCallback','reset','setInput','stop','takeScreenshot'}
ORDER = ['prepare_native_save','candidate_cold_load','01_acceptance_bound','02_upper_tunnel','03_east_bend','04_native_slide','05_exit_drain','06_stairs_surface','07_shore_approach','08_native_battle','09_basic_attack','10_reward','11_boat_approach']
EXPECTED = ['PREPARATION_NATIVE_SAVE','COLD_LOAD_FIELD','PASS_PREPARED_ENTRY_CASE','PASS_SEGMENT','PASS_SEGMENT','STOP_NATIVE_PENDING','STOP_FIELD_TRANSITION_SETTLED','STOP_FIELD_TRANSITION_SETTLED','STOP_NATIVE_PENDING','STOP_GUARD','STOP_NATIVE_VICTORY_RESULT_TEXT','PASS_NATIVE_VICTORY_REWARD_FIELD','PASS_NATIVE_BOAT_NPC_CALL']
OBSERVER_HASHES = dict(zip(ORDER, [
'407a0e3c5f46d6fdd3b54657f322b9aabe05d6f65530e883a7d2c331fe4c7041','00dae9630a7152f8cf7f1b142645212788f8a945813d4dff193a15d2712a9608','5eebe8bfdbf4a2ea057884eb6bd35e078b0bc2a7f85e08db82823e6b22f5bbee','17fad68f2f970b61203943cdce6430912253cbfb7e48f67852bc7cf09a6605c6','17fad68f2f970b61203943cdce6430912253cbfb7e48f67852bc7cf09a6605c6','8a12fa0efd93f515e842747e9de34df0dc1113a9db3639a382090a2bf6a67f93','80f3391e52efcead91c7476d63e6e38ff5417bc17a019b9c51f760b0a36ca8f5','80f3391e52efcead91c7476d63e6e38ff5417bc17a019b9c51f760b0a36ca8f5','80f3391e52efcead91c7476d63e6e38ff5417bc17a019b9c51f760b0a36ca8f5','2a6eae052a5be1d1e208ac433e56515ce7281784a1231de18c9a0cdae0d90e3b','84c933ac313549b2b30881458f648265489e93904ff6f9636c11d3d56e2ada5d','f51198c1ca27fd96cc720aff44238d7b62f84106a0294252a3a06a99025b58a2','2c5f2847997b687fb77cb0cd465b686b7d311a9a9051b32749f562d686065824']))
OBSERVER_HASHES['01_acceptance'] = OBSERVER_HASHES['01_acceptance_bound']
OBSERVER_HASHES['13_post_return_save'] = '874959f5af1627faa7d444693d9d361b414d306750b1445ea081de06b0efd5b6'
OBSERVER_HASHES['12_recovery_port'] = '192b183f7fe4c200d4e3a88c1507052932fe86a1c36ee3b6c7beaab0bdb9fd60'
RECIPE = [(0x0e,83,231),(0x0f,0,3),(0x10,110,231),(0x11,0,3),(0x16,9,99),(0x18,6,99),(0x1e,9,99),(0x20,6,99),(0x53,255,4),(0x54,255,15)]


def need(ok, message):
    if not ok:
        raise ValueError(message)


def digest(b):
    return hashlib.sha256(b).hexdigest()


def encode(j):
    return (json.dumps(j, indent=2, sort_keys=True, ensure_ascii=False)+'\n').encode()


def readj(p):
    return json.loads(Path(p).read_text())


def identity(p, expected=None):
    p=Path(p)
    need(p.is_file(), 'Required private artifact missing: '+str(p))
    b=p.read_bytes(); h=digest(b)
    need(expected is None or h==expected, 'SHA-256 mismatch: '+str(p))
    return {'path':str(p),'bytes':len(b),'sha256':h}


def verify(v):
    i=identity(v['path'],v['sha256'])
    need('bytes' not in v or i['bytes']==v['bytes'], 'Size mismatch: '+v['path'])
    return i


def nested(v):
    out=[]
    if isinstance(v,dict):
        if 'path' in v and 'sha256' in v:
            out.append(verify(v))
        for item in v.values():
            out.extend(nested(item))
    elif isinstance(v,list):
        for item in v:
            out.extend(nested(item))
    return out


def ram(p):
    b=Path(p).read_bytes(); need(len(b)==0x20000,'Full WRAM required: '+str(p)); return b


def word(b,a):
    return int.from_bytes(b[a:a+2],'little')


def boat(b):
    return b[0x1015:0x1019]+b[0x11b2:0x11b4]


def bag(b):
    return b[0x101d:0x1099]


def facts(b):
    return {'field_hp':word(b,14),'field_max_hp':word(b,16),'four_stats':[b[a] for a in (0x16,0x18,0x1e,0x20)],'weapon_id':b[0x53],'weapon_proficiency':b[0x54],
            'equipment30_sha256':digest(b[0x45:0x63]),'boat6_hex':boat(b).hex(),'B8B9_hex':f'{b[0x10f9]:02X}', 'B8':b[0x10f9]>>4,'B9':b[0x10f9]&15,
            'bag124_sha256':digest(bag(b)),'bag_empty':bag(b)==b'\xff'*124,'context18_zero':b[0x1ff00:0x1ff12]==bytes(18),'context_and_legacy66_zero':b[0x1ff00:0x1ff42]==bytes(66),
            'party_count':b[0x119d],'depth':b[0x129b],'mode':b[0x1684],'map_word_hex':f'{word(b,0x15e0):04X}','position_word_hex':f'{word(b,0x100b):04X}','gold':word(b,0x1006),'battle_count':word(b,0x1125)}


def compact_result(result):
    result=dict(result)
    if 'bag_hex' in result:
        b=bytes.fromhex(result.pop('bag_hex')); result['bag124_sha256']=digest(b); need(len(b)==124,'Result bag size')
    return result


def observer_check(p, pre):
    inp=pre['inputs']; src=Path(inp['observer']['path']).read_text(); job=Path(inp['job']['path']).read_text()
    identity(inp['observer']['path'], OBSERVER_HASHES[p.name])
    if p.name=='12_recovery_port':
        identity(inp['job']['path'],'2e4c0fd0ae93eb8fe9fd13197a06a3ca6abebb84a7e1616d6eaaec287117dc8a')
        need(job.startswith('local c={') and job.endswith('return c\n'),'Pinned literal configuration plus hex-to-bytes decoder required')
    else:
        need(job.lstrip().startswith('return {'),'Literal job required')
    need(not re.search(r'\b(?:dofile|loadfile|require|emu)\b',job),'Executable job rejected')
    for input_key,job_key in (('state','state'),('ram','reference_ram'),('capture','capture_helper')):
        if input_key not in inp:
            continue
        pattern=r'(?:\["'+job_key+r'"\]|\b'+job_key+r')\s*=\s*"([^"]+)"'
        values=re.findall(pattern,job)
        need(values==[inp[input_key]['path']],'Actual job path differs from declared '+input_key)
    if p.name!='candidate_cold_load':
        need(src.count('emu.loadSavestate(')==1,'Exactly one retained state restore per continuation')
    need('emu[' not in src and 'emu [' not in src,'Dynamic emulator API unsupported')
    calls=sorted(set(re.findall(r'emu\.(\w+)\s*\(',src)))
    preparation=p.name=='prepare_native_save'; cold=p.name=='candidate_cold_load'
    need(set(calls)<=READ_APIS | ({'write'} if preparation or cold else set()),'Unexpected emulator API')
    need('emu.setState' not in src,'CPU setState forbidden')
    if preparation:
        need(src.count('emu.write(')==1 and '#cfg.initial_player_fixture==10' in src,'Only pinned initial ten-byte writer')
        claim='Exactly ten initial approved player WRAM writes, before preparation SAVE; no later observer writes.'
    elif cold:
        need('mode="load"' in job and 'fixture' not in job and 'state' not in job,'Cold LOAD-only job')
        need(pre['cold_boot'] and not pre['state_restore'] and not pre['memory_injection'],'Cold LOAD contract')
        rows=(p/'setup.tsv').read_text().splitlines()
        need(rows and all(x.split('\t')[1]=='NATIVE_RESULT_WRITE' for x in rows),'Disabled fixture write journal')
        need(src.count('emu.write(')==1,'Pinned dormant cold writer')
        claim='Legacy writer exists in source, but fixture/state branches disabled by exact load-only job; retained rows are native CPU observations.'
    else:
        need('emu.write' not in src,'Observer game write forbidden')
        claim='Pinned observer has no RAM/ROM/CPU write API; exact state restore followed by ordinary input and observations.'
    out={'observer':verify(inp['observer']),'job':verify(inp['job']),'emulator_API_calls':calls,'claim':claim}
    if 'capture' in inp:
        cap=Path(inp['capture']['path']); code=cap.read_text()
        need(set(re.findall(r'emu\.(\w+)\s*\(',code))<=READ_APIS and 'emu.write' not in code and 'emu.setState' not in code,'Capture mutation')
        out['capture']=verify(inp['capture'])
    return out


def case(p, expected_rom=CANDIDATE, final='final', allow_diagnostics=False):
    pre=readj(p/'preflight.json'); run=readj(p/'runtime.json'); result=readj(p/'result.json')
    inp={k:verify(v) for k,v in pre['inputs'].items()}
    need(inp['rom']['sha256']==expected_rom,'Unexpected ROM identity: '+p.name)
    manifest=run.get('files',run.get('artifacts')); need(isinstance(manifest,dict) and manifest,'Missing runtime manifest')
    required={'stdout.log','stderr.log','result.json',final+'.ram',final+'.mss','observer.lua','job.lua'}
    need(required<=set(manifest),'Incomplete essential runtime artifact inventory: '+p.name)
    for name,v in manifest.items():
        if isinstance(v,dict):
            verify(v); identity(p/name,v['sha256'])
        else:
            identity(p/name,v)
    need(run['exit_code']==0 and run.get('timeout') is False,'Runtime failure/unknown timeout: '+p.name)
    count=((p/'stdout.log').read_bytes()+(p/'stderr.log').read_bytes()).count(b'Uninitialized memory read')
    need(count==run['diagnostics'],'Diagnostic journal mismatch')
    need(allow_diagnostics or count==0,'Unexpected prefix diagnostics')
    if p.name!='prepare_native_save':
        need(pre.get('setup_mutations')==[],'Runtime setup mutation')
    for k in ('setup_writes','observer_RAM_CPU_writes','setup_game_writes'):
        if k in result:
            need(result[k]==0,'Observer runtime game writes')
    return {'segment':p.name,'source':str(p),'preflight':identity(p/'preflight.json'),'runtime':identity(p/'runtime.json'),'result_identity':identity(p/'result.json'),
            'inputs':inp,'runtime_artifact_count':len(manifest),'runtime_artifact_manifest_sha256':digest(encode(manifest)),'all_recorded_artifact_hashes_verified':True,
            'exit_code':run['exit_code'],'timeout':run['timeout'],'diagnostics':count,'result':compact_result(result),'observer_review':observer_check(p,pre),
            'final_ram':identity(p/(final+'.ram')),'final_mss':identity(p/(final+'.mss')),'endpoint':facts(ram(p/(final+'.ram')))}


def initial(m, segments):
    p=m/'prepare_native_save'; pre=readj(p/'preflight.json'); source=ram(pre['inputs']['ram']['path']); setup=ram(p/'setup.ram'); saved=ram(p/'final.ram'); cold=ram(m/'candidate_cold_load/final.ram')
    changes=[i for i,(a,b) in enumerate(zip(source,setup)) if a!=b]
    need(changes==[a for a,_,_ in RECIPE],'Exact pre-start ten-byte delta')
    need([(int(x['address'],16),x['before'],x['after']) for x in pre['setup_mutations']]==RECIPE,'Declared exact recipe')
    for a,b,c in RECIPE:
        need(source[a]==b and setup[a]==saved[a]==cold[a]==c,'Recipe native SAVE/LOAD preservation')
    log=(p/'setup_writes.tsv').read_bytes(); historical=Path(pre['same_recipe_source'])
    need(log==historical.read_bytes(),'Exact historical recipe journal')
    need(log.decode().splitlines()==['address\tbefore\tafter']+[f'{a:05X}\t{b:02X}\t{c:02X}' for a,b,c in RECIPE],'Setup write journal')
    r=segments[0]['result']; need(r['saves']==r['save_returns']==1 and not r['reset_requested'],'One preparation native SAVE')
    need(segments[1]['result']['loads']==4 and segments[1]['result']['result']=='COLD_LOAD_FIELD','Actual cold LOAD count including previews')
    need(bag(source)==bag(setup)==bag(saved)==bag(cold),'Bag preparation preservation')
    need(boat(source)==boat(setup)==boat(saved)==boat(cold),'Boat preparation preservation')
    need(all(b[0x10f9]==0x10 for b in (source,setup,saved,cold)),'Pre-acceptance B8/B9')
    s=(p/'final.sram').read_bytes(); need(len(s)==8192,'Native SRAM size')
    checksum=sum(word(s,a)for a in range(0,0x9fc,2))&65535
    need(checksum==word(s,0x9fc) and s[0x9fe:0xa00]==b'\xcd\xcd','Slot1 native checksum')
    need(s== (p/'save_1_return.sram').read_bytes(),'SRAM unchanged after normal SAVE')
    need(segments[1]['inputs']['sram']['sha256']==digest(s),'Unchanged SRAM cold input')
    need(s[0x8f9]==cold[0x10f9] and s[0x81d:0x899]==bag(cold) and s[0x815:0x819]+s[0x9b2:0x9b4]==boat(cold),'Slot serialized B8/B9 bag boat6')
    return {'status':'EXACT_PRESTART_TEN_BYTE_RECIPE_NATIVE_SAVE_COLD_LOAD_VERIFIED','recipe':[{'address_hex':f'{a:05X}','before':b,'after':c}for a,b,c in RECIPE],
            'no_other_initial_WRAM_changes':True,'setup_ram':identity(p/'setup.ram'),'setup_write_journal':identity(p/'setup_writes.tsv'),'historical_recipe_journal':identity(historical),
            'native_SAVE_count':1,'cold_LOAD_count_including_previews':4,'saved_SRAM':identity(p/'final.sram'),'slot1_checksum_hex':f'{checksum:04X}',
            'recipe_bag_boat_B8B9_survive_native_SAVE_and_LOAD':True,'approval_record':pre['approval'],'preparation_ROM_is_separate':True,
            'approval_scope':'Ten pre-start player bytes only. Historical two-byte boat alignment was inherited, not repeated or added midrun.',
            'previous_checks':[identity(p/'checked.json'),identity(m/'initial_input_checked.json')]}


def failure_evidence(m, cold):
    failed=case(m/'01_acceptance',final='failure'); good=m/'01_acceptance_bound'
    need(failed['result']['result']=='FAIL' and failed['result']['detail']=='drained actor 7' and failed['result']['frames']==1375,'Retained acceptance failure')
    need(failed['inputs']['state']['sha256']==cold['final_mss']['sha256'] and failed['inputs']['ram']['sha256']==cold['final_ram']['sha256'],'Failed branch from same cold LOAD')
    bad_job=(m/'01_acceptance/job.lua').read_text(); good_job=(good/'job.lua').read_text()
    fixed=bad_job.replace('/01_acceptance/','/01_acceptance_bound/').replace('/01_acceptance"','/01_acceptance_bound"')
    for a in range(7,13):
        fixed=fixed.replace(f'["{a}"]=',f'[{a}]=')
    need(fixed==good_job,'Only numeric count keys and output/capture paths differ')
    need((m/'01_acceptance/observer.lua').read_bytes()==(good/'observer.lua').read_bytes(),'Observer body unchanged')
    b=ram(m/'01_acceptance/failure.ram'); weak=ram(m.parent/'rs1-unit10-magic/01_acceptance/all_hidden.ram'); proof=readj(m/'acceptance_observer_failure_classification.json')
    rows=[]
    for a,count in zip(range(7,13),(8,6,6,8,6,6)):
        actual=[b[0x1400+a],word(b,0x14ba+2*a),word(b,0x14f8+2*a),word(b,0x1127+2*a),b[0x1165+a]]
        prior=[weak[0x1400+a],word(weak,0x14ba+2*a),word(weak,0x14f8+2*a),word(weak,0x1127+2*a),weak[0x1165+a]]
        need(actual==prior==[0,0,0,0x8080,count],'Actual drained actor predicates')
        rows.append({'actor':a,'actual':actual,'prior_pass':prior})
    need(proof['all_actual_predicates_match_prior_pass'] and not proof['game_code_or_state_change'],'Classification source')
    static=readj(m/'candidate_cold_load/prelaunch_failure.json'); need(static['emulator_launched'] is False,'Static cold guard must precede launch')
    return {'acceptance_failure':failed,'classification':identity(m/'acceptance_observer_failure_classification.json'),'actual_actor_predicates_recomputed':rows,
            'weak_passing_capture':identity(m.parent/'rs1-unit10-magic/01_acceptance/all_hidden.ram'),'correction':'Lua numeric c.counts keys; unchanged observer, ROM, input state and RAM. Failed run remains retained.',
            'cold_prelaunch_static_guard':{'identity':identity(m/'candidate_cold_load/prelaunch_failure.json'),'result':static}}


def lineage(root, preparation):
    p=root/'rs1-unit10-saves/input_audit.json'; a=readj(p); identities=nested(a); ids=a['identities']
    before=ram(ids['prealignment_ram']['path']); aligned=ram(ids['aligned_ram']['path']); landed=ram(ids['native_landed_ram']['path'])
    need(preparation['inputs']['ram']['sha256']==ids['aligned_ram']['sha256'],'Strengthened source is same audited aligned input')
    need([i for i,(x,y)in enumerate(zip(before,aligned))if x!=y]==[0x11b2,0x11b3],'Exact inherited alignment delta')
    need(boat(aligned)==boat(landed) and before[0x11b2:0x11b4]==bytes.fromhex('67dc') and aligned[0x11b2:0x11b4]==bytes.fromhex('10ed'),'Inherited boat lineage')
    h=a['historical_boat_provenance']; historical=readj(h['departure_identity']['path'])
    missing=[path for path,value in historical['inputs'].items()if value==h['recorded_missing_observer_sha256']]
    need(len(missing)==1 and not Path(missing[0]).is_file(),'Historical missing observer availability changed; review limits')
    weak=root/'rs1-unit10-continuation-publish/research/evidence/UNIT10_MAGIC_PREFIX_2026-10-06.json'
    weak_id=identity(weak,'dda8a8641b42455d76bea9ed0c48c31c5ff502f7d5a5d3d3c2be4865af7f8833'); wr=readj(weak)
    need(wr['status']=='VERIFIED_RETAINED_UNBOOSTED_PREFIX_ONLY','Weak prefix retained status')
    verify(wr['trajectory_status_identity'])
    weak_ids=nested(wr['segments']); weak_artifacts=0
    for segment in wr['segments']:
        path=Path(segment['source']); manifest=readj(path/'runtime.json'); manifest=manifest.get('files',manifest.get('artifacts'))
        need(isinstance(manifest,dict) and manifest,'Weak prefix runtime manifest')
        for name,value in manifest.items():
            identity(path/name,value['sha256'] if isinstance(value,dict)else value); weak_artifacts+=1
    return {'audit':identity(p),'verified_private_identities':identities,'inherited_alignment':a['initial_alignment'],'historical_boat_provenance_limits':h['limits'],
            'missing_departure_observer_body':{'path':missing[0],'recorded_sha256_only':h['recorded_missing_observer_sha256'],'present':False},
            'old_weak_prefix_report_unchanged':weak_id,'old_weak_private_identities_verified':len(weak_ids),'old_weak_runtime_artifacts_verified':weak_artifacts,'old_weak_terminal':wr['terminal'],'fresh_natural_story_or_initial_boat_generation_proved':False}


def battle_and_boat(m, by):
    start=ram(m/'08_native_battle/final.ram'); end=ram(m/'09_basic_attack/final.ram'); field=ram(m/'10_reward/final.ram'); boat_ram=ram(m/'11_boat_approach/final.ram')
    r8,r9,r10,r11=(by[n]['result']for n in ('08_native_battle','09_basic_attack','10_reward','11_boat_approach'))
    need(r8['native_basic_attacks']==0 and r8['enemy0_hp']==65 and r8['battle_entries']==1,'Native battle guard endpoint')
    need(r8['detail']=='known menu did not reach weapon after at most two isolated rightpulses','Retain exact two-right observer STOP')
    need(word(start,0x1700e)==65 and word(end,0x1700e)==0 and word(end,0x15f2)==1,'Actual enemy/result fields')
    need(r9['native_basic_attacks']==1 and r9['battle_result_word']==1 and r9['cleanup_calls']==0,'One native action before result stop')
    for b in (start,end,field):
        need(word(b,0x1600e)==word(b,0x16010)==999 and b[0x16053:0x16055]==bytes.fromhex('040f'),'Battle player recipe')
    attack=(m/'09_basic_attack/trace.tsv').read_text().splitlines(); tags=[x.split('\t')[0]for x in attack]
    need(tags.count('NATIVE_BASIC_ACTION04_SELECTED')==1,'Actual native action04 journal')
    need(any(x.startswith('NATIVE_BASIC_ACTION04_SELECTED\t')and 'pc=00:E0E4' in x and 'vm=1D:8377' in x for x in attack),'Action native writer')
    need(any(x.startswith('NATIVE_WRITE_1700E_00\t')and 'vm=1D:C6EE' in x for x in attack),'Damage native writer')
    need(any(x.startswith('NATIVE_WRITE_015F2_01\t')and 'vm=1D:8CB8' in x for x in attack),'Victory native writer')
    inputs=(m/'09_basic_attack/inputs.tsv').read_text().splitlines(); need(inputs==['frame\tinput','1\tnone','10\tright','12\tnone','48\ta','50\tnone','70\ta','72\tnone'],'One-right, weapon-A, target-A input sequence')
    need(r10['cleanup_calls']==1 and r10['native_basic_attacks']==0 and word(end,0x1006)==105 and word(field,0x1006)==118,'Native cleanup/reward')
    reward=(m/'10_reward/trace.tsv').read_text().splitlines()
    need(sum(x.startswith('NATIVE_VICTORY_CLEANUP\t')for x in reward)==1 and any('pc=02:C001' in x for x in reward),'Native cleanup journal')
    cpu=r11['restore_cpu']; need(cpu['k']==1 and cpu['pc']==0xc0d6 and cpu['x']==0x72,'Genuine boat call CPU')
    need(word(boat_ram,0x100b)==0x301e and word(boat_ram,0x15e0)==0x80f4 and word(boat_ram,0x18f0)==0x72 and word(boat_ram,0x180a)==4 and word(boat_ram,0x18f6)==0x41,'Genuine boat pending state')
    return {'native_battle_entries':1,'retained_menu_guard':'STOP_GUARD: at most two isolated right pulses did not satisfy weapon-screen observer',
            'continuation':'09 restores exact08 endpoint; existing one-right helper, two native A confirmations, no new setup writes',
            'native_basic_actions04':1,'enemy0_HP_before_after':[65,0],'native_result_word':1,'hero_HP_before_after':[999,999],'weapon_id':4,'weapon_proficiency':15,
            'gold_before_after':[105,118],'native_cleanup_calls':1,'field_restored':True,'battle_count_before_after':[word(start,0x1125),word(field,0x1125)],
            'selected_observed_writer_rows':[x for x in attack if x.startswith(('NATIVE_BASIC_ACTION04_SELECTED\t','NATIVE_WRITE_1700E_00\t','NATIVE_WRITE_015F2_01\t'))]+[x for x in reward if x.startswith(('NATIVE_WRITE_01006_76\t','NATIVE_VICTORY_CLEANUP\t','NATIVE_FIELD_RESTORE_AFTER_VICTORY\t'))],
            'attack_input_journal':identity(m/'09_basic_attack/inputs.tsv'),'boat_native_call':{'CPU':cpu,'map_hex':'80F4','hero_hex':'301E','pending_actor_hex':'0072','pending_event_hex':'0004','pending_slot_hex':'0041'},
            'no_forced_outcome_claim_basis':'All post-start observer/capture bodies pinned and scanned for emulator write APIs; exact controller journals and native writer observations retained.'}


def build(root, prefix_only):
    m=root/'rs1-unit10-magic-strengthened'; segments=[]
    for i,n in enumerate(ORDER):
        c=case(m/n,PREPARATION if i==0 else CANDIDATE)
        need(c['result'].get('result','PREPARATION_NATIVE_SAVE')==EXPECTED[i],'Retained segment result changed: '+n)
        if i>=2:
            prior=segments[-1]; need(c['inputs']['state']['sha256']==prior['final_mss']['sha256'] and c['inputs']['ram']['sha256']==prior['final_ram']['sha256'],'Broken exact predecessor MSS/RAM chain: '+n)
        segments.append(c)
    initial_report=initial(m,segments); by={c['segment']:c for c in segments}
    equipment=ram(m/'candidate_cold_load/final.ram')[0x45:0x63]
    for i,c in enumerate(segments):
        b=ram(c['final_ram']['path']); need(b[0x45:0x63]==equipment,'Field equipment changed: '+c['segment'])
        need(word(b,14)==word(b,16)==999 and [b[a]for a in (0x16,0x18,0x1e,0x20)]==[99]*4,'Initial player recipe changed')
        need(boat(b).hex()=='e5061d3010ed' and b[0x1ff00:0x1ff42]==bytes(66),'Prefix boat/context')
        if i>=2:
            need(b[0x10f9]==0x20 and bag(b)==b'\xff'*124,'Accepted B8/B9 and empty bag')
    accepted=by['01_acceptance_bound']['result']; need(accepted['counts']['npc_calls']==accepted['counts']['npc_returns']==1 and accepted['returned_frame']==1387,'Acceptance native return')
    need(readj(m/'01_acceptance_bound/job.json')['setup']==[] and (m/'01_acceptance_bound/setup_writes.tsv').read_text().splitlines()==['address\tbefore\tafter'],'Acceptance zero setup')
    pre=readj(m/'01_acceptance_bound/preflight.json'); rom=Path(pre['inputs']['rom']['path']).read_bytes()
    for span in pre['exact_magic_source_ranges']:
        need(digest(rom[span['offset']:span['offset']+span['bytes']])==span['sha256'],'Owned Magic ROM span')
    report={'schema':'unit10-compact-strengthened-magic-evidence-v1','status':'VERIFIED_COMPLETED_PREFIX_AWAITING_RECOVERY_REVIEW' if prefix_only else 'RECOVERY_PENDING_IMPLEMENTATION',
            'candidate_sha256':CANDIDATE,'preparation_sha256':PREPARATION,'chronological_order':ORDER,'same_candidate_from':'candidate_cold_load','predecessor_MSS_and_RAM_links_verified':len(ORDER)-2,
            'initial_input':initial_report,'segments':segments,'retained_failures':failure_evidence(m,segments[1]),'input_lineage':lineage(root,segments[0]),
            'battle_and_boat':battle_and_boat(m,by),'acceptance_owned_ROM_ranges_checked':len(pre['exact_magic_source_ranges']),
            'scripts':[identity(m/n)for n in ('run_preparation.py','run_cold_load.py','run_case.py','prepare_walk.py','run_prefix.py','prepare_battle.py','prepare_following.py','prepare_boat_suffix.py')],
            'limits':['Prepared historical story/inventory/boat input; no fresh natural-story, stone acquisition or initial same-candidate boat-generation proof.',
                      'Preparation ROM0f11 is separate; unchanged candidate ed4365 begins at cold boot/actual LOAD.',
                      'Retained observer failures and native-pending review stops are not relabeled as gameplay passes.',
                      'Source inspection, exact retained input/artifact hashes and native write observations support the bounded no-injection claim; no invented complete hardware write log.',
                      'Private input artifacts at recorded paths are mandatory; this checker launches no emulator and grants no release-readiness PASS.'],
            'checker_identity':{'path':'tools/unit10_production/check_strengthened_magic_evidence.py',**{k:v for k,v in identity(__file__).items()if k!='path'}},
            'recheck_scope':{'emulator_launches':0,'Git_actions':0,'game_artifact_mutations':0,'binary_publications':0,'private_sources_required':True,'whole_release_PASS':False}}
    if not prefix_only:
        report['recovery']=recovery(m,by['11_boat_approach'])
        report['status']='VERIFIED_BOUNDED_STRENGTHENED_ROUTE_WITH_LIMITATIONS'
        report['post_return_save']=post_return_save(m,report['recovery'])
        report['chronological_order']=ORDER+['12_recovery_port','13_post_return_save']; report['predecessor_MSS_and_RAM_links_verified']+=2
        report['diagnostic_summary']={'preparation_and_Magic_through_port':sum(x['diagnostics']for x in segments)+report['recovery']['diagnostics'],'separate_post_return_SAVE_reset_LOAD':report['post_return_save']['diagnostics'],'combined_runtime_clean':False,'post_return_cause':'Unresolved; retained logs do not establish per-event/frame attribution.'}
        report['status']='VERIFIED_ROUTE_STATE_EVIDENCE_WITH_SAVE_RUNTIME_DIAGNOSTICS'
        report['diagnostic_classification']=diagnostic_classification(root,report['recovery'],report['post_return_save'])
        report['limits']+=['One west-side strengthened route only; no four-direction or ordinary-strength completion claim.','Runtime visual-review label remains pending; parent image inspection is not human Mesen final acceptance.','Separate reached-state SAVE/reset/LOAD has25,700 uninitialized-read diagnostics; state preservation is verified but this runtime is not clean and diagnostic cause remains unresolved.']
    return report


def trace_rows(path):
    return [line.split('\t')for line in Path(path).read_text().splitlines()]


def recovery(m, predecessor):
    p=m/'12_recovery_port'; c=case(p,allow_diagnostics=True); pre=readj(p/'preflight.json'); job=readj(p/'job.json'); prefix=readj(p/'prefix-result.json'); lineage=readj(p/'input-lineage.json'); result=c['result']; b=ram(p/'final.ram'); before=ram(predecessor['final_ram']['path'])
    need(c['inputs']['state']['sha256']==predecessor['final_mss']['sha256'] and c['inputs']['ram']['sha256']==predecessor['final_ram']['sha256'],'Recovery exact predecessor MSS/RAM')
    need(pre['state_loads']==1 and pre['through']=='port' and not pre['compatibility_switch'] and not pre['helper_executed'] and not pre['helper_adopted'],'Current recovery contract')
    need(lineage['same_candidate'] and lineage['source_rom_sha256']==lineage['target_rom_sha256']==CANDIDATE,'Recovery same ROM lineage')
    need(lineage['state_sha256']==c['inputs']['state']['sha256'] and lineage['ram_sha256']==c['inputs']['ram']['sha256'] and lineage['cpu_sha256']==c['inputs']['cpu']['sha256'],'Recovery bound input digests')
    need(prefix['native_contact']==lineage,'Continuous prefix input binding')
    cpu=readj(p/'input_cpu.json'); need(cpu==job['restore_cpu'],'CPU bound job')
    for k,v in predecessor['result']['restore_cpu'].items():
        need(cpu[k]==v,'Predecessor exact CPU '+k)
    need(prefix['result']=='PASS_CONTINUOUS_NINE_PREFIX' and result['result']=='PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING' and result['visual_review']=='pending','Retained recovery terminal')
    need(result['total_frames']==prefix['frames']+result['frames']==927 and prefix['frames']==516 and result['frames']==411,'Continuous prefix/tail frame counts')
    need(prefix['setup_game_writes']==result['setup_game_writes']==0 and result['continuous'] and result['same_candidate'],'No post-start setup writes')
    need(not any(result[x]for x in ('compatibility_switch','helper_executed','helper_adopted','EF_and_flash_adopted')),'Unadopted mechanisms disabled')
    need(prefix['pumps']==prefix['sweeps']==prefix['nmi']==prefix['rti']==480 and prefix['irq']==0,'Nine body native sweep/NMI counts')
    need(prefix['native47']==108 and prefix['native4a']==9 and prefix['boarding_calls']==prefix['pre_move_calls']==prefix['terrain_suffix_calls']==1,'Native boarding and record initialization')
    need(prefix['logical08']==prefix['sound_requests']==prefix['driver_returns']==prefix['SPC_acceptances']==9,'Nine audio operation/return/acceptance observations')
    need(prefix['lower_music_KON']>0 and prefix['upper_voice_KON']>0,'Observed native music/effect activity')
    need(prefix['grant_writes']==18,'Exactly eighteen native grant byte writes')
    rows=trace_rows(p/'prefix.trace.tsv'); tail=trace_rows(p/'tail.trace.tsv'); tags=[r[2]for r in rows]; tailtags=[r[2]for r in tail]
    need(tags.count('GRANT_BEGIN')==tags.count('EXISTING_TEXT_EXIT_TAIL')==tags.count('CONTINUOUS_PREFIX_HANDOFF')==1,'One grant and one continuous handoff')
    need(tags.index('NINE_HIDDEN_EMPTY_BEFORE_GRANT')<tags.index('GRANT_BEGIN')<tags.index('EXISTING_TEXT_EXIT_TAIL')<tags.index('CONTINUOUS_PREFIX_HANDOFF'),'Delayed grant order')
    actor_rows=[]
    need({a['actor']for a in job['actors']}==set(range(7,16)),'Exactly nine expected actors')
    for a in job['actors']:
        key=str(a['actor']); completion=prefix['actor_completions'][key]; tiles=prefix['actor_tile_writes'][key]
        need(0<completion<=a['update_cap'] and tiles==a['total_tiles'],'Observed actor route bounds')
        need(tags.count('BIRD_EMPTY_'+key)==tags.count('LOGICAL08_'+key)==1,'One completion and transfer per actor')
        actor_rows.append({'actor':a['actor'],'completion_update':completion,'cap':a['update_cap'],'native_tile_writes':tiles,'publication_count':prefix['publication_counts'][key]})
    events=prefix['transfer_events']; need(len(events)==9 and {v['actor']for v in events.values()}==set(range(7,16)),'Nine unique transfer events')
    need(result['ordinary_A_pulses']==result['normal_A_acknowledgments']==1 and result['wait_advanced'],'One native text acknowledgment')
    for tag in ('RETURN_NATIVE12_WAIT','NORMAL_A_ARMED_AFTER_TEXT_WAIT','ONE_NATIVE_A_PULSE_BEGIN','RETURN_NATIVE12_ACK_HELD','NATIVE12_ADVANCED_TO_CLOSE','ACTOR06_NATIVE_RECORD_READY','WEST_NATIVE_DIALOGUE_BRANCH','LATER_DIALOGUE_IMAGE','NATIVE_FINAL_OUTWARD_STEP','ORIGINAL_HARBOR_RECORD_CONDITIONS','ORIGINAL_HARBOR_RECORDS_LOADED'):
        need(tailtags.count(tag)==1,'Required saved native tail observation: '+tag)
    need(tailtags.index('ONE_NATIVE_A_PULSE_BEGIN')<tailtags.index('RETURN_NATIVE12_ACK_HELD')<tailtags.index('NATIVE12_ADVANCED_TO_CLOSE'),'Actual A/ack/next-fetch order')
    need(result['actor_updates']==result['sweeps']==result['nmi']==result['rti']==13,'Actor06 native movement/sweep counts')
    need(result['outward_calls']==result['player_coordinate_writes']==1 and result['new86_requests']==0,'One original outward move; no new effect requests')
    need(result['record_loads']==result['motion_initializations']==result['oam_clears']==1 and result['destination_draws']==26,'Native destination reconstruction counters')
    need(word(b,0x15e0)==result['map']==0x15 and word(b,0x100b)==result['hero']==0x4e42 and b[0x10f9]==result['B8B9']==0x30,'Native port endpoint')
    need(b[0x10fc]==0 and b[0x1ff00:0x1ff12]==bytes(18) and word(b,0x180a)==word(b,0x18f6)==b[0x129b]==0,'Port BF/current context/pending/depth')
    actor06=b[0x1133:0x1135]+b[0x1444:0x1445]+b[0x1463:0x1464]+b[0x1488:0x148a]
    need(actor06.hex()==job['destination_actor06_hex']=='43481112ff00' and b[0x187c]==result['expected_destination_actor_count']==14,'Actual native destination actors')
    ids=[0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9]; granted=b''.join(bytes([i,1])for i in ids)+b'\xff'*(124-18)
    need(bag(before)==b'\xff'*124 and bag(b)==granted,'Exactly nine qty1 grants and no other final bag changes')
    need(b[0x45:0x63]==before[0x45:0x63] and word(b,14)==word(b,16)==999 and all(b[a]==before[a]for a,_,_ in RECIPE),'Player recipe retained through recovery')
    need(boat(before).hex()=='e5061d3010ed' and boat(b).hex()=='e5061b3010ed','Observed six boat bytes before/after native motion')
    need(word(before,0x1702)==result['original_audio_pair']==result['final_audio_pair']==word(b,0x1702),'Observed incoming/final audio pair')
    need(word(before,0x1706)==result['original_audio_cache']==result['final_audio_cache']==word(b,0x1706),'Observed incoming/final audio cache')
    source=(p/'observer.lua').read_text()
    need('rw(0x1702)==audioPair and rw(0x1706)==audioCache' in source and "'AUDIO_PARAMETERS_RESTORED'" in source,'Pinned per-effect pair/cache restore check')
    need(result['native_BGM_calls']==0,'Recorded exit BGM branch coverage changed')
    images=[identity(p/n)for n in ('birds_first_transfer.png','recovery_dialogue.png','actor_ready.png','later_dialogue.png','final.png')]
    visual=readj(m/'visual_review.json')
    need(visual['status']=='ASSISTANT_PIXEL_REVIEW_COMPLETED_NOT_HUMAN_MESEN_ACCEPTANCE' and visual['result_json_untouched'],'Separate parent visual annotation')
    for item in visual['images']:
        identity(p/item['file'],item['sha256'])
    need((m/'source/observe_recovery.lua').read_bytes()==(p/'observer.lua').read_bytes(),'Executed recovery observer matches prepared source')
    c.update({'prefix_result':identity(p/'prefix-result.json'),'prefix_counts':{k:v for k,v in prefix.items()if k not in ('native_contact','actor_completions','actor_tile_writes','publication_counts','transfer_events')},
              'actor_routes':actor_rows,'transfer_events':events,'input_lineage':identity(p/'input-lineage.json'),
              'source_identities':[identity(m/'source'/n)for n in ('prepare_recovery.py','observe_recovery.lua','prepared_source.json')],
              'grant':{'events':1,'native_byte_writes':18,'items':[{'id_hex':f'{i:02X}','quantity':1}for i in ids],'final_bag124_sha256':digest(bag(b)),'outside_grant_inventory_writes_rejected_by_observer':True,'bag_unchanged_through_tail':True},
              'audio':{'logical08':9,'native86_requests':9,'native_driver_returns':9,'SPC_acceptances':9,'lower_music_KON':prefix['lower_music_KON'],'upper_voice_KON':prefix['upper_voice_KON'],
                       'per_effect_pair_and_cache_restoration':'Pinned executed observer checks both captured per-effect values at each of nine native driver returns; no separate per-effect value journal retained.',
                       'incoming_pair_hex':f'{result["original_audio_pair"]:04X}','incoming_cache_hex':f'{result["original_audio_cache"]:04X}','final_pair_hex':f'{result["final_audio_pair"]:04X}','final_cache_hex':f'{result["final_audio_cache"]:04X}',
                       'exit_native_BGM_send_calls':0,'exit_send_cache_branch_exercised':False},
              'port_state':{'BF':b[0x10fc],'map_hex':'0015','hero_hex':'4E42','B8B9_hex':'30','current18_context_zero':True,'pending180A_hex':f'{word(b,0x180a):04X}','pending18F6_hex':f'{word(b,0x18f6):04X}',
                            'depth':b[0x129b],'actor06_hex':actor06.hex(),'destination_actor_count':b[0x187c],'boat6_before_hex':boat(before).hex(),'boat6_after_hex':boat(b).hex(),
                            'VM_slot129C_hex':f'{word(b,0x129c):04X}','VM_bank129E_hex':f'{b[0x129e]:02X}','VM_end129F_hex':f'{word(b,0x129f):04X}','VM_note':'Actual native caller continuation retained; no claim that all VM memory is zero.'},
              'selected_native_trace_rows':['\t'.join(r)for r in rows if r[2]in ('ACTUAL_SAME_CANDIDATE_NATIVE_CONTACT','CURRENT_OUTER_NATIVE_DELEGATION','NINE_HIDDEN_EMPTY_BEFORE_GRANT','GRANT_BEGIN','CONTINUOUS_PREFIX_HANDOFF')]+['\t'.join(r)for r in tail if r[2]in ('ONE_NATIVE_A_PULSE_BEGIN','RETURN_NATIVE12_ACK_HELD','NATIVE12_ADVANCED_TO_CLOSE','ORIGINAL_HARBOR_RECORD_CONDITIONS','ORIGINAL_HARBOR_RECORDS_LOADED','PASS_CONTINUOUS_RETURN_VISUAL_REVIEW_PENDING')],
              'retained_images':images,'parent_visual_annotation':{'identity':identity(m/'visual_review.json'),'status':visual['status'],'observed':visual['observed'],'limit':visual['limit']},'visual_review':{'runtime_label_unchanged':'pending','parent_agent_inspected':['birds_first_transfer.png','recovery_dialogue.png','later_dialogue.png','final.png'],'parent_reported_later_dialogue':'わしのエメラルドをかえせ！！','human_Mesen_final_acceptance':False},
              'scope':'One continuous west-side strengthened prepared-input trajectory. No four-direction or ordinary-strength coverage claim.'})
    return c


def post_return_save(m, predecessor):
    p=m/'13_post_return_save'; c=case(p,allow_diagnostics=True); pre=readj(p/'preflight.json'); result=c['result']; before=ram(predecessor['final_ram']['path']); setup=ram(p/'setup.ram'); final=ram(p/'final.ram')
    need(c['inputs']['state']['sha256']==predecessor['final_mss']['sha256'] and c['inputs']['ram']['sha256']==predecessor['final_ram']['sha256'],'Post-return exact predecessor MSS/RAM')
    need(before==setup,'Post-return initial full WRAM unchanged')
    need(result['saves']==result['save_returns']==1 and result['reset_requested'] and result['title_loads']==4,'Normal SAVE/reset/actual LOAD')
    need(result['awards']==result['stores']==0,'No extra award/store on post-return SAVE/LOAD')
    need(bag(before)==bag(final) and boat(before)==boat(final) and before[0x10f9]==final[0x10f9]==0x30,'Current reached B8=3 inventory/boat LOAD preservation')
    need(before[0x45:0x63]==final[0x45:0x63] and all(before[a]==final[a]for a,_,_ in RECIPE),'Current reached player/equipment LOAD preservation')
    need(final[0x1ff00:0x1ff12]==bytes(18),'LOAD current context cleared')
    s=(p/'final.sram').read_bytes(); need(len(s)==8192 and s==(p/'save_1_return.sram').read_bytes(),'Exact native SAVE SRAM through final LOAD')
    checksum=sum(word(s,a)for a in range(0,0x9fc,2))&65535
    need(checksum==word(s,0x9fc) and s[0x9fe:0xa00]==b'\xcd\xcd','Post-return slot1 checksum')
    need(s[0x8f9]==final[0x10f9] and s[0x81d:0x899]==bag(final) and s[0x815:0x819]+s[0x9b2:0x9b4]==boat(final),'Post-return serialized fields')
    trace=(p/'trace.tsv').read_text().splitlines()
    for tag,count in (('SAVE_ENTRY',1),('SAVE_1_RETURN',1),('CONSOLE_RESET_REQUEST',1)):
        need(sum(line.split('\t')[1]==tag for line in trace)==count,'Post-return native trace '+tag)
    checked=readj(p/'checked.json'); need(checked['result']==result and checked['runtime_diagnostics']==c['diagnostics'] and all(checked['checks'].values()) and checked['native_SRAM_sha256']==digest(s),'Parent retained SAVE checks')
    diagnostic_lines=[line for line in ((p/'stdout.log').read_text()+(p/'stderr.log').read_text()).splitlines()if 'Uninitialized memory read' in line]
    addresses=[re.search(r'\$([0-9A-Fa-f]{6})',line).group(1).upper()for line in diagnostic_lines]
    need(len(addresses)==c['diagnostics']==25700,'Retained post-return diagnostic count')
    banks=Counter(a[:2]for a in addresses)
    diagnostic_summary={'total':len(addresses),'unique_addresses':len(set(addresses)),'bank_counts':dict(sorted(banks.items())),'first_16_addresses':addresses[:16],'last_8_addresses':addresses[-8:],'all_log_lines_preserved_privately':True,'stdout':identity(p/'stdout.log'),'stderr':identity(p/'stderr.log'),'cause':'Unresolved; no per-event/frame attribution established by these logs.'}
    c.update({'parent_checked_identity':identity(p/'checked.json'),'outcome':'STATE_PRESERVATION_VERIFIED_RUNTIME_DIAGNOSTICS_UNRESOLVED','setup_ram':identity(p/'setup.ram'),'full_source_setup_WRAM_equal':True,'saved_SRAM':identity(p/'final.sram'),'native_SAVE_SRAM_unchanged_through_actual_LOAD':True,'slot1_checksum_hex':f'{checksum:04X}',
              'current_route_reached_B8_3_and_nine_qty1_items_preserved':True,'player_equipment_and_boat6_preserved':True,'diagnostic_summary':diagnostic_summary,
              'diagnostic_scope':'This separate post-return SAVE/reset/LOAD case. Do not add its diagnostics to the preceding Magic route or describe the combined suite as clean.',
              'normal_menu_reference':identity(pre['normal_menu_inputs_source'])})
    return c


def diagnostic_classification(root, route, save):
    control=root/'rs1-unit10-magic-save-control'; history=root/'rs1-unit10-magic-save-history'
    summary=readj(control/'control_summary.json'); evidence=readj(control/'control_evidence.json'); saved_check=readj(control/'checked_summary.json')
    need(summary['status']==evidence['status']==saved_check['status']=='BOUNDED_SAME_NATIVE_SAVE_COLD_LOAD_CONTROL_VERIFIED','Cold control saved status')
    checker=identity(control/'source/check_control.py','547e3c8adbddc4081fd61ced416a2eb67c77cd47f35d3517304653893a89cb17')
    verify(summary['evidence']); nested(evidence); nested(summary['roms']); verify(summary['native_saved_SRAM'])
    need(summary['native_saved_SRAM']['sha256']==save['saved_SRAM']['sha256'],'Controls use exact route-native SRAM')
    s=Path(save['saved_SRAM']['path']).read_bytes(); reference=ram(Path(save['source'])/'save_1_return.ram')
    controls=[]; captures={}; roms={}
    for variant in ('candidate','original'):
        d=control/variant; pre=readj(d/'preflight.json'); rt=readj(d/'runtime.json'); result=readj(d/'result.json'); nested(pre['inputs'])
        for name,h in rt['files'].items():
            identity(d/name,h)
        need(rt['exit_code']==0 and rt['timeout'] is False and rt['seconds']<150 and rt['diagnostics']==0,'Bounded control runtime')
        need((d/'stdout.log').read_bytes()==(d/'stderr.log').read_bytes()==b'','Zero emitted control diagnostics')
        need(result['result']=='COLD_LOAD_FIELD' and result['frames']==638 and result['loads']==result['counts']['LOAD']==4,'Actual control native LOADs')
        need(not pre['state_restore'] and not pre['memory_injection'] and pre['setup_mutations']==[],'No control fixture/state injection')
        need((d/'job.lua').read_text()=='return {output="'+str(d)+'",mode="load",frames=850}\n','Exact cold-only control job')
        identity(d/'observer.lua',OBSERVER_HASHES['candidate_cold_load'])
        need(not re.search(r'legacy_(?:victory|escape)|existing_(?:equipment|combat)|fixture',(d/'setup.tsv').read_text()),'No dormant control writer execution')
        need(Path(pre['initial_save_file']['path']).read_bytes()==s and pre['initial_save_file']['sha256']==rt['initial_sram_sha256']==rt['final_save_file_sha256']==digest(s),'Unchanged control SRAM')
        loaded=ram(d/'loaded_4.ram'); final=ram(d/'final.ram'); captures[variant]=(loaded,final)
        need(loaded[0x1000:0x11fc]==s[0x800:0x9fc],'Control actual LOAD restores entire native event508')
        case_evidence=evidence['cases'][variant]
        for name,span in case_evidence['saved_protected_spans'].items():
            lo,hi=map(lambda x:int(x,16),span['range_hex'])
            need(span['loaded_equal'] and span['field_equal'] and loaded[lo:hi]==final[lo:hi]==reference[lo:hi] and digest(reference[lo:hi])==span['reference_sha256'],'Protected control native field '+name)
        need(final[0x10f9]==0x30 and word(final,0x15e0)==0x15 and word(final,0x100b)==0x4e42 and bag(final)==bag(reference),'Control port/bag state')
        need(result==case_evidence['result'] and saved_check['cases'][variant]['frames']==summary['results'][variant]['frames']==638 and saved_check['cases'][variant]['diagnostics']==0,'Saved verifier/result comparison')
        rows=[]
        for row in trace_rows(d/'trace.tsv'):
            rows.append({'frame':int(row[0]),'tag':row[1],**dict(x.split('=',1)for x in row[2:])})
        loads=[r for r in rows if r['tag']=='LOAD']; returns=[r for r in rows if r['tag'].startswith('LOAD_RETURN_')]
        need(len(loads)==len(returns)==4 and [int(r['a'],16)&3 for r in loads]==[0,1,2,0],'Three previews and actual slot1 LOAD')
        need(all(r['pc']=='00:8797' and r['sp']=='1F15'for r in loads) and all(r['pc']=='00:C8B4' and r['sp']=='1F17'for r in returns),'Native LOAD caller/return')
        controls.append({'variant':variant,'rom':verify(pre['inputs']['rom']),'runtime':identity(d/'runtime.json'),'result':identity(d/'result.json'),'frames':638,'diagnostics':0,'runtime_artifacts_verified':len(rt['files']),'LOAD_slots':[0,1,2,0],
                         'native_event508_restored':True,'protected_saved_spans_equal':True,'SRAM_unchanged':True,'endpoint':facts(final)})
        roms[variant]=Path(pre['inputs']['rom']['path']).read_bytes()
    for name in ('loaded_4.png','final.png'):
        need((control/'candidate'/name).read_bytes()==(control/'original'/name).read_bytes(),'Identical saved control screenshot')
        need(digest((control/'candidate'/name).read_bytes())==summary['PNG_pairs_byte_identical'][name]['candidate_sha256']==saved_check['screenshot_comparison'][name]['candidate_sha256'],'Saved screenshot comparison')
    h=readj(history/'classification.json'); d=history/'candidate'; pre=readj(d/'preflight.json'); rt=readj(d/'runtime.json'); result=readj(d/'result.json')
    need(h['preflight']==pre and h['runtime']==rt and h['result']==result,'History classification source binding')
    nested(pre['inputs'])
    for name,value in rt['files'].items():
        identity(d/name,value)
    need(rt['exit_code']==0 and rt['timeout'] is False and rt['diagnostics']==0 and (d/'stdout.log').read_bytes()==(d/'stderr.log').read_bytes()==b'','History bounded runtime')
    need(result['frames']==5 and result['first_sample_reads']==12 and result['game_value_writes']==result['input_pulses']==0,'Five-frame sampled observation only')
    need(pre['inputs']['state']['sha256']==route['final_mss']['sha256'] and pre['inputs']['ram']['sha256']==route['final_ram']['sha256'],'History exact current port lineage')
    obs=Path(pre['inputs']['observer']['path']); identity(obs,'e12f159af98145e5814b906b5d04aabb48f6fd7245d6b8885059c0b6c94890b1')
    src=obs.read_text(); need('emu.write' not in src and 'emu.setState' not in src and set(re.findall(r'emu\.(\w+)\s*\(',src))<=READ_APIS,'History observer read/input APIs only')
    events=trace_rows(d/'events.tsv'); first=[r for r in events if r[0]=='FIRST_READ']; after=[r for r in events if r[:2]==['COUNTER','AFTER_LOAD']]
    need(len(first)==12 and len(after)==16 and all(r[4:6]==['0','0']for r in after),'Selected post-restore zero counters')
    diagnostic_addresses=set(re.findall(r'Uninitialized memory read: \$([0-9A-Fa-f]{6})',(Path(save['source'])/'stdout.log').read_text()))
    for row,known in zip(first,h['first_reads']):
        offset=int(row[3],16); address=f'{offset:06X}' if offset<0x10000 else f'{0x7e0000+offset:06X}'
        need(int(row[2])==known['frame'] and row[3]==known['offset'] and int(row[7])==known['post_read_count']==1 and int(row[8])==known['write_count']==0 and row[5]==known['callback_cpu_pc'] and address in diagnostic_addresses,'Actual selected WC0 native read')
        need((None if row[4]=='000000'else row[4])==known['last_observed_exec_pc'],'Do not relabel callback PC as instruction start')
    pcs=readj(d/'executed_pcs.json'); need(len(pcs)==len(set(pcs))==h['unique_observed_PC_windows']==1209,'Exact observed instruction PC inventory')
    for pc in pcs+[0x01c0da]:
        need((pc&0xffff)>=0x8000,'Observed opcode window must map to LoROM')
        offset=((pc>>16)&0x7f)*0x8000+(pc&0x7fff)
        need(roms['candidate'][offset:offset+4]==roms['original'][offset:offset+4] and len(roms['original'][offset:offset+4])==4,'Observed four-byte opcode window equality')
    need(h['entry_PC_checked_separately']=='01C0DA' and h['all_observed_and_entry_opcode4_windows_equal_original'],'History saved opcode claim')
    return {'status':'BOUNDED_CLASSIFICATION_ONLY_25700_DIAGNOSTICS_UNRESOLVED',
            'same_SRAM_cold_LOAD_control':{'summary':identity(control/'control_summary.json'),'saved_verifier_output':identity(control/'checked_summary.json'),'saved_verifier_evidence':identity(control/'control_evidence.json'),'saved_verifier_source':checker,
                                         'source_verifier_execution_in_this_recheck':False,'method':'Required hashes, runtime journals, actual508-byte LOAD and protected saved spans, native LOAD traces and paired PNG bytes independently rechecked without executing the source report writer.',
                                         'runs':controls,'paired_harbor_images_identical':True,'same_native_SRAM':save['saved_SRAM'],'static_prelaunch_failure':identity(control/'prelaunch_failure.json'),'limits':summary['limits']},
            'native_read_metadata_sample':{'classification':identity(history/'classification.json'),'runtime':identity(d/'runtime.json'),'result':identity(d/'result.json'),'observer':identity(obs),'events':identity(d/'events.tsv'),'executed_PC_inventory':identity(d/'executed_pcs.json'),
                                           'frames':5,'diagnostics':0,'input_pulses':0,'observer_game_value_writes':0,'selected_WC0_first_reads':12,'selected_offsets':[x['offset']for x in h['first_reads']],'all_selected_in_prior_diagnostics':True,
                                           'observed_PC_opcode4_windows_equal_original':1209,'entry_PC_checked_separately':'01C0DA','private_detector_enable_gate_sampled':False,'limits':h['limitations']},
            'conclusion':'Same native SRAM loads successfully in fresh candidate and original cold boots. A five-frame current-port restore has12 selected native reads with writeCount0 and original-identical observed opcode windows. Neither establishes the cause or harmlessness of all25700 warnings. No matched original SAVE/reset-after-restore control or normalLOAD-to-SAVE/reset pair is established.'}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root',type=Path,default=PUB.parent)
    parser.add_argument('--output-root',type=Path,default=PUB/'research/evidence')
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--prefix-only',action='store_true')
    args=parser.parse_args()
    need(not args.prefix_only or args.output_root.resolve()!=(PUB/'research/evidence').resolve(),'Do not freeze incomplete prefix at publication destination')
    report=build(args.source_root.resolve(),args.prefix_only); data=encode(report); destination=args.output_root/NAME
    if args.write:
        args.output_root.mkdir(parents=True,exist_ok=True); destination.write_bytes(data)
    else:
        need(destination.read_bytes()==data,'Published evidence differs: '+str(destination))
    print(json.dumps({'status':report['status'],'file':str(destination),'bytes':len(data),'sha256':digest(data),'segments':len(report['chronological_order']),'emulator_launches':0,'whole_release_PASS':False},sort_keys=True))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,TypeError) as e:
        print(json.dumps({'status':'FAIL_CLOSED','error':str(e)},sort_keys=True),file=sys.stderr);sys.exit(1)
