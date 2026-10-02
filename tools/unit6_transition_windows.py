"""Inventory real candidate instructions and write windows, not interrupt safety.

Uses the reviewed direct-jump builder and the bounded A01A call builder.
No hypothetical request token, CPU injection or emulator execution.
"""
import argparse, hashlib, importlib.util, json
from pathlib import Path

def module(path):
    spec=importlib.util.spec_from_file_location(path.stem,path)
    value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

def decode(data,start):
    i=0;m8=True;x8=False;out=[]
    while i<len(data):
        pos=i;op=data[i];i+=1;write=None;read=None
        if op in (0x08,0x48,0x7b,0x8b,0x68,0x28,0xbb):
            name={0x08:'PHP',0x48:'PHA',0x7b:'TDC',0x8b:'PHB',0x68:'PLA',0x28:'PLP',0xbb:'TYX'}[op]
            if op==0x28:m8=True;x8=False
        elif op in (0xc2,0xe2):
            mask=data[i];i+=1;name=f'{"REP" if op==0xc2 else "SEP"} #{mask:02X}'
            if mask&0x20:m8=op==0xe2
            if mask&0x10:x8=op==0xe2
        elif op in (0xa3,0x29,0xc9,0xa9,0xe0,0xc0):
            width=1 if (op==0xa3 or (x8 if op in (0xe0,0xc0) else m8)) else 2
            value=int.from_bytes(data[i:i+width],'little');i+=width
            name={0xa3:'LDA stack relative',0x29:'AND immediate',0xc9:'CMP immediate',0xa9:'LDA immediate',0xe0:'CPX immediate',0xc0:'CPY immediate'}[op]
        elif op in (0xaf,0x5c):
            addr=int.from_bytes(data[i:i+3],'little');i+=3;name='LDA long' if op==0xaf else 'JML'
            if op==0xaf:read=f'{addr:06X}'
        elif op in (0xad,0x8d,0x99):
            addr=int.from_bytes(data[i:i+2],'little');i+=2
            name={0xad:'LDA absolute',0x8d:'STA absolute',0x99:'STA absolute Y'}[op]
            if op==0xad:read=f'{addr:04X} with DB'
            else:write={'address':f'{addr+(8 if op==0x99 else 0):06X}', 'bytes':1 if m8 else 2}
        elif op in (0xf0,0xd0,0x90,0x82):
            width=2 if op==0x82 else 1;i+=width;name={0xf0:'BEQ',0xd0:'BNE',0x90:'BCC',0x82:'BRL'}[op]
        else:raise ValueError(f'Unsupported helper opcode {op:02X} at {start+pos:06X}')
        out.append({'pc':f'{start+pos:06X}','after_pc':f'{start+i:06X}','opcode':f'{op:02X}','bytes':data[pos:i].hex(),'instruction':name,'read':read,'write':write})
    return out

def inventory():
    tools=Path(__file__).resolve().parent
    direct=module(tools/'unit6_direct_jump_replay.py')
    call=module(tools/'unit6_overlay_call_replay.py')
    sources=[('direct_jump',direct.helper(),0x21bc00,[0x129c,0x129d,0x129e,0x129f,0x12a0]),
             ('overlay_call',call.helper()[0],0x21be00,[0x12a4,0x12a5,0x12a6,0x12a7,0x12a8])]
    result={'status':'CONFIRMED static candidate write-window inventory; interrupt reachability untested',
            'method':'Decode generated helper instructions and enumerate actual slot writes; no emulator execution',
            'shared_request_token':False,'candidates':{},
            'not_proven':['NMI or IRQ reaches a slot/provenance observer in these windows','Reentrant event dispatch or lifecycle change is reachable in these windows','Atomicity, general interrupt safety, final RAM or production hook placement']}
    for name,data,start,want in sources:
        ins=decode(data,start);writes=[x for x in ins if x['write']]
        assert [int(x['write']['address'],16) for x in writes]==want
        assert all(x['write']['bytes']==1 for x in writes)
        assert not any(x['opcode'] in ('78','58') for x in ins)
        result['candidates'][name]={'helper_sha256':hashlib.sha256(data).hexdigest(),'helper_bytes':len(data),
            'source_sha256':hashlib.sha256((tools/('unit6_direct_jump_replay.py' if name=='direct_jump' else 'unit6_overlay_call_replay.py')).read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
            'source_hash_basis':'UTF-8 source bytes with CRLF normalized to LF',
            'slot_write_count':len(writes),'writes':writes,
            'first_store':writes[0]['pc'],'after_last_store':writes[-1]['after_pc'],
            'sei_cli_in_helper':False,'instructions':ins}
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
    result=inventory();args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'])
if __name__=='__main__':main()
