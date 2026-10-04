#!/usr/bin/env python3
"""Verify bounded native Song30 dispatch evidence; no playback/routing claim."""
import argparse,hashlib,json,struct,tempfile,shutil
from pathlib import Path

def require(ok,msg):
 if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def word(b,p):return int.from_bytes(b[p:p+2],'little')
def state(p):
 d={}
 for line in p.read_text().splitlines():
  k,v=line.split('=',1)
  try:v=int(v)
  except ValueError:pass
  d[k]=v
 return d

def readtrace(p):
 rows=[]
 for line in p.read_text().splitlines():
  x=line.split('\t');rows.append(dict(index=int(x[0]),frame=int(x[1]),tag=x[2],**dict(t.split('=',1)for t in x[3:]if t)))
 return rows

def pairs(p):
 b=p.read_bytes();require(len(b)%2==0,str(p.name));return list(zip(b[::2],b[1::2]))
def sample(original,sid):
 off=int.from_bytes(original[0x248c0+(sid-1)*3:0x248c3+(sid-1)*3],'little')-0x28000;n=word(original,off)
 return original[off+2:off+2+n]
def sequence(original,accepted,song):
 if song==0x30:return accepted[0x2000:0x2dec]
 off=int.from_bytes(original[0x24800+song*3:0x24803+song*3],'little')-0x28000;n=word(original,off)
 return original[off+2:off+2+n]
