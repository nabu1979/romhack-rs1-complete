#!/usr/bin/env python3
"""Read-only exact-byte inventory and bounded direct NMI control-flow analysis.

No emulator, ROM modification, game RAM modification, or external command.
This is not a runtime/window-hit PASS and does not model DMA bus transactions.
"""
from pathlib import Path
import hashlib, json, zipfile, sys

ROOT=Path(__file__).resolve().parent.parent
CAND=ROOT/'rs1-unit10-sheryl/build-v4/candidate.sfc'
ORIGZIP=ROOT/'private-handoff-audit/Romancing Sa-Ga (Japan) (Rev 1)(1).zip'
SHA='ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b'
OSHA='c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'

def need(ok,msg):
    if not ok: raise ValueError(msg)
def off(pc): return ((pc>>16)&127)*32768+(pc&32767)
def sha(b): return hashlib.sha256(b).hexdigest()
def span(b,pc,n): return b[off(pc):off(pc)+n]

# Deliberately partial, fail-closed decoder: only observed/native source forms.
IMPLIED={0x08:'PHP',0x0b:'PHD',0x18:'CLC',0x1a:'INC A',0x28:'PLP',0x2b:'PLD',0x38:'SEC',0x3a:'DEC A',0x40:'RTI',0x48:'PHA',0x4a:'LSR A',0x5a:'PHY',0x60:'RTS',0x68:'PLA',0x6b:'RTL',0x7a:'PLY',0x88:'DEY',0x8a:'TXA',0x8b:'PHB',0xaa:'TAX',0xab:'PLB',0xbb:'TYX',0xca:'DEX',0xda:'PHX',0xea:'NOP',0xfa:'PLX',0x0a:'ASL A'}
OPS={0x04:('TSB dp',1),0x05:('ORA dp',1),0x0f:('ORA long',3),0x14:('TRB dp',1),0x20:('JSR',2),0x22:('JSL',3),0x25:('AND dp',1),0x4c:('JMP',2),0x5c:('JML',3),0x64:('STZ dp',1),0x82:('BRL',2),0x85:('STA dp',1),0x86:('STX dp',1),0x8d:('STA abs',2),0x8e:('STX abs',2),0x8f:('STA long',3),0x99:('STA abs,Y',2),0x9c:('STZ abs',2),0x9f:('STA long,X',3),0xa3:('LDA stack',1),0xa5:('LDA dp',1),0xa6:('LDX dp',1),0xad:('LDA abs',2),0xae:('LDX abs',2),0xaf:('LDA long',3),0xbd:('LDA abs,X',2),0xbf:('LDA long,X',3),0xc6:('DEC dp',1),0xdd:('CMP abs,X',2),0xe4:('CPX dp',1),0xed:('SBC abs',2),0xee:('INC abs',2),0x09:('ORA #',-1),0x29:('AND #',-1),0x69:('ADC #',-1),0x89:('BIT #',-1),0xa9:('LDA #',-1),0xc9:('CMP #',-1),0xa2:('LDX #',-2),0xa0:('LDY #',-2),0xe0:('CPX #',-2),0xc0:('CPY #',-2)}
BRANCH={0x10:'BPL',0x30:'BMI',0x50:'BVC',0x70:'BVS',0x80:'BRA',0x90:'BCC',0xb0:'BCS',0xd0:'BNE',0xf0:'BEQ'}
OPS[0x0c]=('TSB abs',2)

def decode(b,pc,m=True,x=False):
    o=span(b,pc,1)[0]; am=m;ax=x
    if o in IMPLIED:name,n=IMPLIED[o],0
    elif o in BRANCH:name,n=BRANCH[o],1
    elif o in (0xc2,0xe2):
        name,n=('REP' if o==0xc2 else 'SEP'),1
        mask=span(b,pc+1,1)[0]
        if mask&32:am=o==0xe2
        if mask&16:ax=o==0xe2
    elif o in OPS:
        name,n=OPS[o]
        if n<0:n=1 if (m if n==-1 else x) else 2
    else:raise ValueError(f'Unknown opcode {o:02X} at {pc:06X}')
    raw=span(b,pc,n+1);arg=int.from_bytes(raw[1:],'little')
    d=dict(pc=f'{pc:06X}',next=f'{pc+n+1:06X}',hex=raw.hex(),instruction=name,operand=arg,m8=m,x8=x)
    return d,am,ax

