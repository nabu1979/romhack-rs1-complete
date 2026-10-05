#!/usr/bin/env python3
"""Package captured native SPC state and render two private auditions with installed libgme."""
from pathlib import Path
import argparse,array,ctypes as C,ctypes.util,hashlib,json,struct,sys,wave
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def export(ram,dsp,regs):
 need(len(ram)==65536 and len(dsp)==128,'native capture sizes')
 need(regs['spc.pc']==0x15f6 and not regs['spc.romEnabled'],'captured native acceptance PC')
 need(regs['spc.internalSpeed']==regs['spc.externalSpeed']==0 and regs['spc.timersEnabled'] and not regs['spc.timersDisabled'] and regs['spc.writeEnabled'],'supported native TEST register state')
 smp=bytearray(ram)
 # The raw RAM image is not the live register image at F0..FF.
 # Standard SPC files unify those live registers into the RAM section.
 smp[0xf0]=0x0a
 smp[0xf1]=sum((1<<i)if regs[f'spc.timer{i}.enabled']else 0 for i in range(3))
 smp[0xf2]=regs['spc.dspReg'];smp[0xf3]=dsp[smp[0xf2]&127]
 for i in range(4):smp[0xf4+i]=regs[f'spc.cpuRegs[{i}]']
 for i in range(2):smp[0xf8+i]=regs[f'spc.ramReg[{i}]']
 for i in range(3):smp[0xfa+i]=regs[f'spc.timer{i}.target'];smp[0xfd+i]=regs[f'spc.timer{i}.output']&15
 result=bytearray(0x10200);result[:33]=b'SNES-SPC700 Sound File Data v0.30';result[33:37]=bytes([26,26,27,30])
 struct.pack_into('<H',result,37,regs['spc.pc'])
 for at,name in [(39,'a'),(40,'x'),(41,'y'),(42,'ps'),(43,'sp')]:result[at]=regs['spc.'+name]
 result[0x100:0x10100]=smp;result[0x10100:0x10180]=dsp;result[0x101c0:0x10200]=ram[0xffc0:]
 need(smp[:0xf0]==ram[:0xf0]and smp[0x100:]==ram[0x100:],'only register-image normalization')
 return bytes(result),[{'address':f'{i:04X}','raw_RAM':ram[i],'mapped_register':smp[i]}for i in range(0xf0,0x100)if ram[i]!=smp[i]]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--work',type=Path,required=True);a=p.parse_args();root=a.work.resolve()
 library=ctypes.util.find_library('gme');need(library is not None,'installed libgme required');lib=C.CDLL(library)
 for name,args in [('gme_open_file',[C.c_char_p,C.POINTER(C.c_void_p),C.c_int]),('gme_start_track',[C.c_void_p,C.c_int]),('gme_play',[C.c_void_p,C.c_int,C.c_void_p])]:getattr(lib,name).argtypes=args;getattr(lib,name).restype=C.c_char_p
 lib.gme_delete.argtypes=[C.c_void_p];lib.gme_mute_voices.argtypes=[C.c_void_p,C.c_int]
 results={}
 for ident in [0x83,0x86]:
  d=root/'run'/f'{ident:02X}';native=json.loads((d/'result.json').read_text());need(native['result']=='EXISTING_NATIVE_SFX_CAPTURED'and native['id']==ident,'actual native result')
  ram=(d/'accepted.spcram').read_bytes();dsp=(d/'accepted.dsp').read_bytes();regs=json.loads((d/'accepted.registers.json').read_text());spc,normalization=export(ram,dsp,regs)
  spcpath=d/'native-accepted.spc';spcpath.write_bytes(spc);handle=C.c_void_p();need(not lib.gme_open_file(str(spcpath).encode(),C.byref(handle),32000),'libgme open')
  try:
   need(not lib.gme_start_track(handle,0),'libgme start');effect_mask=ram[0x8f];need(effect_mask in [0x80,0xc0],'captured effect allocation');mute_mask=(~effect_mask)&255;lib.gme_mute_voices(handle,mute_mask)
   pcm=(C.c_int16*(32000*2*2))();need(not lib.gme_play(handle,len(pcm),pcm),'libgme render')
   data=bytes(pcm);samples=array.array('h');samples.frombytes(data)
   if sys.byteorder!='little':samples.byteswap();data=samples.tobytes()
   peak=max(abs(int(v))for v in pcm);need(peak>0,'non-silent captured effect')
   out=root/f'existing-native-{ident:02X}-audition.wav'
   with wave.open(str(out),'wb')as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(32000);w.writeframes(data)
  finally:lib.gme_delete(handle)
  results[f'{ident:02X}']={'native':native,'SPC_sha256':sha(spc),'SPC_bytes':len(spc),'captured_RAM_sha256':sha(ram),'captured_DSP_sha256':sha(dsp),'register_normalization':normalization,'WAV':out.name,'WAV_sha256':sha(out.read_bytes()),'seconds':2,'rate':32000,'channels':2,'peak':peak,'captured_effect_voice_mask':f'{effect_mask:02X}','playback_mute_mask':f'{mute_mask:02X}','gain_applied':1}
 report={'status':'EXISTING_NATIVE_SFX_AUDITIONS_RENDERED_NOT_SELECTED','runs':results,'source':'https://github.com/libgme/game-music-emu/blob/master/gme/Snes_Spc.cpp','source_blob_sha':'a2a7597ef5b691ab765eecfa43625ac10a0255f8','limits':['Menu-related existing candidates; no magical-transfer role or WSC EE/EF equivalence is claimed.','Native0B uses request parameters11/F8, while existing native field wrappers use0F/4F.','The game driver and sample data are unchanged. Standard-SPC export normalizes only mapped F0..FF register bytes from the captured state.','The installed libgme audition retains the initial effect voice allocation:voice7 for83,voices6/7 for86. Other voices are muted only during playback. Music can resume on a shared voice after an effect ends, so these are not proven pure isolated SFX clips.','Standard SPC restores registers/RAM/DSP but resets timer divider and DSP internal phase; rendered PCM is not a bit-identical recording of the Mesen run.','The runtime upper-voice KON counter includes music. Filtering by the initial effect voice mask can still include later BGM reuse; dynamic effect ownership was not traced, so SFX-only KON counts are unproven.','No subjective listening verdict is recorded. Sound selection remains pending.'],'tools':{p.name:sha(p.read_bytes())for p in Path(__file__).resolve().parent.glob('*')if p.is_file()}}
 (root/'audition-evidence.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'status':report['status'],'peaks':{k:v['peak']for k,v in results.items()},'evidence_sha256':sha((root/'audition-evidence.json').read_bytes())}))
if __name__=='__main__':main()
