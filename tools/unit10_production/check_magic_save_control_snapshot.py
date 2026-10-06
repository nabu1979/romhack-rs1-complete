"""Read-only evidence check; never invokes the emulator or publishes private dumps."""
from pathlib import Path
from collections import Counter
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1];SOURCE=ROOT.parent/'rs1-unit10-magic-strengthened/13_post_return_save'
def digest(b):return hashlib.sha256(b).hexdigest()
def identity(p):return dict(path=str(p),bytes=p.stat().st_size,sha256=digest(p.read_bytes()))
def readj(p):return json.loads(p.read_text())
def need(x,m):
    if not x:raise ValueError(m)
def w(b,a):return int.from_bytes(b[a:a+2],'little')
def fields(b):
    need(len(b)==0x20000,'Full WRAM')
    bag=b[0x101d:0x1099]
    return dict(B8B9_hex=f'{b[0x10f9]:02X}',B8=b[0x10f9]>>4,B9=b[0x10f9]&15,bag124_sha256=digest(bag),items=[dict(slot=i,id_hex=f'{bag[2*i]:02X}',quantity=bag[2*i+1])for i in range(62)if bag[2*i]!=255],equipment30_sha256=digest(b[0x45:0x63]),HP=w(b,0xe),max_HP=w(b,0x10),field_stats16_sha256=digest(b[0x16:0x26]),four_strengthened_stats=[b[a]for a in [0x16,0x18,0x1e,0x20]],weapon_id=b[0x53],weapon_proficiency=b[0x54],boat6_hex=(b[0x1015:0x1019]+b[0x11b2:0x11b4]).hex(),map_hex=f'{w(b,0x15e0):04X}',position_hex=f'{w(b,0x100b):04X}',transient18_zero=b[0x1ff00:0x1ff12]==bytes(18),transient66_zero=b[0x1ff00:0x1ff42]==bytes(66),depth=b[0x129b],mode=b[0x1684],party_count=b[0x119d],gold=w(b,0x1006),battle_count=w(b,0x1125))
def rows(p):
    out=[]
    for line in p.read_text().splitlines():
        q=line.split('\t');out.append(dict(frame=int(q[0]),tag=q[1],**dict(x.split('=',1)for x in q[2:])))
    return out
