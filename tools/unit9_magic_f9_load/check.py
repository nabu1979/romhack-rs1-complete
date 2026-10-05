#!/usr/bin/env python3
"""Check the saved single-run native LOAD/graphics evidence without replay."""
import argparse, hashlib, json, re
from pathlib import Path
from run import PINS, ASSET

def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def check(d):
    ids=json.loads((d/'identity.json').read_text());r=json.loads((d/'result.json').read_text())
    need(ids['exit_code']==0,'process exit')
    for k,h in PINS.items():need(ids['inputs'][k]['sha256']==h,k+' pin')
    for k,v in ids['inputs'].items():need(sha(Path(v['path']).read_bytes())==v['sha256'],k+' current input')
    for n,h in ids['source'].items():need(sha((d/n).read_bytes())==h,n+' source')
    for n,h in ids['artifacts'].items():need(sha((d/n).read_bytes())==h,n+' artifact')
    need(ids['caps']==dict(frames=750,post_load_frames=180,runner_seconds=120,process_seconds=130),'finite caps')
    need(r['result']=='NATIVE_TITLE_LOAD_F9_ASSET_PASS','native result')
    need(r['loads']==r['load_returns']==4 and r['post_load_frames']==180 and r['frames']<=750,'four LOAD boundaries and ending')
    for k in ['map_calls','group_loads','target_descriptors','target_mvn_entries','transfers','transfer_returns']:need(r[k]==1,k)
    for k in ['menu_calls','sram_writes','saves','observer_game_writes']:need(r[k]==0,k)
    need(r['map']&0xff==0xf9 and r['position']==0x4a75 and r['B8B9']==0x2d,'loaded location/stage')
    observer=(d/'observer.lua').read_text()
    for forbidden in ['emu.write','emu.setState','emu.loadSavestate','emu.reset']:need(forbidden not in observer,'read-only observer '+forbidden)
    need('0x01d1c0' in observer and '0x01d1c1' not in observer,'MVN instruction boundary')
    original=Path(ids['inputs']['original']['path']).read_bytes();rom=(d/'probe.sfc').read_bytes()
    need(sha(rom)==PINS['rom'] and rom[0xcfc94:0xcfc96]==bytes.fromhex('b506'),'unchanged ROM/descriptor')
    asset=original[0x6ea00:0x6ec00];need(sha(asset)==ASSET and rom[0x6ea00:0x6ec00]==asset,'original asset')
    sram=Path(ids['inputs']['sram']['path']).read_bytes()
    for n in ['initial','actual_load_entry','actual_load_return','before_transfer','after_transfer','final']:need((d/(n+'.sram')).read_bytes()==sram,n+' unchanged SRAM')
    need((d/'home/Saves/probe.srm').read_bytes()==sram,'native SRAM backing file')
    before=(d/'actual_load_entry.ram').read_bytes();loaded=(d/'actual_load_return.ram').read_bytes();final=(d/'final.ram').read_bytes()
    need(before[0x15e0:0x15e2]==loaded[0x15e0:0x15e2]==bytes(2),'actual LOAD precedes map rebuild')
    need(loaded[0x1000:0x11fc]==sram[0x800:0x9fc],'native restored persistent block')
    need(final[0x15e0]==0xf9 and final[0x100b:0x100d]==bytes.fromhex('754a') and final[0x10f9]==0x2d,'final native F9 rebuild')
    need(final[0x1015:0x1019]==bytes.fromhex('f4003056'),'historical parked record preserved, not normalized')
    for n in ['before_transfer','after_transfer','final']:need((d/(n+'.ram')).read_bytes()[0x1c000:0x1c200]==asset,n+' staging512')
    for n in ['after_transfer','final']:need((d/(n+'.vram')).read_bytes()[0xe000:0xe200]==asset,n+' VRAM512')
    rows=[line.split('\t') for line in (d/'trace.tsv').read_text().splitlines()]
    tags=[row[1] for row in rows]
    order=['LOAD_4_RETURN','MAP_GFX_CALL','GROUP_GFX_LOAD','GROUP18_TYPE0A_DESCRIPTOR','TYPE0A_MVN_INSTRUCTION_START','VRAM_TRANSFER','VRAM_TRANSFER_RETURN']
    need([tags.index(x)for x in order]==sorted(tags.index(x)for x in order),'native map execution order')
    for i,expected in enumerate(['0000','0001','0002','0E00'],1):
        row=next(row for row in rows if row[1]==f'LOAD_{i}_ENTRY');need('a='+expected in row,f'LOAD {i} preview/actual selector')
    log=(d/'runner.log').read_text()
    need(not any(x in log for x in ['LuaException','stack traceback','Script failed','F9_LOAD_']),'observer errors')
    need(ids['diagnostics']==log.count('Uninitialized memory read'),'diagnostic count')
    return dict(status=r['result'],runtime=r,diagnostics=ids['diagnostics'],inputs={k:{p:v[p]for p in ['bytes','sha256']}for k,v in ids['inputs'].items()},source=ids['source'],caps=ids['caps'],native_anchors=ids['native_anchors'],artifacts=ids['artifacts'],asset_sha256=ASSET,provenance='Old 2cc40a6f fixture: historical artificial acceptance endpoint, native conversation normalization, native slot1 SAVE; B8B9=2D, parked F4003056. This is current-ROM cold boot from unchanged SRAM, without old MSS reuse.',limits=['Asset-loader prerequisite only. Sleeping actors/Mage appearance is not accepted as correct revisit behavior.','No Unit7 refusal/revisit filter change, fresh story lineage, neighboring-map entry, standing-scene replay, overall Unit9 PASS or Unit10 approval.','Prior menu D1C1 callback was an operand-byte watch; this test observes instruction start D1C0. Prior menu pixel/RAM findings remain valid.'])

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=check(a.run.resolve())
    report['portable_source']={n:sha(Path(__file__).with_name(n).read_bytes())for n in ['run.py','check.py','observer.lua']}
    a.output.write_text(json.dumps(report,indent=2)+'\n');print(report['status'],report['runtime']['frames'],'frames',report['diagnostics'],'diagnostics')
