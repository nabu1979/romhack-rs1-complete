"""Offline MSS named-field extraction; never loads an emulator or restores a state."""
from pathlib import Path
import hashlib,json,zlib
ROOT=Path(__file__).resolve().parents[1];WORK=ROOT.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(p):return dict(path=str(p),sha256=sha(p.read_bytes()),bytes=p.stat().st_size)
def need(x,m):
    if not x:raise ValueError(m)
def read_mss(p):
    b=p.read_bytes();need(b[:4]==b'MSS\x01','MSS signature');found=[]
    for off in range(len(b)-1):
        if b[off]!=0x78 or b[off+1]not in (1,0x9c,0xda):continue
        try:
            z=zlib.decompressobj();payload=z.decompress(b[off:]);used=len(b)-off-len(z.unused_data)
        except zlib.error:continue
        if payload.startswith(b'cpu.a\x00'):found.append((off,used,payload))
    need(len(found)==1,'One named-state compressed stream')
    off,used,payload=found[0];i=0;out={}
    while i<len(payload):
        e=payload.index(0,i);key=payload[i:e].decode('ascii');n=int.from_bytes(payload[e+1:e+5],'little');start=e+5
        need(start+n<=len(payload)and key not in out and key,'Bounded unique TLV');out[key]=payload[start:start+n];i=start+n
    need(i==len(payload),'Complete named-state parse')
    return out,dict(compressed_offset=off,compressed_bytes=used,decoded_bytes=len(payload),decoded_sha256=sha(payload),named_fields=len(out))
def sample(p):
    fields,meta=read_mss(p);ram=p.with_suffix('.ram').read_bytes();need(fields['memoryManager.workRam']==ram,'MSS RAM equals paired observer RAM')
    def n(k):return int.from_bytes(fields[k],'little')
    keys=[k for k in fields if k.startswith('cpu.') or k.startswith('internalRegisters.enable')]
    keys+=['memoryManager.masterClock','memoryManager.hClock','ppu.forcedBlank','ppu.screenBrightness','ppu.scanline','ppu.frameCount','ppu.vramAddress','ppu.vramAddrIncrementOnSecondReg','ppu.mainScreenLayers','ppu.subScreenLayers','ppu.bgMode','dmaController.dmaPending','dmaController.needToProcess']
    sp=n('cpu.sp');cpu={k:n(k)for k in keys};stack=ram[sp+1:sp+17]
    vm=int.from_bytes(ram[0x126f:0x1272],'little')
    return dict(artifact=ident(p),paired_ram=ident(p.with_suffix('.ram')),parser=meta,paired_RAM_exact=True,state=cpu,stack16_hex=stack.hex(),vm_hex=f'{vm>>16:02X}:{vm&65535:04X}',fade_and_reconstruction={f'{x:04X}':ram[x]for x in [0x1880,0x18f6,0x1832,0x11ad]},WRAM_1282_1290=ram[0x1282:0x1290].hex(),WRAM_1700_1720=ram[0x1700:0x1720].hex(),WRAM_1800_1820=ram[0x1800:0x1820].hex(),PPU_blobs={k:sha(fields[k])for k in ['ppu.vram','ppu.oamRam','ppu.cgram']},native_event_sha256=sha(ram[0x1000:0x11fc])),fields
