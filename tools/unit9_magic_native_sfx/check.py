#!/usr/bin/env python3
"""Check the two saved native SFX captures and exported auditions without emulation."""
from pathlib import Path
import argparse,csv,json,wave
from run import PINS,build,need,sha
from render import export
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['work','base','original']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();base=a.base.read_bytes();original=a.original.read_bytes()
 need(sha(base)==PINS['base'],'base identity');need(sha(original)=='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b','original identity')
 need(base[0x20000:0x24800]==original[0x20000:0x24800],'original native audio driver and resident SFX data unchanged')
 rendering=json.loads((root/'audition-evidence.json').read_text());results={};waves=[]
 for ident,mask,count,row in [(0x83,0x80,3,'5630000000000000'),(0x86,0xc0,4,'9330ac3000000000')]:
  name=f'{ident:02X}';d=root/'run'/name;expected,meta=build(base,ident);need((d/'probe.sfc').read_bytes()==expected,'deterministic bounded fixture '+name)
  ids=json.loads((d/'identity.json').read_text());native=json.loads((d/'result.json').read_text());need(ids['exit_code']==ids['diagnostic_count']==0,'clean runtime '+name)
  need(not((d/'runner.stdout.log').read_text()+(d/'runner.stderr.log').read_text()).strip(),'no diagnostics '+name)
  need(native['result']=='EXISTING_NATIVE_SFX_CAPTURED'and native['id']==ident and native['requests']==native['driver_returns']==native['SPC_acceptances']==1 and native['pumps']==18,'bounded request and return '+name)
  ram=(d/'accepted.spcram').read_bytes();dsp=(d/'accepted.dsp').read_bytes();regs=json.loads((d/'accepted.registers.json').read_text())
  need(ram[0xa0]==(ident&127)and ram[0x8f]==mask,'native selected effect allocation '+name)
  off=0xe900+8*(ident&127);need(ram[off:off+8]==bytes.fromhex(row),'original directory entry '+name)
  entry=(d/'entry.spcram').read_bytes();need(entry[0x8f]==0 and entry[0x8e]==0x7f,'no previous effect; seven music voices '+name)
  with(d/'trace.tsv').open()as f:trace=list(csv.DictReader(f,delimiter='\t'))
  initial_mask_kon=[r for r in trace if r['tag']=='NATIVE_EFFECT_KON'and int(r['value'])&mask]
  need(len(initial_mask_kon)==count,'KON on initial effect voice mask '+name)
  spc,normalization=export(ram,dsp,regs);need((d/'native-accepted.spc').read_bytes()==spc,'standard SPC export '+name)
  report=rendering['runs'][name];wav=root/report['WAV'];need(sha(wav.read_bytes())==report['WAV_sha256'],'WAV identity '+name)
  with wave.open(str(wav))as w:
   need(w.getnchannels()==2 and w.getsampwidth()==2 and w.getframerate()==32000 and w.getnframes()==64000,'two-second stereo audition '+name);waves.append(w.readframes(64000))
  need(report['captured_effect_voice_mask']==f'{mask:02X}'and report['playback_mute_mask']==f'{(~mask)&255:02X}'and report['peak']>0,'effect allocation playback filter '+name)
  results[name]={'native_request':native['request_hex'],'frames':native['frames'],'pumps':18,'initial_effect_voice_mask':f'{mask:02X}','KON_on_initial_effect_voice_mask':len(initial_mask_kon),'KON_frames_on_initial_effect_voice_mask':[int(r['frame'])for r in initial_mask_kon],'raw_upper_voice_KON_records':native['native_upper_voice_KON_records'],'KON_ownership_limit':'The mask was captured once at effect acceptance. These records can include later BGM reuse; dynamic effect ownership was not traced. They do not establish SFX-only KON counts.','WAV':report['WAV'],'WAV_sha256':report['WAV_sha256'],'peak':report['peak'],'SPC_sha256':sha(spc),'native_capture_artifacts':{n:sha((d/n).read_bytes())for n in ['probe.sfc','result.json','identity.json','trace.tsv','accepted.spcram','accepted.dsp','accepted.registers.json']}}
 need(waves[0]!=waves[1],'two distinct audition waveforms')
 empty_rows={}
 for command,index,offset in [('EC','6C',0x24671),('ED','6D',0x24679)]:
  row=original[offset:offset+8];need(row==bytes(8),'bounded empty native effect row '+index)
  empty_rows[command]={'index':index,'file_start':f'{offset:06X}','file_end_exclusive':f'{offset+8:06X}','bytes':8,'sha256':sha(row),'all_voice_pointers_zero':True,'base_equals_original':base[offset:offset+8]==row}
 out={'status':'BOUNDED_EXISTING_SFX_CAPTURE_AND_EXPORT_PASS_NOT_SELECTED','original_sha256':sha(original),'base_sha256':sha(base),'runs':results,'two_auditions_differ':True,'observer_game_writes':0,'audio_driver_sample_edits':0,'additional_empty_native_effect_rows':empty_rows,'empty_row_limit':'EC and ED index original directory rows6C and6D, which contain no effect voice streams. This does not mean background music is silent.','correction_provenance':{'superseded_evidence_sha256':'1663f805674ef3b4ee58cdac76629d5377fe46ef0e3e0abe70968cf4b735e4ef','superseded_audition_metadata_sha256':'1a999afb9e6c743d7bc6dd60e0a4938b9d8ce4281190e2344fd32040d92814c0','change':'Replace the unsupported SFX-only KON attribution with KON on the initial effect voice mask, retaining raw upper-voice counts and warning about BGM reuse. Verify only the additionalEC/ED directory rows.','new_runtime':False,'new_audio_render':False},'limits':rendering['limits'],'tools':{p.name:sha(p.read_bytes())for p in Path(__file__).resolve().parent.glob('*')if p.is_file()}}
 (root/'evidence.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'evidence_sha256':sha((root/'evidence.json').read_bytes()),'KON_on_initial_effect_voice_mask':{k:v['KON_on_initial_effect_voice_mask']for k,v in results.items()}}))
if __name__=='__main__':main()
