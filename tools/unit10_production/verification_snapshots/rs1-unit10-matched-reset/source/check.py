"""Read-only verification of the two exact continuous observations; no emulator."""
from pathlib import Path
from collections import Counter
import hashlib,json,re,argparse
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):return dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size)
def readj(p):return json.loads(p.read_text())
def need(x,m):
    if not x:raise ValueError(m)
def w(b,a):return int.from_bytes(b[a:a+2],'little')
def rows(p):
    out=[]
    for line in p.read_text().splitlines():
        q=line.split('\t');out.append(dict(frame=int(q[0]),tag=q[1],**dict(x.split('=',1)for x in q[2:])))
    return out
def counters(p):
    out=[]
    for line in p.read_text().splitlines():
        f,tag,a,rc,wc,value,pc=line.split('\t');out.append(dict(frame=int(f),tag=tag,offset=a,read_count=int(rc),write_count=int(wc),value=value,callback_cpu_pc=pc))
    return out
def selected(p):
    out=[]
    for line in p.read_text().splitlines():
        f,epoch,a,value,pc,rc,wc,*extra=line.split('\t');out.append(dict(frame=int(f),epoch=epoch,offset=a,value=value,callback_cpu_pc=pc,read_count=int(rc),write_count=int(wc),**dict(x.split('=',1)for x in extra)))
    return out
def diagnostics(d):
    intervals=Counter();marker='before_first_marker';events=[];addresses=[]
    for line in (d/'stdout.log').read_text().splitlines():
        if line.startswith('RS1_MARKER '):marker=line;events.append(line)
        for a in re.findall(r'Uninitialized memory read: \$([0-9A-Fa-f]{6})',line):
            addresses.append(a);intervals[marker]+=1
    stderr_addrs=re.findall(r'Uninitialized memory read: \$([0-9A-Fa-f]{6})',(d/'stderr.log').read_text())
    return dict(total=len(addresses)+len(stderr_addrs),stdout_count=len(addresses),stderr_unplaced_count=len(stderr_addrs),unique=len(set(addresses+stderr_addrs)),by_preceding_stdout_marker=dict(intervals),marker_count=len(events),first16=(addresses+stderr_addrs)[:16])
def serialization(r,s):
    # Native active-character packing in unchanged SAVE body 00:8652–8796.
    direct=[];compressed=[]
    def compress(a,b):
        expected=bytearray(15)
        for j in range(5):
            k=2*j;flag=0
            if r[a+k]|r[a+k+10]|r[a+k+20]==0:k+=1;flag=0x80
            expected[j]=r[a+k]|flag;expected[j+5]=r[a+k+10];expected[j+10]=r[a+k+20]
        compressed.append(dict(ram=[a,a+30],sram=[b,b+15],equal=bytes(expected)==s[b:b+15]))
    for i in range(6):
        a=i*0x80;b=i*0x4c
        for rw,sw,n in [(a,b,8),(a+0xa,b+8,20),(a+0x44,b+0x2b,33)]:
            direct.append(dict(ram=[rw,rw+n],sram=[sw,sw+n],equal=r[rw:rw+n]==s[sw:sw+n]))
        compress(a+0x26,b+0x1c)
    for i in range(23):
        a=0x30a+i*0x80;b=0x1c8+i*0x44
        for rw,sw,n in [(a,b,20),(a+0x3a,b+0x23,33)]:
            direct.append(dict(ram=[rw,rw+n],sram=[sw,sw+n],equal=r[rw:rw+n]==s[sw:sw+n]))
        compress(a+28,b+20)
    need(all(x['equal']for x in direct),'Direct native packed character serialization')
    need(all(x['equal']for x in compressed),'Native compressed character serialization')
    need(r[0x1000:0x11fc]==s[0x800:0x9fc],'Native event block serialization')
    need(sum(w(s,a)for a in range(0,0x9fc,2))&65535==w(s,0x9fc),'Native slot checksum')
    need(s[0x9fe:0xa00]==b'\xcd\xcd','Native slot terminator')
    need(s[0x7e4:0x800]==bytes(0x1c),'Native zero-filled slot padding')
    need(w(s,0x1e00)==0,'Saved selected slot 0')
    return dict(direct_character_spans=direct,compressed_character_spans=compressed,event_block508_equal=True,slot_checksum_valid=True,terminator_CDCD=True,selected_slot=w(s,0x1e00),compressed_middle30_to15='Native zero-triplet chooses high bytes and stores marker bit 0x80; independently reproduced for all 29 records.')