def nmi_graph(b):
    todo=[(0x8488,m,x,()) for m in (False,True) for x in (False,True)]
    seen=set();rows={};edges=set();returns=[];calls=set()
    while todo:
        pc,m,x,stack=todo.pop();key=pc,m,x,stack
        if key in seen:continue
        seen.add(key);need(len(seen)<5000,'NMI graph cap')
        row,m2,x2=decode(b,pc,m,x);rows[(pc,m,x)]=row
        op=int(row['hex'][:2],16);n=int(row['next'],16);arg=row['operand']
        need(op not in (0x22,0x5c),'NMI graph encountered an unmodeled long transfer')
        if op==0x40:
            need(pc==0x84ab and not stack,'Unexpected RTI/callstack');returns.append(key);continue
        if op==0x60:
            need(bool(stack),'NMI RTS underflow');targets=[(stack[-1],m2,x2,stack[:-1])]
        elif op==0x20:
            target=(pc&0xff0000)|arg;calls.add((pc,target));targets=[(target,m2,x2,stack+(n,))]
        elif op==0x4c:targets=[((pc&0xff0000)|arg,m2,x2,stack)]
        elif op in BRANCH or op==0x82:
            delta=int.from_bytes(bytes.fromhex(row['hex'])[1:],'little',signed=True)
            targets=[(n+delta,m2,x2,stack)]
            if op not in (0x80,0x82):targets.append((n,m2,x2,stack))
        else:targets=[(n,m2,x2,stack)]
        for t in targets:edges.add((pc,t[0]));todo.append(t)
    return dict(states=len(seen),unique_pcs=len({p for p,m,x in rows}),
        calls=[{'pc':f'{p:06X}','target':f'{t:06X}'}for p,t in sorted(calls)],
        rti_pcs=sorted({f'{t[0]:06X}'for t in returns}),
        instructions=[r for k,r in sorted(rows.items())],
        limits=['Conditional branches explored both ways; no liveness/termination or DMA behavior proof.',
                'REP/SEP widths tracked. Final PLP is immediately before RTI; original P restoration is a separate stack-layout argument.',
                'No whole-game IRQ transitive graph is claimed.'])

def transition_states():
    def visible(c):
        return dict(pending_music_metadata=(c[0],c[2],c[3],c[7],c[16],c[17])==(1,0xc7,9,1,0,0),
                    active_metadata=(c[4],c[5],c[6],c[3],c[2],c[7])==(0xa5,1,9,9,0,0),
                    resolver_metadata=c[16]==0x5a and c[17] in (0,2,9))
    def seq(name,initial,writes):
        c=list(initial);out=[dict(step='before',context=bytes(c).hex(),**visible(c))]
        for pc,index,value in writes:
            c[index]=value;out.append(dict(step=pc,index=f'FF{index:02X}',value=value,context=bytes(c).hex(),**visible(c)))
        return dict(name=name,states=out)
    zero=[0]*18
    pub=[('208236',0,1),('20823C',3,9),('20824C',2,0xc7),('208252',7,1)]
    pending=list(zero)
    for pc,i,v in pub:pending[i]=v
    active=list(pending);active[2]=0;active[7]=0;active[4:7]=[0xa5,1,9];active[8:16]=list(range(1,9))
    post=list(zero);post[16:18]=[0x5a,3]
    prebattle=list(zero);prebattle[16:18]=[0x5a,4]
    clearactive=[('20874C/X%04X'%(i-4),i,0)for i in range(15,3,-1)]
    promote=[('21840A',8,0x9c),('218414',9,6),('21841E',4,0xa5),('20847B',5,1),('208481',6,9),('208487',2,0)]
    return dict(scope='Metadata predicates only; all native command/cursor/stack/song guards remain required. The RNG bytes are a representative legitimate seed, not a new fixture write.',
        sequences=[seq('publish',zero,pub),seq('startup_clear_and_promote',pending,clearactive+promote),
                   seq('cleanup_clear16',active,[('20870C/X%04X'%i,i,0)for i in range(15,-1,-1)]),
                   seq('accepted_scope_clear',prebattle,[('21B0ED',16,0),('21B0F1',17,0)]),
                   seq('post_scope_republish',zero,[('21B106',16,0x5a),('21B10C',17,2)]),
                   seq('finish_scope_clear',post,[('21B123',16,0),('21B127',17,0)])])