# Persisted game-state spans, not dynamic VM, display buffers, or uninitialized RAM.
SPANS={'HP_maxHP':[0xe,0x12],'stats':[0x16,0x26],'equipment30':[0x45,0x63],'position':[0x100b,0x100d],'boat_primary4':[0x1015,0x1019],'bag124':[0x101d,0x1099],'event_flags66':[0x10bc,0x10fe],'battle_count':[0x1125,0x1127],'party_count':[0x119d,0x119e],'boat_secondary2':[0x11b2,0x11b4]}
def main():
    compatibility=readj(ROOT/'compatibility.json');need(compatibility['status']=='NATIVE_LOAD_HOOK_COMPATIBLE'and all(compatibility['checks'].values()),'Static preflight')
    s=(SOURCE/'final.sram').read_bytes();reference=(SOURCE/'save_1_return.ram').read_bytes()
    need(digest(s)=='80ddd73d546f3c3215c32c611c12ee5c30d49a94f69e66f0c2b852f7b71e3985','New native save')
    cases={};captures={}
    for variant in ['candidate','original']:
        d=ROOT/variant;pre=readj(d/'preflight.json');rt=readj(d/'runtime.json');r=readj(d/'result.json')
        for k,v in pre['inputs'].items():need(digest(Path(v['path']).read_bytes())==v['sha256'],'Pinned input '+variant+'/'+k)
        for name,h in rt['files'].items():need(digest((d/name).read_bytes())==h,'Runtime identity '+variant+'/'+name)
        need(not pre['state_restore']and not pre['memory_injection']and not pre['setup_mutations'],'No state/value mutation')
        need((d/'job.lua').read_text()=='return {output="'+str(d)+'",mode="load",frames=850}\n','Pinned literal mode')
        need(r['result']=='COLD_LOAD_FIELD'and r['frames']<=850 and r['loads']==r['counts']['LOAD']==4,'Four native LOADs and actual field')
        need(rt['exit_code']==0 and not rt['timeout']and rt['seconds']<150,'Bounded successful runtime')
        save=Path(pre['initial_save_file']['path']);need(save.name==Path(pre['inputs']['rom']['path']).stem+'.srm','Correct per-ROM save name')
        need(pre['initial_save_file']['sha256']==digest(s)==rt['initial_sram_sha256'],'Same initial SRAM')
        need(save.read_bytes()==s and rt['final_save_file_sha256']==digest(s),'SRAM unchanged')
        tr=rows(d/'trace.tsv');load=[x for x in tr if x['tag']=='LOAD'];returns=[x for x in tr if x['tag'].startswith('LOAD_RETURN_')]
        need(len(load)==len(returns)==4 and [x['tag']for x in returns]==['LOAD_RETURN_'+str(n)for n in range(1,5)],'Four matched returns')
        need(all(x['pc']=='00:8797'and x['sp']=='1F15'for x in load),'Native hook stack')
        need(all(x['pc']=='00:C8B4'and x['sp']=='1F17'for x in returns),'Native dispatch RTS return')
        need([int(x['a'],16)&3 for x in load]==[0,1,2,0],'Three file previews then actual slot1')
        loaded=(d/'loaded_4.ram').read_bytes();final=(d/'final.ram').read_bytes();captures[variant]=dict(loaded=loaded,final=final)
        need(loaded[0x1000:0x11fc]==s[0x800:0x9fc],'Entire 508-byte native event block restored from SRAM')
        protected={label:dict(range_hex=[f'{a:05X}',f'{z:05X}'],reference_sha256=digest(reference[a:z]),loaded_equal=loaded[a:z]==reference[a:z],field_equal=final[a:z]==reference[a:z])for label,(a,z)in SPANS.items()}
        need(all(x['loaded_equal']and x['field_equal']for x in protected.values()),'Native saved protected fields '+variant)
        need(final[0x10f9]==0x30 and w(final,0x15e0)==w(reference,0x15e0)==0x15 and w(final,0x100b)==0x4e42,'Port actual field')
        need(s[0x8f9]==final[0x10f9]and s[0x81d:0x899]==final[0x101d:0x1099]and s[0x815:0x819]+s[0x9b2:0x9b4]==final[0x1015:0x1019]+final[0x11b2:0x11b4],'Direct SRAM serialized fields')
        log=(d/'stdout.log').read_text()+(d/'stderr.log').read_text();diag=re.findall(r'Uninitialized memory read: \$([0-9A-Fa-f]{6})',log)
        need(len(diag)==rt['diagnostics']and len(set(diag))==rt['unique_diagnostic_addresses'],'Actual diagnostic count')
        need(not re.search(r'legacy_(?:victory|escape)|existing_(?:equipment|combat)|fixture', (d/'setup.tsv').read_text()),'No dormant fixture execution')
        cases[variant]=dict(result=r,runtime={k:rt[k]for k in ['exit_code','timeout','seconds','diagnostics','unique_diagnostic_addresses','first_diagnostic_addresses']},LOAD_slots=[0,1,2,0],LOAD_entry_frames=[x['frame']for x in load],LOAD_return_frames=[x['frame']for x in returns],actual_LOAD_return=returns[-1],loaded=fields(loaded),field=fields(final),saved_protected_spans=protected,loaded_native_event_block508_equals_SRAM=True,unchanged_sram=True,artifacts={n:identity(d/n)for n in ['preflight.json','observer.lua','job.lua','launch.once','runtime.json','result.json','trace.tsv','setup.tsv','stdout.log','stderr.log','loaded_4.ram','final.ram','loaded_4.png','final.png']})
    image_comp={n:dict(byte_equal=(ROOT/'candidate'/n).read_bytes()==(ROOT/'original'/n).read_bytes(),candidate_sha256=digest((ROOT/'candidate'/n).read_bytes()),original_sha256=digest((ROOT/'original'/n).read_bytes()))for n in ['loaded_4.png','final.png']}
    pair={stage:{k:a[x:z]==b[x:z]for k,(x,z)in SPANS.items()}for stage in ['loaded','final']for a,b in [(captures['candidate'][stage],captures['original'][stage])]}
    need(all(all(v.values())for v in pair.values()),'Paired protected RAM')
    prior=(SOURCE/'stdout.log').read_text()+(SOURCE/'stderr.log').read_text();prior_addr=re.findall(r'Uninitialized memory read: \$([0-9A-Fa-f]{6})',prior)
    report=dict(status='BOUNDED_SAME_NATIVE_SAVE_COLD_LOAD_CONTROL_VERIFIED',launches=2,emulator_observer_corrections=0,static_prelaunch_failure_retained=identity(ROOT/'prelaunch_failure.json'),frames_cap_each=850,seconds_cap_each=150,compatibility=identity(ROOT/'compatibility.json'),saved_sram=identity(SOURCE/'final.sram'),reference_saved_RAM=identity(SOURCE/'save_1_return.ram'),source={p.name:identity(p)for p in sorted((ROOT/'source').iterdir())if p.is_file()},cases=cases,paired_protected_RAM_equal=pair,screenshot_comparison=image_comp,prior_restored_continuation_SAVE_reset_LOAD_diagnostics=dict(total=len(prior_addr),unique_addresses=len(set(prior_addr)),first_16=prior_addr[:16]),limits=['Cold boot comparison only; not a matched original native SAVE or original reset-after-savestate control.','No fixture, state restore, memory injection, or game-value mutation. Original source observer retains inactive fixture/state branches; exact jobs omit them and mode=load disables conversation/combat input.','Protected initialized game state and SRAM are compared. Whole random/uninitialized WRAM equality is neither required nor asserted.','Diagnostic 0 does not establish all first reads initialized or explain all 25700 prior diagnostic events. No final adoption claim.','Visual screenshot review is recorded separately; this check does not assert human emulator acceptance.'])
    out=ROOT/'control_evidence.json';out.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],cases={k:dict(frames=v['result']['frames'],diagnostics=v['runtime']['diagnostics'],fields=v['field'])for k,v in cases.items()},screenshot_comparison=image_comp,prior_diagnostics=report['prior_restored_continuation_SAVE_reset_LOAD_diagnostics']),indent=2))
if __name__=='__main__':main()
