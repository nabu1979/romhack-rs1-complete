#!/usr/bin/env python3
"""Check immutable accepted Song30 against original native SPC/DSP observations.
Only the aggregate JSON is suitable for publication; raw inputs/traces are private.
"""
import argparse,hashlib,json
from pathlib import Path
PINS={'rom':'8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77','spc':'be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff','sfc':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'2c5d7a1c638786836556b25a6a46a77c9526d28fdd0817e77315fd595909b7ac'}
SEQ='ca6dc9015cdeb2b1a45e3d0a1aa275e0d59c3da68d17ef44bea167d128bc25fe'
def require(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def word(b,p):return int.from_bytes(b[p:p+2],'little')
def state(path):
 d={}
 for line in path.read_text().splitlines():
  k,v=line.split('=',1)
  try:v=int(v)
  except ValueError:pass
  d[k]=v
 return d

def expected(ram):
 require(sha(ram[0x2000:0x2dec])==SEQ,'accepted sequence identity')
 require([word(ram,0x2000+2*i)for i in range(8)]==[0x2010,0x21f0,0x2750,0x2a09,0,0,0,0],'four-track header')
 lengths=list(ram[0x19f4:0x1a03]);require(lengths==[192,144,96,64,72,48,32,36,24,16,12,8,6,4,3],'original duration table')
 channels=[]
 for ch in range(4):
  pc=word(ram,0x2000+2*ch);tick=0;seg=[];ctrl=[];loops=[];cfg={}
  while tick<22000:
   require(0x2010<=pc<0x2dec,'sequence bounds');op=ram[pc];pc+=1
   if op<0xd2:
    kind='note'if op<0xb4 else'rest'if op<0xc3 else'tie';dur=lengths[op%15]
    pitch=cfg.get('octave',0)*12+op//15-10 if kind=='note'else None
    seg.append(dict(pc=pc,opcode=op,duration=dur,kind=kind,tick=tick,pitch=pitch,**cfg));tick+=dur
   else:
    n=ram[0x198c+op-0xd2];args=list(ram[pc:pc+n]);ctrl.append(dict(pc=pc,opcode=op,args=args,tick=tick));pc+=n
    if op==0xf1:
     dest=args[0]|args[1]<<8;loops.append(dict(tick=tick,source=pc-3,target=dest));pc=dest
    elif op in {0xd2,0xd8,0xe6,0xf4}:pass
    elif op==0xf3:cfg['program']=args[0]
    elif op==0xd4:cfg['volume']=args[0]
    elif op==0xd6:cfg['pan']=args[0]
    elif op==0xeb:cfg['octave']=args[0]
    elif op in {0xe7,0xe8}:cfg['echo']=int(op==0xe7)
    else:raise ValueError('unexpected accepted control '+hex(op))
  require([x['tick']for x in loops[:2]]==[10530,18954],f'ch{ch} original loop ticks')
  require(next(x['tick']for x in seg if x['pc']>loops[0]['target'])==2106,f'ch{ch} intro tick')
  channels.append(dict(segments=seg,controls=ctrl,loops=loops))
 return channels

def pitchword(ram,index,tuning):
 octave,key=divmod(index,12);base=word(ram,0x19ba+key*2);p=base*(tuning+(256 if tuning<128 else 0))//256
 return p<<(octave-4) if octave>=4 else p>>(4-octave)

def tracecheck(rows,ram,complete=True):
 ex=expected(ram);events=[[]for _ in range(4)];pitches=[[]for _ in range(4)];base=[[]for _ in range(4)];controls=[[]for _ in range(4)];loops=[[]for _ in range(4)];kon=[[]for _ in range(4)];koff=[[]for _ in range(4)]
 regs={};keys=[];initializations=[];live_tempo=None;control_index=[0]*4;sourcevalues=[set()for _ in range(4)]
 names=['clock','pc','a','x','opcode','duration','cursor','tempo','volume','pan','octave','program','echo','basepitch','tuning','detune']
 for row in rows:
  kind=row[0];v=list(map(int,row[1:]))
  if kind=='S':initializations.append(v);continue
  if kind=='C':
   x=dict(zip(names,v))
   if x['x']>=16:continue # Original effect tracks are not additional music voices.
   require(x['x']in [0,2,4,6],'unexpected SPC music voice');ch=x['x']//2
   if live_tempo is not None:require(x['tempo']==live_tempo,f'ch{ch} effective tempo in execution order')
   if x['pc']==0xc0b:
    c=ex[ch]['controls'][control_index[ch]];control_index[ch]+=1
    if c['opcode']==0xd2:live_tempo=c['args'][0]
   {0xa62:events,0xa8f:pitches,0xae6:base,0xc0b:controls,0x100f:loops}[x['pc']][ch].append(x)
  elif kind=='D':
   clock,reg,value=v;regs[reg]=value
   if reg in [0x4c,0x5c]:
    # Physical upper voices may service the original title effects; music checks below are 0..3.
    for ch in range(4):
     if value&(1<<ch):
      if reg==0x4c:
       p=regs.get(ch*16+2,0)|(regs.get(ch*16+3,0)<<8)
       kon[ch].append(dict(clock=clock,pitch=p,program=regs.get(ch*16+4),adsr=[regs.get(ch*16+5),regs.get(ch*16+6)]))
      else:koff[ch].append(clock)
   if reg&15==4 and reg<64:sourcevalues[reg//16].add(value)
  else:raise ValueError('unexpected trace record')
 require(len(initializations)==4,'original per-active-voice initialization visits')
 globaltempo=sorted([(c['tick'],c['args'][0])for m in ex for c in m['controls']if c['opcode']==0xd2])
 def elapsed(tick):
  result=0
  for i,(t,tempo)in enumerate(globaltempo):
   end=min(tick,globaltempo[i+1][0]if i+1<len(globaltempo)else tick)
   if end>t:result+=(end-t)*.0045*256/tempo
  return result
 summary=[]
 for ch,m in enumerate(ex):
  e=m['segments'][:len(events[ch])];require(len(e)==len(events[ch])and e,'missing/extra events')
  cs=m['controls'][:len(controls[ch])]
  require(len(cs)==len(controls[ch]),'extra controls')
  for a,b in zip(controls[ch],cs):require((a['cursor'],a['a'])==(b['pc'],b['opcode']),f'ch{ch} control dispatch')
  for a,b in zip(events[ch],e):
   require((a['cursor'],a['opcode'],a['duration'])==(b['pc'],b['opcode'],b['duration']),f'ch{ch} sequence')
   for k in ['program','volume','pan']:
    require(a[k]==b[k],f'ch{ch} effective '+k)
   if 'octave'in b:require(a['octave']==b['octave'],f'ch{ch} effective octave')
   require(((a['echo']>>ch)&1)==b['echo'],f'ch{ch} effective echo')
   # Global tempo is checked above in actual cross-channel execution order.
  notes=[x for x in e if x['kind']=='note'];require(len(notes)==len(pitches[ch])==len(base[ch])==len(kon[ch]),f'ch{ch} pitch/KON count')
  note_indices=[i for i,x in enumerate(e)if x['kind']=='note']
  for key,ix in zip(kon[ch],note_indices):
   require(events[ch][ix]['clock']<key['clock']and(ix+1==len(e)or key['clock']<events[ch][ix+1]['clock']),f'ch{ch} KON outside note boundary')
  for a,b,c,d in zip(pitches[ch],base[ch],kon[ch],notes):
   require(a['a']==d['pitch'],f'ch{ch} internal pitch');require(b['detune']==0,'unexpected detune')
   tuning=ram[0x1e40+d['program']];p=pitchword(ram,d['pitch'],tuning)
   require(b['tuning']==tuning and b['basepitch']==p,f'ch{ch} original pitch calculation')
   require(c['pitch']==p and p<0x4000,f'ch{ch} DSP pitch')
   require(c['program']==d['program']and c['adsr']==list(ram[0x1e80+2*d['program']:0x1e82+2*d['program']]),f'ch{ch} DSP program/ADSR')
  attack=-1;ties=0;releases=0
  for i,b in enumerate(e):
   if b['kind']=='note':attack+=1
   if b['kind']=='tie':
    require(attack>=0,'tie without attack');require(not any(kon[ch][attack]['clock']<t<=events[ch][i]['clock']for t in koff[ch]),f'ch{ch} premature KOFF across tie');ties+=1
   if b['kind']=='rest'and i and e[i-1]['kind']!='rest':
    require(any(kon[ch][attack]['clock']<t<=events[ch][i]['clock']for t in koff[ch]),f'ch{ch} missing rest release');releases+=1
  require(len(loops[ch])<=len(m['loops']),'extra back edges')
  for a,b in zip(loops[ch],m['loops']):require(a['cursor']==b['source']+2 and a['a']==(b['target']&255),f'ch{ch} loop dispatch')
  if complete:require(len(loops[ch])>=2 and e[-1]['tick']>=18954,f'ch{ch} two loop returns missing')
  observed=[]
  origin=events[ch][0]['clock'];errors=[]
  for a,b in zip(events[ch],e):errors.append((a['clock']-origin)/2048000-elapsed(b['tick']))
  # Report elapsed timing separately; native effect servicing can delay music.
  for tick in [2106,10530,18954]:
   ix=next((i for i,x in enumerate(e)if x['tick']==tick),None)
   if ix is not None:observed.append(dict(tick=tick,seconds=(events[ch][ix]['clock']-origin)/2048000))
  summary.append(dict(channel=ch,segments=len(e),attacks=len(notes),controls=len(cs),ties_checked=ties,rest_releases_checked=releases,koff_events=len(koff[ch]),loop_returns=len(loops[ch]),last_tick=e[-1]['tick'],boundaries=observed,native_timing_max_error_seconds=max(map(abs,errors)),dsp_pitch_max=max(x['pitch']for x in kon[ch]),sequence_mismatches=0,control_mismatches=0,internal_and_dsp_pitch_mismatches=0,unexpected_tie_key_events=0))
 require(regs.get(0x4d,0)&15==13,'final music-voice DSP echo mask')
 require([next(iter(s))if len(s)==1 else None for s in sourcevalues]==[6,33,32,32],'DSP four accepted programs')
 return summary

def memorycheck(original,accepted,blobs):
 logical=[];count=0;off=0x20602
 while True:
  n=word(original,off);dest=word(original,off+2);off+=4
  if not n:break
  for label,b in blobs.items():require(b[dest:dest+n]==original[off:off+n],label+' original bootstrap block')
  count+=1;off+=n
 require(count==9,'all nine bootstrap blocks')
 for label,b in blobs.items():
  require(len(b)==65536,label+' SPC RAM size');require(b[0x2000:0x2dec]==accepted[0x2000:0x2dec],label+' exact accepted resident sequence')
  for slot,sid in enumerate([1,8]):
   ix=sid-1;start=word(b,0x1f80+slot*4);loop=word(b,0x1f82+slot*4);p=int.from_bytes(original[0x248c0+ix*3:0x248c3+ix*3],'little')-0x28000;n=word(original,p);sample=original[p+2:p+2+n]
   require(0x4800<=start and start+n<=0xc000,label+' sample/echo nonoverlap')
   require(b[start:start+n]==sample,label+' original BRR content')
   require(loop-start==word(original,0x25180+ix*2),label+' logical sample loop')
   require(b[0x1e60+slot]==original[0x25200+ix],label+' original tuning')
   require(b[0x1ec0+2*slot:0x1ec2+2*slot]==original[0x25240+ix*2:0x25242+ix*2],label+' original ADSR')
   if label=='final':logical.append(dict(program=32+slot,sample_id=sid,start=start,loop_offset=loop-start,size=n,sha256=sha(sample)))
 return dict(bootstrap_blocks=count,sequence_bytes=3564,sequence_sha256=SEQ,logical_samples=logical,driver_samples_sequence_unchanged=True)

def negatives(rows,ram,original,blobs):
 out=[]
 def trial(name,fn):
  try:fn()
  except (ValueError,IndexError,StopIteration)as e:out.append(dict(case=name,rejected=True,reason=str(e)))
  else:raise ValueError('semantic negative accepted: '+name)
 # A row mutation reaches semantic checks, independently of artifact hash guards.
 cases=[('opcode',0xa62,5),('duration',0xa62,6),('cursor',0xa62,7),('volume',0xa62,9),('pan',0xa62,10),('tempo',0xa62,8),('internal_pitch',0xa8f,3),('computed_pitch',0xae6,14),('program',0xa62,12),('loop_target',0x100f,3),('unexpected_music_voice',0xa62,4)]
 for name,pc,col in cases:
  q=[r[:]for r in rows];r=next(r for r in q if r[0]=='C'and int(r[2])==pc);r[col]=str(int(r[col])^(8 if name=='unexpected_music_voice'else 1));trial(name,lambda q=q:tracecheck(q,ram))
 q=[r[:]for r in rows];i=next(i for i,r in enumerate(q)if r[0]=='D'and int(r[2])==76 and int(r[3])&15);q.pop(i);trial('missing_KON',lambda:tracecheck(q,ram))
 q=[r[:]for r in rows];i=next(i for i,r in enumerate(q)if r[0]=='C'and int(r[2])==0xa62 and int(r[4])<8 and 0xc3<=int(r[5])<0xd2);r=q[i];bit=1<<(int(r[4])//2);q.insert(i,['D',str(int(r[1])-1),'92',str(bit)]);trial('premature_KOFF',lambda:tracecheck(q,ram))
 q=[r[:]for r in rows];i=next(i for i,r in enumerate(q)if r[0]=='D'and int(r[2])==76 and int(r[3])&15);r=q[i];ch=(int(r[3])&-int(r[3])).bit_length()-1;q.insert(i,['D',r[1],str(ch*16+3),'63']);trial('DSP_pitch',lambda:tracecheck(q,ram))
 q=[r[:]for r in rows if not(r[0]=='C'and int(r[2])==0x100f)];trial('missing_loop_returns',lambda:tracecheck(q,ram))
 for name,off in [('resident_sequence',0x2010),('driver',0x900),('BRR',word(blobs['final'],0x1f80)),('loop_offset',0x1f82),('tuning',0x1e60),('ADSR',0x1ec0)]:
  b=bytearray(blobs['final']);b[off]^=1;trial(name,lambda b=b:memorycheck(original,ram,dict(blobs,final=bytes(b))))
 return out

def fullmain():
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['run','spc','sfc','rom','core','runner','state']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--cold',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args()
 for n,h in PINS.items():require(sha(getattr(a,n).read_bytes())==h,n+' input identity')
 ram=a.spc.read_bytes()[256:65792];original=a.sfc.read_bytes();d=a.run;ident=json.loads((d/'identity.json').read_text());result=json.loads((d/'result.json').read_text());log=(d/'runner.log').read_text()
 require(ident['exit_code']==0 and result['frames']==8000 and result['requested']and result['returned']and result['starts']==4 and result['unsolicited']==0 and result['current_song']==48 and result['api_pass'],'completed bounded native run')
 require(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),'native Lua exception')
 for k,h in ident['artifacts'].items():require(sha((d/k).read_bytes())==h,'changed artifact '+k)
 for k in ['rom','core','runner']:require(ident['inputs'][k]['sha256']==PINS[k],'tested '+k+' identity')
 require(ident['inputs']['source_state']['sha256']==PINS['state'],'prepared quiet-field source identity')
 for key,local in [('observer.lua','unit9_song30_playback.lua'),('run_song30_playback.py','run_song30_playback.py')]:require(ident['inputs'][key]['sha256']==sha(Path(__file__).with_name(local).read_bytes()),'tested source changed '+key)
 before=(d/'before.ram').read_bytes();after=(d/'return.ram').read_bytes();final=(d/'final.ram').read_bytes()
 setup=[list(map(int,r.split('\t')))for r in(d/'setup.tsv').read_text().splitlines()];require(setup==[[0x1700+i,before[0x1700+i],v]for i,v in enumerate([1,48,15,0])],'only explicit native WRAM request seam')
 require(after[0x1700]==final[0x1700]==0 and after[0x1705]==final[0x1705]==48,'native request completion')
 bs=state(d/'before.state');rs=state(d/'return.state');require(rs['cpu.k']==1 and rs['cpu.pc']==0x81f6,'native original field-menu caller return')
 for k in ['a','x','y','d','dbr']:require(bs['cpu.'+k]==rs['cpu.'+k],'caller ABI '+k)
 require(rs['cpu.sp']==bs['cpu.sp']+3,'native caller stack restoration');require(before[rs['cpu.sp']+1:0x1f20]==after[rs['cpu.sp']+1:0x1f20],'native live stack')
 expected_p=(bs['cpu.ps']&~0x82)|(0x80 if bs['cpu.dbr']&128 else 0)|(2 if bs['cpu.dbr']==0 else 0);require(rs['cpu.ps']==expected_p,'native PLB flags')
 blobs={n:(d/(n+'.spcram')).read_bytes()for n in ['return','final']};memory=memorycheck(original,ram,blobs)
 rows=[x.split('\t')for x in(d/'playback.tsv').read_text().splitlines()];summary=tracecheck(rows,ram);negs=negatives(rows,ram,original,blobs)
 effects=[r for r in rows if r[0]=='C'and int(r[4])>=16];upper=[r for r in rows if r[0]=='D'and int(r[2])in[76,92]and int(r[3])&240]
 for n in ['return','final']:
  dsp=(d/(n+'.dsp')).read_bytes();require(dsp[0x6d]==0xc0 and dsp[0x7d]==5,'original echo layout')
 regs={}
 for r in rows:
  if r[0]=='D':regs[int(r[2])]=int(r[3])
 require([regs[x]for x in [0x0d,0x2c,0x3c]+list(range(15,128,16))]==[70,30,30,127,0,0,0,0,0,0,0],'accepted echo feedback/volume/FIR')
 report=dict(status='BOUNDED_NATIVE_SONG30_PLAYBACK_PASS',repository_ref='9db5af0c7fc6f75000b63f2b1585de41170478af',inputs=PINS,candidate_unchanged=True,run=dict(frames=result['frames'],process_exit=ident['exit_code'],diagnostics=ident['diagnostic_count'],native_request_count=1,explicit_setup_bytes=4,spc_per_voice_initializer_visits=4),channels=summary,memory=memory,semantic_negative_guards=negs,original_effects=dict(spc_effect_track_x=sorted(set(int(r[4])for r in effects)),effect_cpu_records=len(effects),upper_voice_key_records=len(upper),music_voice_stealing_observed=False,music_pitch_and_KON_checks='All actual music-voice DSP KON pitches, source numbers and ADSR match the unchanged accepted stream.',timing='Quiet-field elapsed timing is measured separately from isolated libgme replay; the cold-title prefix also includes original sound-effect servicing.'),scope=['Prepared quiet-field state, natural Y-menu call and native B-close; only WRAM1700..1703 request is substituted.','Four music streams, effective controls, original internal/base/DSP pitches, every KON, tie continuity, rest release and two actual F1 back edges per voice.','The principal quiet-field replay has no extra music voices; the separate cold-title prefix retains original upper-voice sound effects.','The supplied prepared field endpoint has artificial lineage; no natural full-story traversal is implied.', 'No new audio listening/PCM equivalence claim. Supplied Mesen core hash verified; exact source-to-binary provenance remains unproved.','No natural Sheraha/battle lifecycle selection, full-game regression, Unit9 completion or Unit10 production approval.'],evidence={k:dict(sha256=h,bytes=(d/k).stat().st_size)for k,h in ident['artifacts'].items()},source_sha256={n:sha(Path(__file__).with_name(n).read_bytes())for n in ['unit9_song30_playback.lua','run_song30_playback.py','check_song30_playback.py']})
 restored=(d/'restored.ram').read_bytes()
 require(before[:0x1200]==after[:0x1200]and before[0x1ff00:]==after[0x1ff00:],'service gameplay/persistent-context preservation')
 require(final[0x180a:0x180c]==bytes(2)and final[0x18f6:0x18f8]==bytes(2),'final pending event request')
 require(final[0x1ff00:]==restored[0x1ff00:],'final persistent/context preservation')
 report['final_field']=dict(map_bytes_hex=final[0x15e0:0x15e2].hex(),position=list(final[0x100b:0x100d]),pending_request=False,persistent_context_preserved=True)
 require(not effects and not upper,'unexpected field sound effects')
 if a.cold:
  coldrows=[x.split('\t')for x in(a.cold/'playback.tsv').read_text().splitlines()]
  ins=[i for i,r in enumerate(coldrows)if r[0]=='S'];require(len(ins)==12,'cold original title transition initializers')
  nextsong=ins[4];cut=max(i for i,r in enumerate(coldrows[:nextsong])if r[0]=='D'and r[2:]==['92','255'])
  prefix=tracecheck(coldrows[:cut],ram,False)
  fx=[r for r in coldrows[:cut]if r[0]=='C'and int(r[4])>=16];upperkeys=[r for r in coldrows[:cut]if r[0]=='D'and int(r[2])in[76,92]and int(r[3])&240]
  report['cold_title_prefix']=dict(status='MATCHED_UNTIL_ORIGINAL_TITLE_MUSIC_TRANSITION',channels=prefix,next_song_initialization_frame=int(coldrows[nextsong][2]),native_all_voice_stop_clock=int(coldrows[cut][1]),later_original_voice_initializers=8,trace_sha256=sha((a.cold/'playback.tsv').read_bytes()),principal_two_loop_run=False,original_effect_tracks=sorted(set(int(r[4])for r in fx)),original_upper_voice_key_records=len(upperkeys),music_voice_stealing_observed=False,termination='Manually interrupted with status130 after identifying the natural title music transition; no complete-process PASS is claimed.')
 if a.verify_only:require(json.loads(a.output.read_text())==report,'saved aggregate mismatch')
 else:a.output.write_text(json.dumps(report,indent=2)+'\n')
 print(report['status'],sum(x['segments']for x in summary),'segments',sum(x['attacks']for x in summary),'attacks',len(negs),'negative guards')

if __name__=='__main__':fullmain()
