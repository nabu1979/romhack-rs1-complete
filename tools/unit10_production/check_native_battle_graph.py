#!/usr/bin/env python3
"""Read-only bounded RS1 native-battle analysis; JSON output is an explicit artifact.

This is a static control-flow model, not a CPU emulator or a runtime PASS.
Native calls are opaque calls that either return normally or abandon the caller.
The model does not prove that their transitive writers preserve $13F7/pending.
"""
from pathlib import Path
import argparse
import hashlib
import json

ORIGINAL_SHA = 'c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b'

def sha(b): return hashlib.sha256(b).hexdigest()
def offset(pc): return ((pc >> 16) & 0x7f) * 0x8000 + (pc & 0x7fff)
def span(rom, pc, length): return rom[offset(pc):offset(pc)+length]

class VM:
    """Relevant native-VM token widths, derived from 00:DDCF/E018 dispatch.

    Expressions consume one operand byte, except immediate-word mode7 and
    absolute-memory operator13, which consume two. 1F ends an expression.
    Command0/A additionally consumes its destination. Command1 starts its
    expression in the command byte itself. A false condition skips one command.
    Indirect VM call9 is explicitly unsupported and cannot silently fall through.
    """
    def __init__(self, rom): self.r = rom[0xe0000:0xf0000]
    def decode(self, pc):
        o = self.r[pc]; cmd = o & 31
        if cmd in (0, 10): p = pc + 2 + ((o >> 5) >= 5)
        elif cmd == 1: p = pc
        elif cmd in (2, 5): return pc+3, cmd, int.from_bytes(self.r[pc+1:pc+3], 'little')
        elif cmd == 3: return pc+4, cmd, int.from_bytes(self.r[pc+1:pc+4], 'little')
        elif cmd in (4, 7, 8, 9, 11, 12): return pc+2, cmd, self.r[pc+1]
        elif cmd in (6, 31): return pc+1, cmd, None
        else: raise ValueError(f'Unsupported command at 1D:{pc:04X}: {o:02X}')
        while self.r[p] & 31 != 31:
            x = self.r[p]
            p += 3 if (x & 31) == 19 or (x >> 5) == 7 else 2
        return p+1, cmd, None
    def skip(self, pc):
        n, cmd, _ = self.decode(pc)
        # Native conditional skip table00:E142 has a three-byte skip for03;
        # no reachable false predicate in this bounded graph skips03. Do not
        # silently substitute normal native-call decoding for that legacy rule.
        if cmd == 3: raise ValueError(f'Conditional native-call skip unsupported: 1D:{pc:04X}')
        return n

def victory_graph(rom):
    vm = VM(rom)
    # 1D:8072 CALL807C stores8075 on the native software VM return stack.
    todo = [(0x8cb2, (0x8075,))]; seen = set(); pcs = set()
    cleanups = set(); ends = []; natives = set(); max_depth = 0
    # Both compare the saved selector$13F7 againstFE. For private selector09
    # they are true. Keeping F7=09 is an explicit precondition, not inferred
    # merely from the fact that a previous test finished successfully.
    known_conditions = {0x8cc4: True, 0x9531: True}
    while todo:
        pc, stack = todo.pop()
        if (pc, stack) in seen: continue
        seen.add((pc, stack)); pcs.add(pc); max_depth = max(max_depth, len(stack))
        assert len(seen) < 1000000 and len(stack) <= 32
        n, cmd, value = vm.decode(pc)
        if cmd == 3:
            natives.add((pc, value))
            if value == 0x028004:
                cleanups.add(pc)
                continue
        if cmd == 1:
            branches = [n, vm.skip(n)]
            if pc in known_conditions:
                branches = branches[:1] if known_conditions[pc] else branches[1:]
            todo.extend((p, stack) for p in branches)
        elif cmd == 2: todo.append((value, stack))
        elif cmd == 5: todo.append((value, stack+(n,)))
        elif cmd == 6:
            if not stack: ends.append({'pc': f'1D:{pc:04X}', 'kind': 'return_underflow'})
            else: todo.append((stack[-1], stack[:-1]))
        elif cmd == 31: ends.append({'pc': f'1D:{pc:04X}', 'kind': 'root_end', 'stack': list(stack)})
        elif cmd == 9: raise ValueError(f'Indirect VM call at1D:{pc:04X}')
        else: todo.append((n, stack))
    assert not ends and cleanups == {0x95ba}
    return dict(states=len(seen), unique_pcs=len(pcs), max_vm_stack_depth=max_depth,
                early_ends=ends, mandatory_cleanup_call_sites=[f'1D:{p:04X}' for p in sorted(cleanups)],
                opaque_native_calls=[dict(call=f'1D:{p:04X}', target=f'{v>>16:02X}:{v&65535:04X}') for p,v in sorted(natives)],
                reachable_pc_sha256=sha(b''.join(p.to_bytes(2,'little') for p in sorted(pcs))),
                conditional_assumptions={'1D:8CC4': '13F7 != FE', '1D:9531': '13F7 != FE'})

