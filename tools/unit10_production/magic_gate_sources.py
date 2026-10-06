"""Exact historical 148-byte gate plus an optional M8 position preflight."""
from magic_prefix_sources import Code,contact

STONES=(0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe9)
SCAN_ITEM=0xbe91

def gate(position_guard=False,four_guard=False):
    q=Code(0xe000)
    q.mark('entry');q.p('e220c210')
    if four_guard:contact(q,'contact_no');q.p('e220')
    elif position_guard:
        q.mark('position_guard')
        for code in ('af0b107ec975','af0c107ec94a'):
            q.p(code);q.br('D0','no')
    q.mark('original_body');q.p('aff9107e29f0c910');q.br('D0','no')
    for stone in STONES:
        q.p(f'a9{stone:02x}20{SCAN_ITEM&255:02x}{SCAN_ITEM>>8:02x}');q.br('90','no')
    q.p('a20000a00000');q.mark('scan');q.p('bf1d107ec9ff');q.br('F0','free')
    q.p('bf1e107e');q.br('D0','next')
    q.mark('free');q.p('c8');q.mark('next');q.p('e8e8e07c00');q.br('90','scan')
    q.p('98c909');q.br('90','no');q.mark('yes');q.p('a9016b')
    q.mark('no');q.p('a9006b')
    if four_guard:q.mark('contact_no');q.p('e220');q.jump('no')
    return q.done(),{k:0x210000+v for k,v in q.labels.items()}
