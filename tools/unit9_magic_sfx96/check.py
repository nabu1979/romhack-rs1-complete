#!/usr/bin/env python3
"""Verify the saved96/01960F2F capture and one audition; no emulation or rendering."""
from pathlib import Path
import argparse,array,csv,json,wave
from run import PINS,SOURCE_SHA,build,need,sha
from render import export
def rows(p):
 with p.open()as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['work','base','original','source-contract']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();root=a.work.resolve();d=root/'run/96';base=a.base.read_bytes();original=a.original.read_bytes()
 need(sha(base)==PINS['base']and sha(original)==PINS['original'],'ROM identities')
 need(sha(a.source_contract.read_bytes())==SOURCE_SHA,'source contract identity');contract=json.loads(a.source_contract.read_text())
 for s in contract['source_spans']:
  lo=int(s['file_start'],16);hi=int(s['file_end_exclusive'],16);need(sha(original[lo:hi])==s['sha256'],'source span '+s['name'])
 need(base[0x20000:0x24800]==original[0x20000:0x24800],'original native audio data unchanged')
 expected,build_meta=build(base,0x96);need((d/'probe.sfc').read_bytes()==expected,'only bounded unused-tail/checksum edits')
 ids=json.loads((d/'identity.json').read_text());native=json.loads((d/'result.json').read_text())
 for name,h in PINS.items():need(ids[name]['sha256']==h,'recorded input '+name)
 need(ids['exit_code']==ids['diagnostic_count']==0,'clean runtime')
 need(not((d/'runner.stdout.log').read_text()+(d/'runner.stderr.log').read_text()).strip(),'no diagnostics')
 need(ids['observer_sha256']==sha((d/'observer.lua').read_bytes())==sha(Path(__file__).with_name('observer.lua').read_bytes()),'actual observer identity')
 need(native['result']=='NATIVE96_SOURCE_PACKET_CAPTURED'and native['id']==0x96 and native['request_hex']=='01960F2F','exact selected request')
 need(native['requests']==native['driver_returns']==native['SPC_acceptances']==1,'one request/return/acceptance')
 need(native['frames']==native['pumps']==18 and native['stop_pc']==0xa0a5 and native['sp']==0x1f0d,'bounded normal return')
 need(native['observer_game_writes']==native['observer_setup_writes']==2 and not native['actual_DarkWeb_battle_executed']and not native['effect_end_proven'],'honest controlled setup scope')
 setup=rows(d/'setup.tsv');need(setup==[{'address':'01702','before':'11','after':'0F','pc':'048004'},{'address':'01703','before':'F8','after':'2F','pc':'048004'}],'exact two setup writes')
 trace=rows(d/'trace.tsv');requests=[r for r in trace if r['tag']=='NATIVE_REQUEST'];need(len(requests)==1 and requests[0]['value']=='01960F2F','observed actual packet')
 ram=(d/'accepted.spcram').read_bytes();dsp=(d/'accepted.dsp').read_bytes();regs=json.loads((d/'accepted.registers.json').read_text())
 need(ram[0xa0:0xa3]==bytes.fromhex('160f2f')and ram[0x8f]==0xc0,'SPC received effect index and source packet parameters')
 need(ram[0xe9b0:0xe9b8]==original[0x243c1:0x243c9]==bytes.fromhex('5a33733300000000'),'source-derived nonempty native data row')
 initial_mask_kon=[r for r in trace if r['tag']=='NATIVE_EFFECT_KON'and int(r['value'])&0xc0];need(initial_mask_kon,'native voice activity on initial allocation')
 spc,normalization=export(ram,dsp,regs);need((d/'native-accepted.spc').read_bytes()==spc,'exact captured-state export')
 rendering=json.loads((root/'audition-evidence.json').read_text());report=rendering['runs']['96'];wav=root/report['WAV'];need(sha(wav.read_bytes())==report['WAV_sha256'],'audition identity')
 with wave.open(str(wav))as w:
  need(w.getnchannels()==2 and w.getsampwidth()==2 and w.getframerate()==32000 and w.getnframes()==64000,'one2-second stereo audition');pcm=array.array('h');pcm.frombytes(w.readframes(64000))
 peak=max(abs(int(v))for v in pcm);need(peak==report['peak']and peak>0,'nonzero rendered waveform')
 need(report['playback_mute_mask']=='3F'and report['captured_effect_voice_mask']=='C0'and report['gain_applied']==1,'unchanged gain and documented voice filter')
 files=['probe.sfc','result.json','identity.json','trace.tsv','setup.tsv','accepted.spcram','accepted.dsp','accepted.registers.json','native-accepted.spc']
 out={'status':'BOUNDED_NATIVE96_SOURCE_PACKET_AUDITION_PASS_NOT_SELECTED','original_sfc_sha256':PINS['original'],'base_sha256':PINS['base'],'entry_state_sha256':PINS['state'],'source_contract_sha256':SOURCE_SHA,'packet':'01960F2F','alternate_source_packet_not_tested':'01960F6F','runtime':native,'explicit_setup':setup,'KON_on_initial_effect_voice_mask':len(initial_mask_kon),'KON_ownership_limit':'Initial allocation was captured once; these key-ons can include BGM reuse and are not an SFX-only attribution.','WAV':report['WAV'],'WAV_sha256':report['WAV_sha256'],'WAV_bytes':wav.stat().st_size,'seconds':2,'sample_rate':32000,'peak':peak,'native_driver_sample_data_unchanged':True,'sound_selected':False,'subjective_listening_performed':False,'limits':rendering['limits'],'artifacts':{n:sha((d/n).read_bytes())for n in files},'tools':{p.name:sha(p.read_bytes())for p in Path(__file__).resolve().parent.glob('*')if p.is_file()}}
 (root/'evidence.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'status':out['status'],'packet':out['packet'],'setup_writes':2,'frames':18,'peak':peak,'WAV_sha256':out['WAV_sha256'],'evidence_sha256':sha((root/'evidence.json').read_bytes())}))
if __name__=='__main__':main()