ANCHORS = [
    (0x018005,3,'BRL01:BEAC native command entry'),
    (0x01be8c,32,'Native command jump table: index0E givesC11A'),
    (0x01beac,32,'PHB/PHD; DP1800 DB01; indexed JSR returnBEC8; PLD/PLB/RTL'),
    (0x01c11a,37,'Clear15F2 word before optional1880 bit40 skip; native event call'),
    (0x01c139,43,'Native victory actor removal and field restoration'),
    (0x008964,23,'Native VM entry preserves X/Y/DP/DB and installsDP1200 DB00'),
    (0x00dff5,18,'Native VM CPU call frame and register restore'),
    (0x028004,4,'Native cleanup entry JSR C001; RTL'),
    (0x02c001,35,'Native cleanup prologue/body/return'),
    (0x1d801c,2,'Event0E table pointer8050'),
    (0x1d8050,146,'Exact original event prestartup prefix'),
    (0x1dd1a9,7,'B6 = low selector15F0; VM return'),
    (0x1dd390,17,'Set audio command01/parameter0F; native04:8004; return'),
    (0x1d8cb2,27,'Victory writer; conditional nonvictory override; join8FA8'),
    (0x1d9531,148,'Cleanup alternatives and final VM return95C4'),
    (0x01ba3c,77,'Field fade native entry; explicit NMI/frame waits'),
    (0x00e821,21,'Other native15F2=1 writer; not claimed globally absent'),
    (0x00e858,19,'Other native15F2=1 writer; not claimed globally absent'),
    (0x00e058,291,'Native comparison/false-command-skip implementation'),
    (0x00e42a,164,'Native expression operand-width implementation'),
]

