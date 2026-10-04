#!/usr/bin/env python3
"""Portable read-only numeric checker for the bounded six-NPC pair."""
import argparse,csv,json,re
from collections import Counter
from pathlib import Path
from fixture import build,need,sha,ROUTES,COUNTS,PREFIX,STABLE,ORIGINAL,SENTINEL,END
from semantics import check as offline

def get(p):return json.loads(p.read_text())
def ledger(d,initial):
 need(len(initial)==0x20000,'exact128KiBentry');ram=bytearray(initial);last={};count=0;witnesses=Counter();r_updates={a:[]for a in range(7,13)};checked=set();render_last={};last_render_init=None;txt=(d/'abi.tsv').read_text();snaps=[(name,int(t),int(n))for name,t,n in re.findall(r'^SNAPSHOT\t([^\t]+)\ttick=(\d+)\twrites=(\d+)$',txt,re.M)];byseq={}
 for name,t,n in snaps:byseq.setdefault(n,[]).append((name,t))
 def snapshot(n):
  for name,t in byseq.get(n,[]):
   blob=(d/(name+'.ram')).read_bytes();need(len(blob)==0x20000 and bytes(ram)==blob,'full WRAM snapshot replay '+name);checked.add((name,t,n))
 snapshot(0)
 with (d/'all_writes.tsv').open()as f:
  for row in csv.DictReader(f,delimiter='\t'):
   count+=1;a=int(row['address'],16);need(0<=a<0x20000,'normalized WRAM range');need(int(row['seq'])==count and int(row['before'],16)==ram[a],'full write sequence/before');ram[a]=int(row['value'],16);last[a]=row
   pc=int(row['nextpc'].replace(':',''),16);act=int(row['actor'],16);tick=int(row['tick']);witnesses[(a,int(row['before'],16),ram[a],pc,act,tick)]+=1
   if a==0x18b0 or a in [0x1a9a,0x1a9b,0x1a9e,0x1a9f,0x1aca,0x1acb,0x1ace,0x1acf]:
    rendered=ram[0x1800];context=dict(rendered_actor=rendered,actor_y=ram[0x1128+2*rendered],hero_y=ram[0x100c],pc=f'{pc:06X}',update=tick,owner=row['owner'],before=int(row['before'],16),value=ram[a])
    if a==0x18b0 and pc==0x01d958:
     want=(((context['actor_y']-context['hero_y']+8)&255)*16-16)&65535;need(row['owner']=='ordinary'and ram[a]==want&255,'native renderer Y initialization');last_render_init=context|{'computed_word':want}
    render_last[a]=context|{'most_recent_Y_initialization':last_render_init}

   for actor in range(7,13):
    if a==0x1ed9+4+4*(actor-7):r_updates[actor].append((tick,int(row['before'],16),ram[a],pc))
   snapshot(count)
 need(len((d/'final.ram').read_bytes())==0x20000 and bytes(ram)==(d/'final.ram').read_bytes(),'complete128KiBwrite replay');need(len(checked)==len(snaps),'everydeclaredsnapshotreplayed');need(count==get(d/'result.json')['writes'],'writecount')
 return bytes(ram),last,snaps,count,witnesses,r_updates,render_last

