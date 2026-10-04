#!/usr/bin/env python3
"""Finite negative tests for exact full-WRAM ledger/snapshot acceptance; no emulator."""
import argparse,json,tempfile
from pathlib import Path
from check import ledger
from fixture import need

def main():
 p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.work.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory(dir=a.work)as name:
  d=Path(name);entry=bytes(0x20000);final=bytearray(entry);final[0x10]=1;final=bytes(final)
  header='seq\taddress\tbefore\tvalue\tnextpc\ttick\towner\tactor\n';row='1\t00010\t00\t01\t00:ABCD\t1\tordinary\t07\n'
  def reset():
   (d/'entry.ram').write_bytes(entry);(d/'final.ram').write_bytes(final);(d/'abi.tsv').write_text('SNAPSHOT\tentry\ttick=0\twrites=0\nSNAPSHOT\tfinal\ttick=1\twrites=1\n');(d/'all_writes.tsv').write_text(header+row);(d/'result.json').write_text('{"writes":1}')
  reset();need(ledger(d,entry)[0]==final,'validsyntheticledger');cases=[]
  def reject(label,alter,initial=entry):
   reset();alter()
   try:ledger(d,initial)
   except ValueError:cases.append(label)
   else:raise ValueError('false PASS '+label)
  reject('short entry',lambda:None,bytes(32));reject('short final',lambda:(d/'final.ram').write_bytes(bytes(32)))
  reject('incorrect before byte',lambda:(d/'all_writes.tsv').write_text(header+row.replace('\t00\t01\t','\t01\t01\t')))
  reject('missing sequence',lambda:(d/'all_writes.tsv').write_text(header+row.replace('1\t00010','2\t00010')))
  reject('snapshot beyond ledger',lambda:(d/'abi.tsv').write_text('SNAPSHOT\tfinal\ttick=1\twrites=2\n'))
  reject('incorrect full RAM',lambda:(d/'final.ram').write_bytes(entry))
  result={'status':'FINITE_LEDGER_NEGATIVE_CASES_VERIFIED','positive_cases':1,'rejected_cases':cases};a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