def candidate_checks(rom, manifest):
    labels = manifest['labels']; private = labels['outer']['private_return']; native = labels['bridge']['native_return']
    assert sha(rom) == manifest['sha256']
    checks = {
        'private_call': (0x210000+private-4, bytes.fromhex('22008220')),
        'native_call': (0x200000+native-4, bytes.fromhex('22058001')),
        'private_return_guard': (0x208205, b'\xa3\x06\xc9'+(private-1).to_bytes(2,'little')),
        'npc_jsr_guard': (0x21b704, bytes.fromhex('a304c9c8be')),
        'npc_dp_guard': (0x21b70e, bytes.fromhex('a306c90012')),
        'npc_native_return_guard': (0x21b718, b'\xa3\x09\xc9'+(native-1).to_bytes(2,'little')),
        'npc_outer_return_guard': (0x21b722, b'\xa3\x0c\xc9'+(private-1).to_bytes(2,'little')),
        'npc_saved_db_guard': (0x21b72c, bytes.fromhex('e220a308')),
        'npc_native_bank_guard': (0x21b735, bytes.fromhex('a30bc920')),
        'npc_outer_bank_guard': (0x21b73e, bytes.fromhex('a30ec921')),
        'npc_scoped_exit': (0x21b747, bytes.fromhex('c22068285c5ec101')),
        'npc_original_exit': (0x21b74f, bytes.fromhex('c2206828adf21589015c3ec101')),
        'startup_hook': (0x1d80de, bytes.fromhex('03008420')),
        'original_native_A184': (0x00a184, bytes.fromhex('22058001')),
    }
    fallback=labels['bridge']['fallback']
    checks['bridge_fallback_abi']=(0x200000+fallback,bytes.fromhex('c230fa68285c058001'))
    for name,(pc,data) in checks.items(): assert span(rom,pc,len(data))==data, name
    startup_region=span(rom,0x208400,0x100)
    rng_seed_call_present=bytes.fromhex('22008421') in startup_region
    return dict(candidate_sha256=sha(rom), checked_literals=len(checks),
                inherited_rng_seed_call_present=rng_seed_call_present,
                source_migration_findings=[] if rng_seed_call_present else ['Startup bypasses existing21:8400 RNG seeder; FF08/09 remain zero after active clear. Restore accepted seed call before battle evaluation.'],
                private_call=f'21:{private-4:04X}',private_return=f'21:{private:04X}',
                native_call=f'20:{native-4:04X}',native_return=f'20:{native:04X}',
                c139_frame_before_hook={'1..2':'BEC8','3..4':'1200','5':'00','6..8':f'20:{native-1:04X}','9..11':f'21:{private-1:04X}'},
                hook_saved_bytes=3, bridge_saved_bytes=5,
                note='Literal/frame checks only. No execution or NMI-safety claim.')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--original',type=Path,required=True)
    ap.add_argument('--candidate',type=Path,required=True)
    ap.add_argument('--manifest',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args(); original=a.original.read_bytes(); candidate=a.candidate.read_bytes()
    assert len(original)==0x100000 and sha(original)==ORIGINAL_SHA
    manifest=json.loads(a.manifest.read_text())
    report=dict(status='BOUNDED_STATIC_CONTROL_FLOW_PASS_WITH_EXPLICIT_RUNTIME_GAPS',
        original_sha256=sha(original), graph=victory_graph(original),
        candidate_graph=victory_graph(candidate),candidate=candidate_checks(candidate,manifest),
        anchors=[dict(cpu=f'{pc>>16:02X}:{pc&65535:04X}',file_offset=f'{offset(pc):06X}',bytes=n,hex=span(original,pc,n).hex(),sha256=sha(span(original,pc,n)),purpose=why) for pc,n,why in ANCHORS],
        startup_proof=[
            'Private bridge publishes selector0E09 and pending only after exact private caller, scope0/depth0 checks.',
            'C11A clears all15F2 before1880 bit40 early skip, so that early return cannot retain stale victory.',
            'VM event0E starts8050;8061 saves0E09 in13F7;D1A9 setsB6=09.',
            '806A B6>=80 is false, excludingBD67;8072 calls807C.',
            '8085 temporarily uses15F0=0FFE;8090 restores it from13F7.',
            '80BC F7!=FE is true, selecting80DE and excluding alternate startup80D7.',
            'Literal03 at80DE consumes its operands before calling20:8400, yielding VM cursor1D:80E2.',
            'After active-clear preserves existingFF07 on its ordinary short CPU frame, valid pending/owner/selector/command/VM guards promoteA5/01/09 and consume pending.'
        ],
        gaps=[
            'Transitive prestartup audio04:8004 and fade01:BA3C/frame-wait callee writers have not been exhaustively modeled here. Pending and13F7 invariance must be observed on this candidate.',
            'Native calls in the victory graph are modeled as returning normally or abandoning their caller. Their entire CPU implementations are not modeled.',
            'Other native15F2=1 writers exist at00:E831/E868. The victory-path model does not make a global uniqueness claim; runtime write provenance must exclude unrelated native paths.',
            'Bounded NMI/IRQ observations must cover the new clear/publish/consume windows and establish no lifecycle/event reentry.',
            'Actual reset/LOAD/interruption must show that an invalidated private owner cannot later reach award with a stale winning result.',
            'Forced invalid startup provenance followed by an ordinary winning battle would not be rejected by the result-only award helper. This model excludes that state only by the documented uninterrupted-private09 preconditions; it does not claim a generic invalid-startup authorization guard.',
            'The parser is a bounded native-VM analysis. It is not a replacement for runtime ABI/live-stack, victory/escape/defeat, NPC preservation, save/load, or global indirect-writer checks.'
        ])
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','graph','candidate']},indent=2))

if __name__=='__main__': main()
