"""Reproduce three controlled action executions; requires existing local ROM/core."""
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
runner=ROOT/'analysis/work/core_recovery/mesen_sfc_input_runner'
rom=ROOT/'analysis/work/sfc_wsc_ai/wsc_ai_probe.sfc'
for name,x,y in [('healing',66,0),('drain',0,6),('watergun',9,0)]:
 (D/'config.lua').write_text(f'return {{name="{name}",x={x},y={y}}}\n')
 with (D/f'{name}_runner.log').open('w')as log:
  subprocess.run([str(runner),str(rom),str(D/'observe.lua'),'40'],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=50)
 s=(D/f'{name}.tsv').read_text();assert 'SUCCESS NEXT AI'in s and 'ERROR'not in s and 'BUDGET'not in s
with (D/'snapshots_runner.log').open('w')as log:
 subprocess.run([str(runner),str(rom),str(D/'snapshots.lua'),'20'],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=30)
subprocess.run(['python3',str(D/'verify.py')],check=True)