def main():
    b=CAND.read_bytes();need(sha(b)==SHA,'Candidate identity')
    with zipfile.ZipFile(ORIGZIP)as z:
        values=[z.read(n)for n in z.namelist()if not n.endswith('/')]
    originals=[v for v in values if sha(v)==OSHA];need(len(originals)==1,'Original identity');orig=originals[0]
    graph=nmi_graph(b)
    for r in graph['instructions']:
        need(span(orig,int(r['pc'],16),len(bytes.fromhex(r['hex'])))==bytes.fromhex(r['hex']),r['pc']+' native mismatch')
    sys.path.insert(0,str(ROOT/'rs1-unit10-sheryl/source/tools'))
    import unit10_sheryl_adapter as a,unit10_production_build as builder,unit10_sheryl_music as music
    outer,ol=a.outer();bridge,bl=a.bridge(ol['private_return']);startup,sl=a.startup();mcode,ml=music.wrapper()
    blocks=[('outer',0x21b000,outer),('bridge',0x208200,bridge),('startup',0x208400,startup),('clear16',0x208700,builder.clear(0,16)),('clear_active12',0x208740,builder.clear(4,12)),('music',0x248004,mcode)]
    inventory=[]
    for name,pc,data in blocks:
        need(span(b,pc,len(data))==data,name+' source mismatch')
        # Linear source listing: local REP/SEP establish widths except after
        # restoration. These tails only contain fixed-length transfers/stores.
        i=0;m=True;x=False;rows=[]
        while i<len(data):
            r,m,x=decode(b,pc+i,m,x);rows.append(r);i=int(r['next'],16)-pc
            if r['instruction']=='PLP':m=True;x=False
            if r['instruction']=='JSL' and r['operand'] in (0x21c400,0x21c200):m=True
        need(i==len(data),'Decode end')
        inventory.append(dict(name=name,start=f'{pc:06X}',bytes=len(data),sha256=sha(data),instructions=rows))
    anchors=[]
    for name,pc,n in [('native_nmi_vector',0xffea,2),('native_irq_vector',0xffee,2),('native_irq_jml',0x898f,4),('native_irq_entry',0x2800c,4),('native_irq_body',0x2bcc0,0x3e),('cleanup',0x208640,13),('load',0x208600,13),('load_scope',0x21b800,25),('seed',0x218400,35)]:
        data=span(b,pc,n);anchors.append(dict(name=name,pc=f'{pc:06X}',hex=data.hex(),sha256=sha(data),matches_original=span(orig,pc,n)==data))
    transitions=transition_states()
    for sequence in transitions['sequences']:
        for state in sequence['states'][1:]:
            parts=state['step'].split('/X');pc=int(parts[0],16);raw=span(b,pc,4)
            need(raw[0] in (0x8f,0x9f),'Transition is not a long store')
            effective=int.from_bytes(raw[1:4],'little')+(int(parts[1],16)if len(parts)>1 else 0)
            need(effective==0x7f0000+int(state['index'],16),'Transition effective address mismatch')
    result=dict(status='STATIC_INVENTORY_WITH_RUNTIME_GAPS',candidate_sha256=SHA,original_sha256=OSHA,nmi_graph=graph,emitter_blocks=inventory,anchors=anchors,transition_states=transitions,
        runtime_executions=0,window_interrupt_hits='NOT_OBSERVED_BY_THIS_TASK',
        composition_invariant='If an interrupt restores the full interrupted CPU/live stack, has no protected-state access or event/VM/lifecycle reentry, and DMA cannot target the protected state, every helper instruction-boundary interleaving is equivalent on that protected projection. Native timer/input side effects are outside that projection.')
    out=Path(__file__).with_name('static-evidence.json');out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:result[k]for k in ['status','candidate_sha256','runtime_executions']}));print('NMI states:',graph['states'],'PCs:',graph['unique_pcs'],'calls:',graph['calls'])
if __name__=='__main__':main()
