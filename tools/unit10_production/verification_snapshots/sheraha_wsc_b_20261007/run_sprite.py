#!/usr/bin/env python3
"""Input-only pre-conversation -> fresh battle sprite proof, no game writes."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, time
from PIL import Image
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
RUNTIME=Path('/workspace/shared/rs1-private-continuation/RS1_PRIVATE_HANDOFF_DOTS_2026-10-04/runtime')
SAVEFIX=BASE/'rs1-personal-sheraha-savefix-v2'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def lua(v):
    if isinstance(v,dict): return '{'+','.join('['+lua(str(k))+']='+lua(x) for k,x in v.items())+'}'
    if isinstance(v,list): return '{'+','.join(map(lua,v))+'}'
    if isinstance(v,str): return json.dumps(v)
    if v is None:return 'nil'
    if isinstance(v,bool):return str(v).lower()
    return str(v)
def obs():
    text=(ROOT/'probe_base.lua').read_text()
    # Prohibit all optional combat fixture mutation in this read-only harness.
    begin=text.index('local function fixture_write(')
    end=text.index('local firstreads=',begin)
    text=text[:begin]+"local function fixture_write()error('No fixture writes permitted')end\nlocal function fixture_word()error('No fixture writes permitted')end\n"+text[end:]
    text=text.replace("loaded=0;phase='run'", "loaded=-130;phase='run'")
    text=text.replace("log('SAME_ROM_CONTINUATION')", "log('PRE_CONVERSATION_MSS_RESTORE')")
    extension=(ROOT/'sprite_observer.lua').read_text()
    text=text.replace('local function snap(n)\n',extension+'\nlocal function snap(n)\n sprite_snap(n)\n')
    text=text.replace("local function flush()file('trace.tsv'", "local function flush()sprite_flush();file('trace.tsv'")
    text=text.replace("talk=frame;log('FRONT_A')", "talk=frame;log('FRONT_A');phase='pending';later(function()snap('before_conversation');flush();phase='run'end)")
    text=text.replace("frame-battle>=180 then reason='OWNED_BATTLE_STARTED'", "frame-battle>=(cfg.battle_frames or 180) then reason='OWNED_BATTLE_STARTED'")
    assert 'emu.write' not in text
    return text

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--rom',type=Path,required=True)
    p.add_argument('--build',type=Path)
    p.add_argument('--name',required=True)
    p.add_argument('--cold',action='store_true')
    p.add_argument('--state',type=Path,help='Explicit same-ROM before-conversation state; default is delivered savefix-v2 state')
    p.add_argument('--image-offset',type=lambda x:int(x,0),default=0x111000)
    p.add_argument('--image-bytes',type=lambda x:int(x,0),default=0x1500)
    p.add_argument('--width-tiles',type=int,default=12)
    p.add_argument('--height-tiles',type=int,default=14)
    p.add_argument('--frames',type=int,default=1900)
    p.add_argument('--battle-frames',type=int,default=180)
    p.add_argument('--timeout',type=int,default=240)
    a=p.parse_args();a.rom=a.rom.resolve();build=a.build or a.rom.with_name('build.json')
    d=ROOT/a.name;d.mkdir(exist_ok=False);(d/'home/Saves').mkdir(parents=True)
    sram=SAVEFIX/'delivery/RS1_Complete_Sheraha_Trial.srm'
    shutil.copyfile(sram,d/'home/Saves'/f'{a.rom.stem}.srm')
    cfg=dict(mode='accept',frames=a.frames,battle_frames=a.battle_frames,original=False,output=str(d),image_offset=a.image_offset,image_bytes=a.image_bytes,width_tiles=a.width_tiles,height_tiles=a.height_tiles)
    if not a.cold:cfg['state']=str((a.state or SAVEFIX/'delivery/RS1_Complete_Sheraha_Trial_Before_Sheryl_SaveFix_v2.mss').resolve())
    if build.exists():
        m=json.loads(build.read_text());l=m.get('labels',{}).get('outer',{})
        cfg['hooks']={0x210000+l[n]:t for n,t in [('conversation_return','CONVERSATION_RETURN'),('private_call','PRIVATE_CALL'),('private_return','PRIVATE_RETURN')] if n in l}
    (d/'job.lua').write_text('return '+lua(cfg))
    (d/'observer.lua').write_text(obs())
    inputs={'rom':a.rom,'sram':sram,'core':RUNTIME/'MesenCore.so','runner':RUNTIME/'mesen_sfc_input_runner','observer':d/'observer.lua','job':d/'job.lua'}
    if not a.cold:inputs['pre_conversation_state']=Path(cfg['state'])
    inp={k:{'path':str(v),'sha256':sha(v)} for k,v in inputs.items()}
    (d/'preflight.json').write_text(json.dumps({'inputs':inp,'config':cfg,'mutation':'None. Only native controller inputs; pre-conversation MSS restore or cold SRAM load. Read-only memory callbacks.'},indent=2))
    subprocess.run(['texluac','-p',str(d/'observer.lua')],check=True)
    env=os.environ|dict(LD_LIBRARY_PATH=str(RUNTIME),RS1_MESEN_HOME=str(d/'home'),RS1_UNIT10_JOB=str(d/'job.lua'))
    start=time.monotonic()
    try:
        q=subprocess.run([str(RUNTIME/'mesen_sfc_input_runner'),str(a.rom),str(d/'observer.lua'),str(a.timeout)],env=env,capture_output=True,timeout=a.timeout+15);out,err,rc=q.stdout,q.stderr,q.returncode
    except subprocess.TimeoutExpired as e:out,err,rc=e.stdout or b'',e.stderr or b'',124
    (d/'stdout.log').write_bytes(out);(d/'stderr.log').write_bytes(err)
    result=dict(exit_code=rc,seconds=round(time.monotonic()-start,2),diagnostics=(out+err).count(b'Uninitialized memory read'),rom_unchanged=sha(a.rom)==inp['rom']['sha256'])
    (d/'runtime.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result));print((d/'result.json').read_text() if (d/'result.json').exists() else 'NO_RESULT');print(out[-1500:].decode(errors='replace'));print(err[-500:].decode(errors='replace'))
    if (d/'final.png').exists():
        im=Image.open(d/'final.png')
        # Mesen's full SNES buffer is 239 rows; normal 224-line output is 7..230.
        if im.size==(256,239):native=im.crop((0,7,256,231))
        elif im.size==(256,224):native=im.copy()
        else:raise ValueError(f'Unexpected screenshot size: {im.size}')
        native.save(d/'battle_native_256x224.png')
        native.resize((896,672),Image.Resampling.NEAREST).save(d/'battle_4x3_896x672.png')
        (d/'capture_transform.json').write_text(json.dumps({'raw_size':list(im.size),'native_crop':[0,7,256,231] if im.size==(256,239) else None,'native_size':[256,224],'display_size':[896,672],'resampling':'nearest','horizontal_to_vertical_scale_ratio':'7/6'},indent=2))
    result['files']={p.name:sha(p) for p in d.iterdir() if p.is_file() and p.name!='runtime.json'}
    (d/'runtime.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
