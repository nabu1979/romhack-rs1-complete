"""Observe the unmodified SFC enemy loadout loader in an existing natural encounter."""
from pathlib import Path
import hashlib, json, subprocess, sys
from PIL import Image

root=Path(__file__).resolve().parents[2]
env=json.loads((root/'analysis/work/core_recovery/environment.json').read_text())
for f in env['files'][:3]:
    assert hashlib.sha256((root/f['path']).read_bytes()).hexdigest()==f['sha256']
work=root/'analysis/work'/(sys.argv[1] if len(sys.argv)>1 else 'sfc_loadout_trace')
work.mkdir(exist_ok=False)
config={'work':str(work.relative_to(root)), 'source':'analysis/work/aisha_battle/rescue_new_contact/last.mss', 'frames':480,'pulses':[[2,35,'up']]}
(work/'config.json').write_text(json.dumps(config,indent=2))
(work/'config.lua').write_text('return {work='+json.dumps(config['work'])+',source='+json.dumps(config['source'])+',frames=480,pulses={{2,35,"up"}}}')
lua=(root/'analysis/tools/gray_step.lua').read_text().replace("root..'analysis/work/gray_step_config.lua'",json.dumps(str(work/'config.lua')))
lua+='\n'+(root/'analysis/tools/sfc_loadout_observer.lua').read_text()
(work/'run.lua').write_text(lua)
with (work/'runner.log').open('w') as f:
    p=subprocess.run([str(root/env['files'][2]['path']),str(root/env['files'][0]['path']),str(work/'run.lua'),'45'],cwd=root,stdout=f,stderr=subprocess.STDOUT)
(work/'exit.json').write_text(json.dumps({'exit_code':p.returncode}))
assert p.returncode==0 and (work/'last.mss').exists()
Image.open(work/'screen.ppm').save(work/'screen.png')
print(work)