def deserialization(r,s):
    direct=[];expanded=[];derived=[]
    def expand(a,b):
        checked=0
        for j in range(5):
            flag=bool(s[b+j]&0x80);k=2*j
            if flag:
                for q in [0,10,20]:need(r[a+k+q]==0,'Expanded zero low byte');checked+=1
                k+=1
            for q,t in [(0,s[b+j]&0x7f),(10,s[b+j+5]),(20,s[b+j+10])]:need(r[a+k+q]==t,'Expanded selected stat byte');checked+=1
        expanded.append(dict(ram_start=a,sram_start=b,defined_bytes_checked=checked,equal=True))
    for i in range(29):
        if i<6:
            a=i*0x80;b=i*0x4c;regions=[(a,b,8),(a+0xa,b+8,20),(a+0x44,b+0x2b,33)];cp=(a+0x26,b+0x1c);dp=(a+0x1e,b+0x14)
            for offset,value in [(8,0),(0x71,0x7e),(0x7b,0x7e)]:need(w(r,a+offset)==value,'Native LOAD active derived word')
        else:
            a=0x30a+(i-6)*0x80;b=0x1c8+(i-6)*0x44;regions=[(a,b,20),(a+0x3a,b+0x23,33)];cp=(a+28,b+20);dp=(a+20,b+12)
        for x,y,n in regions:
            need(r[x:x+n]==s[y:y+n],'LOAD direct packed character span');direct.append(dict(ram=[x,x+n],sram=[y,y+n],equal=True))
        x,y=dp;need(r[x:x+8]==s[y:y+8],'LOAD derived stats copy');derived.append(dict(ram=[x,x+8],sram=[y,y+8],equal=True));expand(*cp)
    need(r[0x1000:0x11fc]==s[0x800:0x9fc],'LOAD native event block')
    return dict(direct=direct,derived_stat_copies=derived,expanded=expanded,event_block508_equal=True,scope='Only native LOAD-written bytes; unused high bytes in unflagged compressed pairs are not equated.')