def reqcheck(d,n,song,original,accepted):
 p=f'request{n:02d}';before=(d/(p+'_before.ram')).read_bytes();after=(d/(p+'_return.ram')).read_bytes();spc=(d/(p+'_return.spcram')).read_bytes();prior=(d/(p+'_before.spcram')).read_bytes()
 require(len(before)==len(after)==0x20000 and len(spc)==len(prior)==0x10000,p+' dump sizes')
 a=state(d/(p+'_before.state'));b=state(d/(p+'_return.state'))
 for k in ['a','x','y','d','dbr']:require(a['cpu.'+k]==b['cpu.'+k],p+' ABI '+k)
 require(b['cpu.sp']==a['cpu.sp']+3,p+' return stack')
 require(before[b['cpu.sp']+1:0x1f20]==after[b['cpu.sp']+1:0x1f20],p+' live stack')
 # Native PLB restores DB after PLP and therefore sets N/Z from restored DB.
 expected_p=(a['cpu.ps']&~0x82)|(0x80 if a['cpu.dbr']&128 else 0)|(2 if a['cpu.dbr']==0 else 0)
 require(b['cpu.ps']==expected_p,p+' original PLB flags')
 require(after[0x1700]==0 and after[0x1705]==song,p+' native completion/current song')
 for label,start,end in [('driver',0x800,0x1b03),('fixed_samples',0x3000,0x4800)]:require(spc[start:end]==accepted[start:end]==prior[start:end],p+' '+label)
 off=0x20602;bootstrap_blocks=0
 while True:
  size=word(original,off);dest=word(original,off+2);off+=4
  if not size:break
  require(spc[dest:dest+size]==prior[dest:dest+size]==original[off:off+size],p+' full bootstrap block '+hex(dest));off+=size;bootstrap_blocks+=1
 require(before[:0x1200]==after[:0x1200]and before[0x1ff00:]==after[0x1ff00:],p+' protected gameplay state')
 writes=pairs(d/(p+'_writes.bin'));reads=pairs(d/(p+'_reads.bin'));wacks=[v for k,v in writes if k==0];racks=[v for k,v in reads if k==0]
 same=before[0x1705]==song
 require(wacks[:-1]==racks[1:]and(writes==[(3,0),(2,15),(1,15),(0,129),(0,0)]if same else writes[-2:]==[(1,0),(0,0)]),p+' handshake/terminator')
 markers={k:(int(x),int(y))for k,x,y in [l.split('\t')for l in(d/(p+'_markers.tsv')).read_text().splitlines()]}
 counts={k:int(v)for k,v in [l.split('=')for l in(d/(p+'_counts.txt')).read_text().splitlines()]}
 same=before[0x1705]==song;seq=sequence(original,accepted,song);new_samples=[];moves=[]
 if same:
  require(not markers and not any(counts.get(k,0)for k in ['COPY2','COPY3','MOVE']),p+' same-song restarted')
  require(prior[0x2000:0x2000+len(seq)]==spc[0x2000:0x2000+len(seq)]==seq,p+' same-song seq')
  packet_count=0
 else:
  require('SEQUENCE'in markers and 'SAMPLES'in markers and 'TERMINATE'in markers,p+' missing native phases')
  s=writes[markers['SEQUENCE'][0]:markers['SAMPLES'][0]]
  require(s[:4]==[(1,2),(2,0),(3,32),(0,2)],p+' sequence destination')
  stream=s[4:];require(len(stream)==(len(seq)+1)//2*3,p+' sequence packet count')
  data=[]
  for i in range(0,len(stream),3):
   q=stream[i:i+3];require([x[0]for x in q]==[2,3,0]and q[2][1]==(2+i//3)%255+1,p+' sequence packet');data.extend([q[0][1],q[1][1]])
  require(bytes(data[:len(seq)])==seq==spc[0x2000:0x2000+len(seq)],p+' exact native sequence')
  require(0x2000+len(seq)<=0x3000,p+' sequence overlaps fixed samples')
  packet_count=len(stream)//3
  if 'METADATA'in markers:
   s=writes[markers['METADATA'][0]:markers['TERMINATE'][0]];require(s[0]==(1,2),p+' metadata command');s=s[1:]
   for dest,size in [(0x1e60,32),(0x1f80,128),(0x1ec0,64)]:
    require(s[:3]==[(2,dest&255),(3,dest>>8),(0,0)],p+' metadata destination');s=s[3:];data=[]
    for i in range(size//2):
     q=s[i*3:i*3+3];require([x[0]for x in q]==[2,3,0]and q[2][1]==i+1,p+' metadata packet');data.extend([q[0][1],q[1][1]])
    require(bytes(data)==spc[dest:dest+size],p+' metadata content');s=s[size//2*3:]
   require(not s,p+' trailing metadata')
   samples=writes[markers['SAMPLES'][0]:markers['METADATA'][0]]
   while samples[:1]==[(1,7)]:
    q=samples[:10];require([k for k,v in q]==[1,2,3,0,2,3,0,2,3,0]and [q[j][1]for j in (3,6,9)]==[0,1,2],p+' compaction packet')
    source=q[1][1]|q[2][1]<<8;dest=q[4][1]|q[5][1]<<8;size=q[7][1]|q[8][1]<<8
    require(prior[source:source+size]==spc[dest:dest+size],p+' native compaction bytes');moves.append(dict(source=f'{source:04X}',destination=f'{dest:04X}',bytes=size,sha256=sha(prior[source:source+size])));samples=samples[10:]
   require(counts.get('MOVE',0)==len(moves),p+' native compaction handler count')
   if samples:
    require(samples[:1]==[(1,3)]and [k for k,v in samples[:4]]==[1,2,3,0],p+' unexpected sample transfer mode')
    start=samples[1][1]|samples[2][1]<<8;stream=samples[4:];data=[]
    require(len(stream)%4==0,p+' sample packet alignment')
    for i in range(0,len(stream),4):
     q=stream[i:i+4];require([x[0]for x in q]==[1,2,3,0]and q[3][1]==(i//4)%255+1,p+' sample packet');data.extend(v for k,v in q[:3])
    require(bytes(data)==spc[start:start+len(data)],p+' transferred BRR bytes')
    cache_before=[word(before,0x1740+2*i)for i in range(16)]
    cache_after=[word(after,0x1740+2*i)for i in range(16)]
    new_samples=[sid for sid in cache_after if sid and sid not in cache_before]
    require(bytes(data)==b''.join(sample(original,sid)for sid in new_samples),p+' original sample bytes')
    require(counts.get('COPY3')==len(data)//3,p+' SPC BRR handler counts')
   else:require(counts.get('COPY3',0)==0,p+' unexpected BRR handler')
  require(counts.get('MUSIC',0)>=1 and counts.get('COPY2',0)==packet_count+(112 if 'METADATA'in markers else 0),p+' SPC original music handler')
 dsp=(d/(p+'_return.dsp')).read_bytes();echo_start=dsp[0x6d]*256;echo_size=(dsp[0x7d]&15)*0x800
 require(echo_start==0xc000 and echo_start+echo_size<=0xe800,p+' original echo boundary')
 logical=[]
 ids=[1,8]if song==0x30 else list(struct.unpack_from('<16H',original,0x24980+song*32))
 for slot,sid in enumerate(ids):
  if not sid:continue
  start=word(spc,0x1f80+slot*4);loop=word(spc,0x1f82+slot*4);data=sample(original,sid);ix=sid-1
  require(start>=0x4800 and start+len(data)<=echo_start,p+' sample placement')
  require(spc[start:start+len(data)]==data,p+' resolved sample content')
  require(loop-start==word(original,0x25180+ix*2),p+' loop-relative offset')
  require(spc[0x1e60+slot]==original[0x25200+ix],p+' tuning')
  require(spc[0x1ec0+slot*2:0x1ec2+slot*2]==original[0x25240+ix*2:0x25242+ix*2],p+' ADSR')
  logical.append(dict(program=f'{0x20+slot:02X}',sample_id=sid,start=f'{start:04X}',loop_offset=loop-start,bytes=len(data),sha256=sha(data),tuning=spc[0x1e60+slot],adsr=spc[0x1ec0+slot*2:0x1ec2+slot*2].hex()))
 # Program06 is fixed bootstrap; accepted arrangement bytes themselves are immutable.
 return dict(song=f'{song:02X}',same_song_no_restart=same,sequence_bytes=len(seq),sequence_sha256=sha(seq),sequence_packets=packet_count,port_write_callbacks=len(writes),port_read_callbacks=counts['read_callbacks'],changed_ack_values=len(reads),spc_handlers=counts,new_sample_ids=new_samples,native_compactions=moves,logical_samples=logical,echo=dict(start=f'{echo_start:04X}',bytes=echo_size,no_sample_overlap=True),caller_return=f'{b["cpu.k"]:02X}:{b["cpu.pc"]:04X}',native_service_frames=next(x['frame']for x in readtrace(d/'trace.tsv')if x['index']==n and x['tag']=='RETURN')-next(x['frame']for x in readtrace(d/'trace.tsv')if x['index']==n and x['tag']=='BEFORE'),all_nine_bootstrap_blocks_preserved=bootstrap_blocks==9,flags_restoration='Original PLB restores N/Z from DB after PLP; other P bits preserved',protected_gameplay_and_live_stack=True)

def semantic_negatives(source,original,accepted):
 cases=[('sequence','request01_return.spcram',0x2050),('driver','request01_return.spcram',0x900),('bootstrap_fixed','request01_return.spcram',0x3200),('sample_content','request01_return.spcram',0x4820),('loop_offset','request01_return.spcram',0x1f82),('tuning','request01_return.spcram',0x1e60),('ADSR','request01_return.spcram',0x1ec0),('port_payload','request01_writes.bin',19),('port_ack','request01_reads.bin',3),('live_stack','request01_return.ram',0x1f1e)]
 results=[]
 for label,filename,offset in cases:
  with tempfile.TemporaryDirectory(prefix='song30-negative-')as tmp:
   target=Path(tmp)
   for f in source.iterdir():
    if f.is_file():shutil.copyfile(f,target/f.name)
   f=target/filename;b=bytearray(f.read_bytes());b[offset]^=1;f.write_bytes(b)
   try:reqcheck(target,1,0x30,original,accepted)
   except ValueError as e:results.append(dict(case=label,status='PASS rejected',reason=str(e)))
   else:raise ValueError('negative mutation accepted: '+label)
 return results

def main():
 p=argparse.ArgumentParser()
 for n in ['work','sfc','spc','core','runner','state']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--verify-only',action='store_true');a=p.parse_args();orig=a.sfc.read_bytes();spcf=a.spc.read_bytes();accepted=spcf[256:65792]
 pins={'sfc':'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b','spc':'be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff','core':'177daa796b2f7a95c52e595f95ab664689f16e820151c4d512ddcaba307369b7','runner':'024045ac9bf057ef74e3f089f141a1742c73a471e04261ed2083dd1e207f0a96','state':'2c5d7a1c638786836556b25a6a46a77c9526d28fdd0817e77315fd595909b7ac'}
 for k,h in pins.items():require(sha(getattr(a,k).read_bytes())==h,k+' input identity')
 cases={'cold30':[0x30],'transitions':[0x30,0,0x30,0x15,0x30,0x23,0x30,0x30],'control_predecessor':[0,0x15,0x23,0x0d],'control_candidate':[0,0x15,0x23,0x0d]};results={}
 for name,songs in cases.items():
  d=a.work/name;identity=json.loads((d/'identity.json').read_text());result=json.loads((d/'result.json').read_text());log=(d/'runner.log').read_text()
  require(identity['exit_code']==0 and result['api_pass']and identity['diagnostic_count']==0,name+' runtime')
  require(not any(x in log for x in ['LuaException','stack traceback','Script failed','assertion failed']),name+' Lua error')
  for filename,h in identity['artifacts'].items():require(sha((d/filename).read_bytes())==h,name+' changed artifact '+filename)
  for key in ['core','runner']:require(identity['inputs'][key]['sha256']==pins[key],name+' runtime identity')
  if name!='cold30':require(identity['inputs']['source_state']['sha256']==pins['state'],name+' source identity')
  for filename in ['observer.lua','run_probe.py']:
   actual=Path(__file__).with_name('unit9_song30_transfer_probe.lua'if filename=='observer.lua'else filename);require(identity['inputs'][filename]['sha256']==sha(actual.read_bytes()),name+' source changed '+filename)
  expected_rom='2cc40a6fd8980f741e12eb9ec14dd7611d3faa8b2d3e04791e0c148a7e52aaf7'if name=='control_predecessor'else'8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77'
  require(identity['inputs']['rom']['sha256']==expected_rom,name+' tested ROM identity')
  require(identity['songs']==songs and result['requests']==result['returns']==len(songs),name+' request list')
  rows=readtrace(d/'trace.tsv');writes=(d/'setup.tsv').read_text().splitlines();require(len(writes)==4*len(songs),name+' setup count')
  for i,line in enumerate(writes):
   req,frame,addr,old,new=line.split('\t');n=i//4;off=i%4;require(int(req)==n+1 and int(addr,16)==0x1700+off and int(new,16)==[1,songs[n],15,0][off],name+' setup whitelist')
  require(not(d/'unsolicited.tsv').read_text(),name+' unexpected request')
  requests=[reqcheck(d,n,song,orig,accepted)for n,song in enumerate(songs,1)]
  final=(d/'final.ram').read_bytes()
  if name=='cold30':
   before=(d/'request01_before.ram').read_bytes();require(result['bootstrap_entries']==1 and before[0x1740:0x1760]==bytes(32)and word(before,0x1760)==0x4800 and before[0x1705]==255,'native cold cache')
   require([x['start']for x in requests[0]['logical_samples']]==['4800','587D'],'cold physical sample placement')
  else:
   restored=(d/'restored.ram').read_bytes();require(final[:0x1200]==restored[:0x1200]and final[0x1ff00:]==restored[0x1ff00:],name+' post-input gameplay state');require(final[0x180a:0x180c]==bytes(2)and final[0x18f6:0x18f8]==bytes(2),name+' pending event')
  results[name]=dict(result=result,diagnostics=0,requests=requests,evidence={filename:dict(sha256=h,bytes=(d/filename).stat().st_size)for filename,h in identity['artifacts'].items()})
 # Exact paired controls, without masking any WRAM/SPC/DSP/state/packet/trace bytes.
 left=a.work/'control_predecessor';right=a.work/'control_candidate';compared=[]
 for f in sorted(left.iterdir()):
  if f.is_file()and f.suffix in ['.ram','.spcram','.dsp','.state','.bin','.tsv','.png']:
   require(f.read_bytes()==(right/f.name).read_bytes(),'paired existing-song regression '+f.name);compared.append(f.name)
 negatives=semantic_negatives(a.work/'cold30',orig,accepted)
 report=dict(semantic_negative_guards=negatives,status='BOUNDED_NATIVE_SONG30_TRANSFER_SELECTION_PASS',repository_ref='99799366df5bb969941853e6ffef83021a442e4f',inputs=pins,candidate_sha256='8d2bb18cca42647b594d35b271e44e54649d623f07dc5c3e369d45b0e00fad77',runs=results,paired_control=dict(songs=['00','15','23','0D'],exact_files=compared,masked_bytes=0),limits=['Explicit four-byte game-side request seam at naturally reached original service callers; not natural Sheraha selection.','No SPC RAM preloading, Lua port writes or CPU-entry forcing.','Transfer, logical samples and native return verified; no additional pitch/KON/KOFF/two-loop or human listening approval.','Existing-song controls use prior Unit9 target, not a full original-game regression.','Temporary data-only PoC placement; no Unit10 production layout approval.','Supplied core hash verified; exact source-to-binary rebuild provenance unproved.','Cold boot and one prepared quiescent field source; no full-story traversal.'],observer_correction='Metadata phase begins04:84C6, not static preparation04:84C5.')
 out=a.work/'runtime_evidence.json'
 if a.verify_only:require(json.loads(out.read_text())==report,'saved aggregate mismatch')
 else:out.write_text(json.dumps(report,indent=2)+'\n')
 print(report['status'],len(compared),'exact control artifacts')
if __name__=='__main__':main()
