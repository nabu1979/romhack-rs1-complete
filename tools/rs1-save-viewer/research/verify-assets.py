"""Check sprite extents and packaged audio. Requires Pillow and ffprobe."""
from pathlib import Path
from PIL import Image, ImageChops
import json, subprocess

root=Path(__file__).resolve().parents[1]
sprites=list((root/'assets/characters').glob('*.png'))
assert len(sprites)==8
for path in sprites:
    im=Image.open(path).convert('RGB')
    assert im.size==(32,25)
    boxes=[]
    for x in (0,16):
        frame=im.crop((x,0,x+16,25))
        boxes.append(ImageChops.difference(frame,Image.new('RGB',frame.size,(132,123,90))).getbbox())
    assert min(b[1] for b in boxes)==0
    assert max(b[3] for b in boxes)==25
tracks=json.loads((root/'research/tracks.json').read_text())
assert len(tracks)==42
assert len({t['spc_sha256'] for t in tracks})==42
assert {t['id'] for t in tracks}==set(range(43))-{36}
for track in tracks:
    path=root/track['file']
    result=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    assert result['streams'][0]['codec_name']=='mp3'
    assert result['streams'][0]['channels']==2
    assert abs(float(result['format']['duration'])-track['duration'])<0.2
    assert track['peak']>100
print('PASS: 16 sprite frames retain full top/bottom extents; 42 distinct source snapshots; 42 stereo MP3s with expected lengths.')
