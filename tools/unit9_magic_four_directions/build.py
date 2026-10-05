#!/usr/bin/env python3
"""Bounded four-contact adaptation. Explicit pinned inputs; no runtime."""
import argparse,json
from pathlib import Path
import fixture,prefix_fixture as prefix
from prefix_fixture import need,sha
from gate_source import gate
BASE='dffec46b679344bf0a3c170e2daa4213f462f54567e65da5461ad7047e0b876c'
OLD=[(0xd200,0xddf6),(0xe100,0xe200),(0xe220,0xe2f0),(0xe980,0xe9aa),(0xea00,0xf444),(0xf444,0xf64c),(0xf6e0,0xfaf1),(0xfc00,0xfd49)]
def off(a):return 0x118000+(a&0x7fff)
def build(base,stable,original,old_metadata):
 need(len(base)==0x200000 and sha(base)==BASE and old_metadata['sha256']==BASE,'current identity')
 prefix.CODE_BANK=0x23;prefix.DELEGATE=0xdd00;prefix.MASK_B9=True;prefix.FOUR=False
 old,om=fixture.build(stable,original,'candidate')
 for a,z in OLD:need(old[0x100000+a:0x100000+z]==base[off(a):off(z)],'historical source block '+hex(a))
 oldgate,_=gate(True);need(base[0x10e000:0x10e000+len(oldgate)]==oldgate,'historical proposal gate')
 need(old[0x114200:0x1143d7]==base[0x114200:0x1143d7],'historical event')
 prefix.FOUR=True
 staged,m=fixture.build(stable,original,'candidate');pm=m['prefix_metadata']
 newgate,gate_labels=gate(False,True)
 need(newgate[:4]==oldgate[:4] and newgate[-149:-5]==oldgate[-144:],'original gate body preserved')
 bridge=pm['bridge_labels']['entry']&65535;templates=pm['scene_labels']['frame_templates']&65535
 blocks=[(0xd200,0xd200+m['controller_bytes']),(0xe220,0xe2f0),(0xea00,0xea00+pm['scene_bytes']),(templates,templates+520),(0xf6e0,0xf6e0+m['gateway_bytes']),(0xfc00,0xfd49),(prefix.CONTACT_TABLE,prefix.CONTACT_TABLE+16),(bridge,bridge+pm['bridge_bytes'])]
 need(0xd200+m['controller_bytes']<=0xe100 and 0xea00+pm['scene_bytes']<=templates and templates+520<=0xf6e0 and 0xf6e0+m['gateway_bytes']<=0xfc00 and bridge+pm['bridge_bytes']<=0x10000,'all original capacity guards')
 spans=sorted(blocks);need(all(x[1]<=y[0] for x,y in zip(spans,spans[1:])),'nonoverlapping source blocks')
 owned={i for a,z in OLD for i in range(off(a),off(z))};b=bytearray(base);edits=[];growth=[]
 def edit(at,data,name):
  if base[at:at+len(data)]==data:return
  edits.append(dict(offset=at,bytes=len(data),name=name,before_sha256=sha(base[at:at+len(data)]),after_sha256=sha(data)));b[at:at+len(data)]=data
 for a,z in blocks:
  for i in range(off(a),off(z)):
   if i not in owned:need(base[i]==255,'verified FF growth '+hex(i));growth.append(i)
  edit(off(a),staged[0x100000+a:0x100000+z],'scene_'+hex(a))
 need(base[0x10e000+len(oldgate):0x10e000+len(newgate)]==bytes([255])*(len(newgate)-len(oldgate)),'gate growth FF')
 edit(0x10e000,newgate,'proposal_contact_guard')
 need(base[0x10e100:0x10e104]==bytes.fromhex('5c00e123'),'existing private dispatch')
 edit(0x10e100,bytes.fromhex('5c')+bridge.to_bytes(2,'little')+b'\x23','private_dispatch_only')
 need(base[0x114361:0x114363]==bytes.fromhex('30c7') and staged[0x114361:0x114363]==bytes.fromhex('00ff'),'same-length native-coordinate marker')
 edit(0x114361,bytes.fromhex('00ff'),'exact_speech_layout_marker')
 need(b[0x114200:0x114361]==base[0x114200:0x114361] and b[0x114363:0x1143d7]==base[0x114363:0x1143d7],'all other script bytes unchanged')
 need(staged[0x100000+templates:0x100000+templates+520]==old[0x10f444:0x10f64c],'same 520-byte stack templates')
 for j in range(13):
  a=old[0x10e220+16*j:0x10e230+16*j];c=staged[0x10e220+16*j:0x10e230+16*j]
  need(a[:4]==c[:4] and a[6:]==c[6:] and int.from_bytes(c[4:6],'little')-int.from_bytes(a[4:6],'little')==templates-0xf444,'only frame pointer relocation')
 for k in ['routes','counts','departure_order','fragment_hex','frame_hex','local_bytes','exposure_cap','script_end','speech_start','speech_wait','speech_close','queue_start','late_setter','final_sentinel']:need(m[k]==om[k],'unchanged '+k)
 need(b[off(0xe300):off(0xe362)]==base[off(0xe300):off(0xe362)],'cue unchanged')
 edit(0x7fdc,bytes(4),'checksum');cs=(sum(b)+510)&65535;b[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');edits[-1]['after_sha256']=sha(b[0x7fdc:0x7fe0])
 allowed={i for e in edits for i in range(e['offset'],e['offset']+e['bytes'])};delta={i for i,(x,y) in enumerate(zip(base,b)) if x!=y};need(delta<=allowed,'only declared changes')
 need(all(0x7fdc<=i<0x7fe0 for i in delta if i<0x100000),'only checksum changes original region')
 need(b[0x10e104:0x110000]==base[0x10e104:0x110000],'return helpers and historical cleanup unchanged')
 m.update(status='OFFLINE_FOUR_CONTACTS_BUILT_NOT_RUNTIME_VALIDATED',sha256=sha(b),base_sha256=BASE,gate_labels=gate_labels,gate_bytes=len(newgate),bridge_address=0x230000+bridge,layout_marker=0xc361,layout_resume=0xc363,contact_table=prefix.CONTACT_TABLE,contact_xy=list(prefix.CONTACT_XY),layout_operands=list(prefix.LAYOUT),relocated_blocks=blocks,new_common_hook=False,new_persistent_RAM=0,new_stack_bytes=0,changed_bytes=len(delta),verified_FF_growth=len(growth)+len(newgate)-len(oldgate),edits=edits,cue_labels=old_metadata['cue_labels'],cue_sentinel=old_metadata['cue_sentinel'],cue_dark=old_metadata['cue_dark'],cue_restored=old_metadata['cue_restored'])
 m['source_files']={n:sha((Path(__file__).parent/n).read_bytes()) for n in ['build.py','gate_source.py','fixture.py','prefix_fixture.py']}
 return bytes(b),m
def main():
 p=argparse.ArgumentParser()
 for n in ['base','base_metadata','stable','original','out']:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 a=p.parse_args();b,m=build(a.base.read_bytes(),a.stable.read_bytes(),a.original.read_bytes(),json.loads(a.base_metadata.read_text()));a.out.mkdir(parents=True,exist_ok=False);(a.out/'probe.sfc').write_bytes(b);(a.out/'build.json').write_text(json.dumps(m,indent=2)+'\n');print(json.dumps({k:m[k] for k in ['status','sha256','gate_bytes','changed_bytes','verified_FF_growth','new_stack_bytes']}))
if __name__=='__main__':main()