def main():
 p=argparse.ArgumentParser()
 for n in ['stable','original','wsc','source-manifest','reference-ram','render-manifest','candidate-prefix','control-prefix','candidate','control','candidate-close','control-close','terminal','output']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--failures','--retained-failures',dest='retained_failures',type=Path,required=True)
 a=p.parse_args();stable=a.stable.read_bytes();original=a.original.read_bytes();source=get(a.source_manifest);need(sha(stable)==STABLE and sha(original)==ORIGINAL,'pinned originals')
 import importlib.util
 spec=importlib.util.spec_from_file_location('source_check',Path(__file__).resolve().parent/'check_source.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 need(module.build(original,a.wsc.read_bytes())==source,'exactauthoritativesource manifest')
 render_spec=importlib.util.spec_from_file_location('render_check',Path(__file__).resolve().parent/'check_render_retention.py');render_module=importlib.util.module_from_spec(render_spec);render_spec.loader.exec_module(render_module);render_source=get(a.render_manifest);need(render_module.build(original)==render_source,'exactrendererretentionsource')
 results={};finals={};lasts={};prefixes={};closures={};entries={};render_contexts={}
 for side,d,pre,close in [('candidate',a.candidate,a.candidate_prefix,a.candidate_close),('control',a.control,a.control_prefix,a.control_close)]:
  rom,m=build(stable,original,side)
  for span in source['source_spans']:
   if span['role']=='sfc':
    lo=int(span['file_start'],16);hi=int(span['file_end_exclusive'],16);need(rom[lo:hi]==original[lo:hi],'nativeSFCspanunchangedinactualROM')
  need((d/'probe.sfc').read_bytes()==rom and(pre/'probe.sfc').read_bytes()==rom and(close/'probe.sfc').read_bytes()==rom,'same own ROM at every boundary');need(m['fresh_own_ROM_prefix_required']and not m['compatibility_seam'],'freshprefixexplicit')
  pi=get(pre/'identity.json');pr=get(pre/'result.json');need(pi['exit_code']==0 and pi['diagnostic_count']==0 and pi['setup_game_writes']==130,'prefixprocess');need(pr['result']=='FRESH_OWN_ROM_ROUTE_ENTRY_BEFORE_FIRST_PUMP'and pr['native47']==36 and pr['native4a']==12,'natural native fragments');pt=(pre/'guard.tsv').read_text();need('PREFIX_COMPLETE\tpumps=336\t4A=12\t47=36'in pt,'freshprefix336');pe=(pre/'entry.ram').read_bytes();need(pe[0x129c:0x129e]==SENTINEL.to_bytes(2,'little')and pe[0x129f:0x12a1]==END.to_bytes(2,'little'),'genuinenewsourceend')
  ident=get(d/'identity.json');z=get(d/'result.json');need(ident['exit_code']==0 and ident['diagnostic_count']==0 and ident['setup_game_writes']==0,'activecleanobserverreadonly');need(ident['state']['sha256']==sha((pre/'entry.mss').read_bytes()),'ownentrystate');need(z['result']==('SIX_OFFICIAL_ROUTES_NATIVE_HIDE_POSITIVE_RETURN'if side=='candidate'else'EQUAL_WINDOW_HELD_CONTROL_RETURN')and 1<=z['pumps']<=344,'boundedpositive');need(z['pumps']==z['nmi']==z['rti']==z['after_rti']and z['irq']==0,'interruptclosure');need(z['calls']==8*z['pumps']and z['returns']==14*z['pumps']and z['owned_calls']==6*z['pumps'],'nativeordinaryselectedcounts');need(z['min_sp']>=0x1ea2,'conditional54stack')
  entry=(d/'entry.ram').read_bytes();need(entry==pe,'exactownentryRAM');need(entry[0xff40:0xff42]==bytes.fromhex('80b5'),'boundedEF27descriptor61source');final,last,snaps,count,witnesses,r_updates,render_last=ledger(d,entry);txt=(d/'abi.tsv').read_text()
  pubs=[dict(actor=int(act,16),slot=int(j),update=int(t),xy=xy,command=cmd,cursor=int(cur,16))for act,j,t,xy,cmd,cur in re.findall(r'^PUBLICATION\tactor=([0-9A-F]+)\tslot=(\d+)\ttick=(\d+)\txy=([0-9A-F]+)\tcommand=([0-9A-F]+)\tcursor=([0-9A-F]+)$',txt,re.M)]
  steps=[dict(actor=int(act,16),n=int(n),update=int(t),address=int(addr,16),before=int(old,16),value=int(v,16),pc=int(pc,16))for act,n,t,addr,old,v,pc in re.findall(r'^NATIVE_INCREMENT\tactor=([0-9A-F]+)\tn=(\d+)\ttick=(\d+)\taddress=([0-9A-F]+)\t([0-9A-F]+)->([0-9A-F]+)\tpc=([0-9A-F]+)$',txt,re.M)]
  hid=[(int(act,16),int(t),int(addr,16),int(old,16),int(v,16))for act,t,addr,old,v in re.findall(r'^HIDE_WRITE\tactor=([0-9A-F]+)\ttick=(\d+)\taddress=([0-9A-F]+)\t([0-9A-F]+)->([0-9A-F]+)$',txt,re.M)]
  oam=[(int(act,16),int(t),int(addr,16),int(pc,16))for act,t,addr,pc in re.findall(r'^OAM_HIDE\tactor=([0-9A-F]+)\ttick=(\d+)\taddress=([0-9A-F]+)\tpc=([0-9A-F]+)$',txt,re.M)]
  dma=[(int(act,16),int(t),int(ch),int(src,16),int(n))for act,t,ch,src,n in re.findall(r'^HIDE_NMI_DMA\tactor=([0-9A-F]+)\ttick=(\d+)\tchannel=(\d+)\tsource=([0-9A-F]+)\tbytes=(\d+)$',txt,re.M)]
  actors={}
  for act in range(7,13):
   n=COUNTS[act];xyoff=0x1127+2*act;q=0xa400+16*act;ap=[v for v in pubs if v['actor']==act];ast=[v for v in steps if v['actor']==act];ah=[v for v in hid if v[0]==act];ao=[v for v in oam if v[0]==act];ad=[v for v in dma if v[0]==act]
   need(final[0x143e+act]==8 and final[0x145d+act]==10 and final[0x147c+2*act:0x147e+2*act]==bytes.fromhex('ff00')and final[0x1400+act]==0 and final[0x14ba+2*act:0x14bc+2*act]==bytes(2)and final[0x14f8+2*act:0x14fa+2*act]==bytes(2),'awake drained definitions')
   actual_coord_changes=sum(v for k,v in witnesses.items()if k[0]in [xyoff,xyoff+1]and k[1]!=k[2]);actual_queue_changes=sum(v for k,v in witnesses.items()if q<=k[0]<=q+n and k[1]!=k[2]);actual_cursor_changes=sum(v for k,v in witnesses.items()if k[0]==0x1165+act and k[1]!=k[2])
   need(actual_coord_changes==(12 if side=='candidate'else 0)and actual_queue_changes==(len(ROUTES[act])+10 if side=='candidate'else 0)and actual_cursor_changes==(len(ROUTES[act])+1 if side=='candidate'else 1),'exhaustive selected coordinate/queue/cursor change counts')
   R=36*PREFIX[act];rr=[x for x in r_updates[act]if x[3]==m['labels']['R_write_'+str(act)]+2]
   need([(t,old,v)for t,old,v,pc in rr]==[(t+2,R-t,R-t-1)for t in range(R)],'sourceeligibleprefixcountdown')
   if side=='candidate':
    need(ap and ap[0]['update']==2+R,'measuredofficialeligibleclockstagger')
    need([(v['slot'],v['xy'],v['command'],v['cursor'])for v in ap]==[(j,xy.to_bytes(2,'little').hex().upper(),f'{cmd:02X}',j)for j,(xy,cmd)in enumerate(ROUTES[act],1)],'official peractor publications')
    expected=[];xy=ROUTES[act][0][0]
    for endpoint,cmd in ROUTES[act][:-1]:
     axis=xyoff+(cmd>>4==1);delta=-1 if cmd>>4==3 else 1;pc={1:0x01c4a1,3:0x01c57d,4:0x01c5ef}[cmd>>4]
     for _ in range(cmd&15):expected.append((axis,delta,pc))
    need(len(ast)==10 and [(x['address'],x['value']-x['before'],x['pc'])for x in ast]==expected,'ten exact native unit steps')
    actual_simple={(k[0],k[1],k[2],k[3],k[5])for k,v in witnesses.items()if v>0}
    for v in ap:need((q+v['slot'],0,int(v['command'],16),m['labels']['publish_'+str(act)+'_'+str(v['slot'])]+4,v['update'])in actual_simple,'singlebytepublicationactualledgerwriter')
    for x in ast:need(witnesses[(x['address'],x['before'],x['value'],x['pc'],act,x['update'])]>0,'stepactualledgerwriter')
    need(len(ah)==2 and {x[2]for x in ah}=={xyoff,xyoff+1}and all(x[4]==128 for x in ah),'nativehide2bytes')
    for _,t,addr,old,v in ah:need(witnesses[(addr,old,v,0x01c43d,act,t)]>0,'hideactualC43Dledgerwriter')
    need(witnesses[(0x1165+act,n-3,n,0x01c455,act,ah[0][1])]>0,'native02cursorconsumesthree')
    oamoffs=[0,1,4,5,8,9,12,13];oampcs=[0x01e3f7,0x01e3fa,0x01e3ff,0x01e402,0x01e407,0x01e40a,0x01e40f,0x01e412];need({x[2]for x in ao}=={0x1a00+16*act+j for j in oamoffs}and all(x[3]==oampcs[oamoffs.index(x[2]-0x1a00-16*act)]for x in ao),'nativeOAM8writers')
    oam_actual={(k[0],k[3],k[5])for k,v in witnesses.items()if k[2]==0xf0 and v>0}
    for _,t,addr,pc in ao:need((addr,pc,t)in oam_actual,'OAMactualF0ledgerwriter')
    need(ad and all(x[2:]==(6,0x1a00,544)for x in ad),'actualnativeOAMdelivery');need(min(x[1]for x in ao)>max(x[1]for x in ah)and min(x[1]for x in ad)>min(x[1]for x in ao),'hide/render/NMI causal order')
    expectedq=bytes([n])+bytes([cmd&0xf0 for xy,cmd in ROUTES[act][:-1]])+bytes.fromhex('02808000');need(final[xyoff:xyoff+2]==b'\x80\x80'and final[0x1165+act]==n and final[q:q+n+1]==expectedq,'exactnativequeuefinal')
   else:need(not ap and not ast and not ah and final[xyoff:xyoff+2]==entry[xyoff:xyoff+2]and final[0x1165+act]==1 and final[q:q+n+1]==entry[q:q+n+1],'heldcontrolactor')
   actors[f'{act:02X}']=dict(publications=ap,unit_steps=ast,hide_updates=[x[1]for x in ah],first_oam_update=min((x[1]for x in ao),default=None),first_dma_update=min((x[1]for x in ad),default=None))
  need(z['publications']==len(pubs)and z['increments']==len(steps)and z['hide_writes']==len(hid),'aggregateactualcounts')
  ci=get(close/'identity.json');cz=get(close/'result.json');need(ci['exit_code']==0 and ci['diagnostic_count']==0 and ci['state']['sha256']==sha((d/'final.mss').read_bytes()),'closurelineage');need(cz['result']=='NATIVE_CALLER_EPILOGUE_CLOSED_ZERO_PUMPS'and cz['frames']==0 and cz['writes']==0 and cz['sp']==0x1f0d and(close/'final.ram').read_bytes()==final,'zero frame epilogue')
  need(cz['a']==int.from_bytes(entry[0x1f0b:0x1f0d],'little')and cz['x']==int.from_bytes(entry[0x1f09:0x1f0b],'little')and cz['y']==int.from_bytes(entry[0x1f07:0x1f09],'little')and cz['p']==entry[0x1f0d],'actualcallerregisterrestore')
  prefixes[side]=pr|dict(rom_sha256=sha(rom),entry_sha256=sha((pre/'entry.mss').read_bytes()),entry_ram_sha256=sha(pe),own_prefix_updates=336);closures[side]=cz;results[side]=z|dict(actors=actors,snapshots=[dict(name=n,update=t,writes=w)for n,t,w in snaps],raw_before_errors=0,all_WRAM_replayed=True,NMI_duration_max=max(map(int,re.findall(r'^NMI_AFTER_RTI\t[^\n]*duration=(\d+)',txt,re.M))));finals[side]=final;lasts[side]=last;entries[side]=entry;render_contexts[side]=render_last
 need(entries['candidate']==entries['control'],'pairidenticaldepartureentry');need(results['candidate']['pumps']==results['control']['pumps'],'equalexposure')
 allowed={};
 for act in range(7,13):
  for off in [0,1]:allowed[0x1127+2*act+off]='actor coordinates'
  allowed[0x1165+act]='native cursor'
  for j in range(1,len(ROUTES[act])+1):allowed[0xa400+16*act+j]='route payload'
  for j in [0,1,4,5,8,9,12,13]:allowed[0x1a00+16*act+j]='native OAM coordinates'
 for off in range(0x1ea2,0x1ed9):allowed[off]='dead transient stack'
 allowed[0x18b0]='retained ordinary renderer screen-Y workspace'
 for act in [9,12]:
  for j in [10,11,14,15]:allowed[0x1a00+16*act+j]='retained hidden native OAM tile/attribute'
 for side in ['candidate','control']:
  rc=render_contexts[side];ctx=rc[0x18b0];initial=ctx['most_recent_Y_initialization'];expectactor=7 if side=='candidate'else 12
  need(ctx['owner']=='ordinary'and ctx['pc']=='01DA06'and ctx['rendered_actor']==expectactor and initial['rendered_actor']==expectactor and initial['update']==ctx['update']and initial['pc']=='01D958'and ctx['before']==initial['computed_word']and ctx['value']==ctx['before']-1 and finals[side][0x18b0]==ctx['value'],'exact retained B0 source/lifetime/actor')
  for actor in [9,12]:
   for j in [10,11,14,15]:
    addr=0x1a00+16*actor+j;v=rc[addr];need(v['owner']=='ordinary'and v['rendered_actor']==actor and v['pc']==('01DFD0'if j<12 else'01DFF5')and finals[side][addr]==v['value'],'exact retained OAMword actor/writer')
    if side=='candidate':need(v['update']<min(results[side]['actors'][f'{actor:02X}']['hide_updates'])and all(finals[side][0x1a00+16*actor+k]==0xf0 for k in [0,1,4,5,8,9,12,13]),'retained tilebytes invisible after native hide')

 attribution=[]
 for off,(x,y)in enumerate(zip(finals['candidate'],finals['control'])):
  if x==y:continue
  need(off in allowed,'unattributedpairedWRAMdomain '+hex(off));left=lasts['candidate'].get(off);right=lasts['control'].get(off);need(left is not None or right is not None,'actualwriterexists');attribution.append(dict(address=f'{off:05X}',candidate=f'{x:02X}',control=f'{y:02X}',category=allowed[off],candidate_writer=left,control_writer=right))
 ti=get(a.terminal/'identity.json');tz=get(a.terminal/'result.json');need(ti['exit_code']==0 and ti['diagnostic_count']==0 and tz['result']=='OBSERVER_TERMINAL_ZERO_STEPS_SINGLE_CAPTURE'and tz['pumps']==0 and tz['writes']==0,'terminalsmoke')
 report=dict(status='SIX_OFFICIAL_STAGGERED_DEPARTURES_AND_HELD_CONTROL_VERIFIED',source_manifest_sha256=sha(a.source_manifest.read_bytes()),offline=offline(stable,original,a.reference_ram.read_bytes()),fresh_own_ROM_prefix=prefixes,runtime=results,epilogue_closures=closures,renderer_retention_source_sha256=sha(a.render_manifest.read_bytes()),renderer_retention_context={side:{f'{a:05X}':v for a,v in rc.items()}for side,rc in render_contexts.items()},ledger_actor_note='Ordinary actor column is scheduler context; renderer actor is reconstructed from DP00 and OAM destination, not that column.',retained_observer_failures=get(a.retained_failures),paired_differences=len(attribution),actual_writer_attribution=attribution,limits=['Bounded artificial Unit9 endpoint probe only.','No041F/text,B8stage2,mapreload,fullstory,Unit9wholePASS,stableadoption,Unit10,commonhook,newpersistentRAM,orFFcontractchange.','Update344 is a failure ceiling and conditional prediction, not a success-only elapsed-time gate.'])
 a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(dict(status=report['status'],updates=results['candidate']['pumps'],differences=len(attribution))))
if __name__=='__main__':main()