def case(v,plan):
    d=ROOT/v;pre=readj(d/'preflight.json');rt=readj(d/'runtime.json');result=readj(d/'result.json');tr=rows(d/'trace.tsv')
    for k,x in pre['inputs'].items():need(sha(Path(x['path']).read_bytes())==x['sha256'],'Pinned '+v+'/'+k)
    for n,h in rt['files'].items():need(sha((d/n).read_bytes())==h,'Output identity '+v+'/'+n)
    need(pre['cold_boot']and not pre['state_restore']and not pre['memory_injection']and not pre['setup_mutations'],'Continuous cold scope')
    need(rt['exit_code']==0 and not rt['timeout']and rt['seconds']<360,'Bounded runtime')
    need(result['result']=='MATCHED_COLD_SAVE_RESET_LOAD_FIELD','Complete route '+v)
    need(result['loads']==14 and result['menu_loads']==6 and result['last_title_loads']==4 and result['saves']==result['save_returns']==result['resets']==1,'Exact native transaction count')
    need(result['frames']<2400 and result['game_value_writes']==result['state_restores']==0,'Caps / no mutation')
    need(result['menu_base']==result['cold_actual']+180 and result['reset_frame']==result['menu_base']+750 and result['frames']==result['final_actual']+95,'Anchored route timing')
    entries=[x for x in tr if x['tag']=='LOAD_ENTRY'];returns=[x for x in tr if x['tag']=='LOAD_RETURN'];saves=[x for x in tr if x['tag']=='SAVE_ENTRY'];saver=[x for x in tr if x['tag']=='SAVE_RETURN']
    need(len(entries)==len(returns)==14 and len(saves)==len(saver)==1,'Hook/return counts')
    need([int(x['a'],16)&3 for x in entries]==[0,1,2,0,0,1,2,0,1,2,0,1,2,0],'Preview/actual slot ordering')
    need([x['classification']for x in entries]==['title_preview']*3+['title_actual']+['menu_preview']*6+['title_preview']*3+['title_actual'],'Phase classification')
    for en,ret in list(zip(entries,returns))+list(zip(saves,saver)):
        need(en['index']==ret['index']and en['phase']==ret['phase'],'Matched return binding')
        need(int(ret['sp'],16)==int(en['sp'],16)+2 and ret['pc']=='00:'+en['return_pc'],'Native JSR/RTS ABI')
    need(all(x['pc']=='00:8797'for x in entries)and saves[0]['pc']=='00:8652'and saver[0]['pc']=='00:C8A6','Common native boundaries')
    initial=Path(pre['inputs']['sram']['path']).read_bytes();ref=Path(pre['inputs']['reference_ram']['path']).read_bytes()
    need(sha(initial)=='80ddd73d546f3c3215c32c611c12ee5c30d49a94f69e66f0c2b852f7b71e3985','Exact input SRAM')
    need(pre['initial_save_file']['sha256']==rt['initial_sram_sha256']==sha(initial),'Fresh same save')
    captures={n:(d/(n+'.ram')).read_bytes()for n in ['load_4_return','cold_field','save_1_entry','save_1_return','pre_reset','load_14_return','final']}
    protected={}
    for n,b in captures.items():
        need(len(b)==0x20000,'Full RAM '+n)
        protected[n]={k:b[a:z]==ref[a:z]for k,(a,z)in plan['protected_spans'].items()}
        need(all(protected[n].values()),'Protected saved data '+v+'/'+n)
    for n in ['cold_field','pre_reset','final']:
        b=captures[n];need(w(b,0x15e0)==0x15 and w(b,0x100b)==0x4e42 and b[0x129b]==b[0x1684]==0,'Stable port field')
        need(b[0x1ff00:0x1ff12]==bytes(18),'No live candidate context')
    saved=(d/'save_1_return.sram').read_bytes();ser=serialization(captures['save_1_entry'],saved)
    need(saved[0xa00:0x1e00]==initial[0xa00:0x1e00]and saved[0x1e02:]==initial[0x1e02:],'Other slots and SRAM outside slot selector preserved')
    ser['untouched_other_slots_and_outside_selector']=True
    need((d/'load_4_return.sram').read_bytes()==initial,'Cold actual LOAD preserves input SRAM')
    need(captures['load_4_return'][0x1000:0x11fc]==initial[0x800:0x9fc],'Cold actual native block')
    loaded={n:deserialization(captures[n],s)for n,s in [('load_4_return',initial),('load_14_return',saved)]}
    for n in ['pre_reset','load_14_return','final']:need((d/(n+'.sram')).read_bytes()==saved,'Saved SRAM survives '+n)
    need(captures['load_14_return'][0x1000:0x11fc]==saved[0x800:0x9fc],'Actual reload restored saved event block')
    savefile=Path(pre['initial_save_file']['path']);need(savefile.read_bytes()==saved and sha(saved)==rt['final_save_file_sha256'],'Disk save persisted')
    writes=[x.split('\t')for x in(d/'sram_writes.tsv').read_text().splitlines()]
    need(writes and all(x[4]=='menu' and saves[0]['frame']<=int(x[0])<=saver[0]['frame']for x in writes),'Only normal SAVE wrote SRAM')
    dg=diagnostics(d);need(dg['total']==rt['diagnostics']and dg['unique']==rt['unique_diagnostic_addresses'],'Diagnostic count')
    need(dg['marker_count']==len(tr),'Ordered stdout phase markers')
    count=counters(d/'counters.tsv');sel=selected(d/'selected_reads.tsv')
    need(len(count)>0 and len(sel)>0,'Read metadata captured')
    # Input timing is checked against each established, independently classified phase.
    menu_inputs=[x for x in tr if x['tag'].startswith('INPUT_')and x['phase']=='menu']
    observed=[(x['frame']-result['menu_base'],x['tag'][6:].lower())for x in menu_inputs]
    expected=[(f,key)for a,z,key in plan['menu_inputs']for f in range(a,z)]
    need(observed==expected,'Exact approved menu input sequence')
    native=[{k:x[k]for k in ['frame','tag','phase','pc','a','x','y','p','d','db','sp','stack4','classification','index','masterClock','memoryClock']}for x in tr if x['tag']in ['LOAD_ENTRY','LOAD_RETURN','SAVE_ENTRY','SAVE_RETURN']]
    return dict(result=result,runtime={k:rt[k]for k in ['exit_code','timeout','seconds','diagnostics','unique_diagnostic_addresses']},protected=protected,serialization=ser,deserialization=loaded,saved_sram_sha256=sha(saved),saved_sram_changed_offsets=[f'{i:04X}'for i,(a,b)in enumerate(zip(initial,saved))if a!=b],native_boundaries=native,diagnostics=dg,selected_reads=sel,counter_samples=count,SRAM_write_count=len(writes),artifacts={p.name:ident(p)for p in d.iterdir()if p.is_file()}),captures
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--variant',choices=['original','candidate']);arg=ap.parse_args()
    plan=readj(ROOT/'plan.json');need(all(plan['checks'].values())and all(plan['prior_LOAD_checks'].values()),'Static source gates')
    cases={};captures={}
    for v in ([arg.variant]if arg.variant else ['original','candidate']):cases[v],captures[v]=case(v,plan)
    if arg.variant:
        out=dict(status='ONE_CONTINUOUS_CASE_VERIFIED',variant=arg.variant,case=cases[arg.variant]);(ROOT/arg.variant/'checked.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(status=out['status'],variant=arg.variant,result=cases[arg.variant]['result'],runtime=cases[arg.variant]['runtime'])));return
    a,b=cases['original'],cases['candidate']
    abi_keys=['tag','phase','pc','a','x','y','p','d','db','sp','stack4','classification','index']
    abi_diff=[]
    for x,y in zip(a['native_boundaries'],b['native_boundaries']):
        delta={k:[x[k],y[k]]for k in abi_keys if x[k]!=y[k]}
        if delta:abi_diff.append(dict(tag=x['tag'],index=x['index'],differences=delta))
    pair={stage:{n:captures['original'][stage][a:z]==captures['candidate'][stage][a:z]for n,(a,z)in plan['protected_spans'].items()}for stage in captures['original']}
    images={n:dict(byte_equal=(ROOT/'original'/n).read_bytes()==(ROOT/'candidate'/n).read_bytes(),original=ident(ROOT/'original'/n),candidate=ident(ROOT/'candidate'/n))for n in ['cold_field.png','save_1_return.png','pre_reset.png','final.png']}
    correction=readj(ROOT/'observer_correction.json')
    summary=dict(status='BOUNDED_MATCHED_CONTINUOUS_SAVE_RESET_CONTROL_VERIFIED',launches=3,completed_pair_launches=2,observer_corrections=1,correction=correction,no_MSS_restore=True,no_game_value_writes=True,frames_cap_each=2400,seconds_cap_each=360,cases=cases,paired_protected_spans=pair,paired_native_ABI_differences=abi_diff,paired_saved_SRAM_equal=a['saved_sram_sha256']==b['saved_sram_sha256'],screenshot_comparison=images,plan=ident(ROOT/'plan.json'),sources={p.name:ident(p)for p in(ROOT/'source').iterdir()if p.is_file()},limits=['One preserved original observer attempt stopped at the unchanged menu cap before reset; one allowed causal snapshot-context correction, then the complete matched pair. No cap extension or input change.','Only this exact saved game and ordinary cold/load/save/reset/load route; no universal absence-of-regression conclusion.','Whole random/unused cold WRAM is deliberately not compared.','Selected read callbacks report post-read public counts and callback CPU PC, not guaranteed instruction-start PC or CPU-versus-DMA attribution.','Private detector enable state was not sampled. Pinned logger masterClock-dependent enable gate and first-read behavior remain important; zero warnings does not prove all game bytes initialized.','This pair does not causally explain every earlier 25,700 warning in the MSS-restored continuation.','No final adoption, Git integration, publication, or human acceptance is claimed.'])
    unexpected=[]
    if abi_diff:unexpected.append('native_ABI_difference')
    if not all(all(x.values())for x in pair.values()):unexpected.append('protected_data_difference')
    if not summary['paired_saved_SRAM_equal']:unexpected.append('saved_SRAM_difference')
    if a['diagnostics']['total']!=b['diagnostics']['total']:unexpected.append('diagnostic_count_difference')
    if unexpected:summary['status']='STOP_UNEXPECTED_PAIRED_DIFFERENCE';summary['unexpected_differences']=unexpected
    summary['endpoint_qualification']='Post-reset actual LOAD plus 95 frames has native map=0015, XY=4E42, depth/mode=0 and verified saved data, but the screenshot is black. This matches the previous 1302-frame SAVE/reset endpoint. Initial cold field and pre-reset harbor are rendered. No claim of rendered post-reset harbor or endpoint extension.'
    summary['limits'].append(summary['endpoint_qualification'])
    (ROOT/'evidence.json').write_text(json.dumps(summary,indent=2)+'\n')
    compact=dict(status=summary['status'],launches=3,completed_pair_launches=2,observer_corrections=1,cases={v:dict(result=x['result'],runtime=x['runtime'],saved_SRAM_sha256=x['saved_sram_sha256'],saved_SRAM_changed_offsets=x['saved_sram_changed_offsets'])for v,x in cases.items()},paired_native_ABI_differences=abi_diff,paired_protected_spans_equal=all(all(x.values())for x in pair.values()),paired_saved_SRAM_equal=summary['paired_saved_SRAM_equal'],screenshot_byte_equal={n:x['byte_equal']for n,x in images.items()},limits=summary['limits'])
    (ROOT/'summary.json').write_text(json.dumps(compact,indent=2)+'\n');print(json.dumps(compact,indent=2))
if __name__=='__main__':main()