def main():
    paths={f'{v}_{n}':ROOT/v/(n+'.mss')for v in ['original','candidate']for n in ['cold_field','pre_reset','final']}
    paths['prior13_final']=WORK/'rs1-unit10-magic-strengthened/13_post_return_save/final.mss'
    cases={};raw={}
    for k,p in paths.items():cases[k],raw[k]=sample(p)
    a=raw['original_final'];b=raw['candidate_final']
    subset=[k for k in a if k.startswith('cpu.')or k.startswith('ppu.')or k.startswith('internalRegisters.')or k.startswith('memoryManager.')and k!='memoryManager.workRam']
    diff={k:(dict(original=a[k].hex(),candidate=b[k].hex())if len(a[k])<=8 else dict(bytes=len(a[k]),original_sha256=sha(a[k]),candidate_sha256=sha(b[k]),different_offsets=[i for i,(x,y)in enumerate(zip(a[k],b[k]))if x!=y]))for k in subset if a[k]!=b[k]}
    roms={v:Path(json.loads((ROOT/v/'preflight.json').read_text())['inputs']['rom']['path']).read_bytes()for v in ['original','candidate']}
    spans={}
    for label,start,end in [('NMI_entry_008488_0084AB',0x488,0x4ac),('VRAM_copy_01B088_01B0AE',0xb088,0xb0af),('map_reconstruction_release_01BD93_01BDC4',0xbd93,0xbdc5),('fade_arm_01B6EE_01B6FE',0xb6ee,0xb6ff),('fade_update_01B679_01B68E',0xb679,0xb68f),('NMI_vector_00FFEA',0x7fea,0x7fec)]:
        x=roms['original'][start:end];y=roms['candidate'][start:end];need(x==y,'Unchanged native source '+label);spans[label]=dict(file_offsets=[start,end],bytes_hex=x.hex(),sha256=sha(x),original_candidate_equal=True)
    report=dict(status='OFFLINE_NAMED_MSS_ENDPOINT_COMPARISON',runtime_launches=0,state_restores=0,method='Read existing MSS bytes, locate unique zlib named-state stream, parse NUL key + little-endian u32 size + value, validate complete parse and exact paired WRAM. This is file decompression only.',cases=cases,paired_final_selected_state_differences=diff,paired_final_PPU_memory_equal=all(a[k]==b[k]for k in ['ppu.vram','ppu.oamRam','ppu.cgram']),source_spans=spans,classification='Native rendering reconstruction remains in progress under forced blank; not an established input wait or rendered field.',basis=['Matched final PC00:8488 is native NMI entry. Stack22 A5 B0 01 identifies interrupted status22 and returnPC01:B0A5 with X3FA5.','Native01:B088–B0AE copies16KiB from7E:B000 to VRAM2118/2119 until X4000. X3FA5 leaves91 bytes in that transfer.','Prior13 final PC01:B0AC, X3FA4 is the same native copy loop; it also has forcedBlank1 and brightness0.','Initial cold-field snapshots have forcedBlank0 and brightness15, and visibly render the harbor.'],limits=['A single retained snapshot does not prove eventual completion or a duration bound for the remaining transition.','Do not describe final as playable or rendered harbor. No further runtime was launched.','No private detector enable field was extracted or inferred from these named state fields.'])
    report['source_backed_transition']={'NMI_vector':'00:FFEA=8884','interrupted_pc':'01:B0A5','remaining_bytes_in_current_copy':91,'caller_stack_returns':['01:BD58','01:802C'],'forced_blank_setup':'01:BADA/BADC writes80 to2100','downstream_release':'01:BDB4/BDB6 writes00 to2100','downstream_fade_arm':'01:BDB9 callsB6EE;11AD bit02 and1832=00','fade_update':'01:B536 dispatches bit02 toB679; increments1832 to0F, then clearsbit02','field_service_boundary':'01:80CE, return from JSL00:8003 at80CA','important_difference':'18F6=80 and1880=82 at1940frame endpoint versus18F6=00 and1880=12 in rendered cold field.'}
    per={}
    for v in ['original','candidate']:
        cold=raw[v+'_cold_field']['ppu.vram'][0x9800:0xa000];pre=raw[v+'_pre_reset']['ppu.vram'][0x9800:0xa000];final=raw[v+'_final']['ppu.vram'][0x9800:0xa000]
        per[v]=dict(cold_to_final_equal=cold==final,pre_reset_to_final_equal=pre==final,sha256=sha(final))
    need(all(x['cold_to_final_equal']and x['pre_reset_to_final_equal']for x in per.values()),'Existing VRAM9800:A000 per-ROM baseline')
    need(all(0x9800<=i<0xa000 for i in diff['ppu.vram']['different_offsets']),'Only baseline VRAM range differs')
    report['VRAM_difference_qualification']={'paired_difference_only_range':[0x9800,0xa000],'different_bytes':len(diff['ppu.vram']['different_offsets']),'each_run_unchanged_from_rendered_cold_field':per,'claim':'Full VRAM equality is not asserted. This per-ROM region already differs at rendered cold field and is unchanged through SAVE/reset. No private read/write-history assertion for this region.'}
    (ROOT/'endpoint_state.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(dict(status=report['status'],classification=report['classification'],paired_final_selected_state_differences={k:(v if 'bytes'not in v else dict(bytes=v['bytes'],different_bytes=len(v['different_offsets']),first_offset=v['different_offsets'][0],last_offset=v['different_offsets'][-1]))for k,v in diff.items()},cases={k:dict(cpu=f"{x['state']['cpu.k']:02X}:{x['state']['cpu.pc']:04X}",x=x['state']['cpu.x'],forcedBlank=x['state']['ppu.forcedBlank'],brightness=x['state']['ppu.screenBrightness'],masterClock=x['state']['memoryManager.masterClock'],vm=x['vm_hex'])for k,x in cases.items()}),indent=2))
if __name__=='__main__':main()
