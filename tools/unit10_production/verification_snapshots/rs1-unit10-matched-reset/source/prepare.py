"""Prepare exactly one fresh original and one fresh candidate continuous run."""
from pathlib import Path
import hashlib,json,shutil,subprocess
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT.parent
OLD=WORK/'rs1-unit10-magic-save-control'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ident(p):return dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size)
def need(x,m):
    if not x:raise ValueError(m)
def write(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
SPANS={'HP_maxHP':[0xe,0x12],'stats':[0x16,0x26],'equipment30':[0x45,0x63],'gold':[0x1006,0x1008],'position':[0x100b,0x100d],'boat_primary4':[0x1015,0x1019],'bag124':[0x101d,0x1099],'event_flags66':[0x10bc,0x10fe],'battle_count':[0x1125,0x1127],'party_count':[0x119d,0x119e],'boat_secondary2':[0x11b2,0x11b4]}
def main():
    old={v:json.loads((OLD/v/'preflight.json').read_text())for v in ['original','candidate']}
    for v,p in old.items():
        for k in ['rom','core','runner','sram']:
            a=p['inputs'][k];need(sha(Path(a['path']))==a['sha256'],'Pinned '+v+'/'+k)
    inputs={k:old['original']['inputs'][k]for k in ['core','runner','sram']}
    roms={v:old[v]['inputs']['rom']for v in old}
    o=Path(roms['original']['path']).read_bytes();c=Path(roms['candidate']['path']).read_bytes()
    previous=json.loads((OLD/'compatibility.json').read_text());need(all(previous['checks'].values()),'Prior LOAD compatibility')
    checks={'SAVE_body_8652_8796_equal':o[0x652:0x797]==c[0x652:0x797],
      'SAVE_dispatch_8012_JMP8652':o[0x12:0x15]==c[0x12:0x15]==bytes.fromhex('4c5286'),
      'SAVE_call_C8A3_JSR8012':o[0x48a3:0x48a6]==c[0x48a3:0x48a6]==bytes.fromhex('201280'),
      'SAVE_and_LOAD_common_caller_C880_C900':o[0x4880:0x4900]==c[0x4880:0x4900]}
    need(all(checks.values()),'Native SAVE compatibility')
    ref=WORK/'rs1-unit10-magic-strengthened/13_post_return_save/save_1_return.ram';reference=ref.read_bytes()
    need(len(reference)==0x20000,'Reference RAM size')
    observer=ROOT/'source/observer.lua';subprocess.run(['texluac','-p',str(observer)],check=True)
    text=observer.read_text()
    need(not any(t in text for t in ['emu.loadSavestate','emu.write','emu.setState','cfg.state','cfg.fixture']),'Minimal read-only observer')
    menu=[[30,32,'y'],[180,182,'right'],[240,242,'a'],[420,422,'a'],[480,482,'a'],[540,542,'a'],[600,602,'b'],[660,662,'b']]
    samples=[0x1f15,0x1f16,0x1f17,0x1f18,0x18fd,0x1804,0x10010,0x10208,0x19a0,0x1686,0x16c0,0x1600,0x101d,0x101e,0x102b,0x102c]
    provenance={n:ident(p)for n,p in {'prior_compatibility':OLD/'compatibility.json','prior_cold_result':OLD/'original/result.json','prior_save_job':WORK/'rs1-unit10-magic-strengthened/13_post_return_save/job.lua','prior_save_result':WORK/'rs1-unit10-magic-strengthened/13_post_return_save/result.json','logger_semantics':Path('/workspace/shared/rs1-unit10-logger-semantics/public/logger_evidence.json'),'selected_MSS_history':WORK/'rs1-unit10-magic-save-history/classification.json','reference_ram':ref}.items()}
    plan=dict(status='PINNED_TWO_RUN_CONTINUOUS_CONTROL',order=['original','candidate'],launches_authorized=2,state_restores=0,game_value_writes=0,setup_mutations=[],observer_corrections_allowed=1,cap_extensions_allowed=0,inputs=inputs,roms=roms,checks=checks,prior_LOAD_checks=previous['checks'],provenance=provenance,protected_spans=SPANS,menu_inputs=menu,samples=samples,frames_cap=2400,seconds_cap=360,phase_frames={'cold':850,'menu':800,'reboot':750},phase_seconds={'cold':130,'menu':130,'reboot':130},expected_flow_frames=1940,cap_basis='Proven cold actual LOAD plus 180-frame settle is 638 frames; proven menu SAVE/reset/actual LOAD plus 95-frame settle is 1302 frames. Sum expected 1940. Fixed per-phase and overall headroom, never extended.',stop_conditions=['Protected game mismatch','Unexpected LOAD/SAVE slot/order/ABI or SRAM writer','Incomplete menu route','Per-phase or overall frame/time limit','Unexpected candidate-specific pair difference'],counter_scope='Read/write count and callback CPU PC only at selected addresses. No direct sampling of private detector enable gate. Zero diagnostics is not proof of initialized game values.')
    write(ROOT/'plan.json',plan)
    for v in plan['order']:
        d=ROOT/v;need(not (d/'launch.once').exists(),'Never reprepare launched case');d.mkdir(exist_ok=True);save=d/'home/Saves';save.mkdir(parents=True,exist_ok=True)
        rom=Path(roms[v]['path']);target=save/(rom.stem+'.srm');shutil.copyfile(inputs['sram']['path'],target)
        shutil.copyfile(observer,d/'observer.lua')
        protected='{'+','.join('{'+str(a)+','+json.dumps(reference[a:z].hex().upper())+','+json.dumps(n)+'}'for n,(a,z)in SPANS.items())+'}'
        def lua(x):
            if isinstance(x,list):return '{'+','.join(lua(v)for v in x)+'}'
            if isinstance(x,dict):return '{'+','.join(k+'='+lua(v)for k,v in x.items())+'}'
            return json.dumps(x)
        job='return {output='+json.dumps(str(d))+',frames=2400,seconds=360,phase_frames='+lua(plan['phase_frames'])+',phase_seconds='+lua(plan['phase_seconds'])+',menu_inputs='+lua(menu)+',samples='+lua(samples)+',protected='+protected+'}\n'
        (d/'job.lua').write_text(job);subprocess.run(['texluac','-p',str(d/'job.lua')],check=True)
        write(d/'preflight.json',dict(inputs=inputs|{'rom':roms[v],'observer':ident(d/'observer.lua'),'job':ident(d/'job.lua'),'plan':ident(ROOT/'plan.json'),'runner_source':ident(ROOT/'source/run.py'),'reference_ram':ident(ref)},variant=v,initial_save_file=ident(target),cold_boot=True,state_restore=False,memory_injection=False,setup_mutations=[],frames_cap=2400,seconds_cap=360))
    print(json.dumps(dict(status=plan['status'],checks=checks,expected_frames=1940)))
if __name__=='__main__':main()
