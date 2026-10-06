"""Pure source-derived Magic dialogue, dispatch and return registration."""
import struct
from non_adapter_sources import Code as BranchCode
from non_adapter_sources import need, sha
STONES=(0x26,0xE0,0xE1,0xE2,0xE3,0xE4,0xE6,0xE9)

def record(wsc,eid):
    p,b,_,n=struct.unpack_from('<HBBH',wsc,0x4b000+eid*8)
    off=(b&63)*65536+p
    return wsc[off:off+n]

def scripts(wsc):
    a=record(wsc,0x406);b=record(wsc,0x407)
    start=a.index(bytes.fromhex('15101510'));pick=a.index(bytes.fromhex('3C1900FF0407'))
    reject=a[pick+6:a.index(bytes.fromhex('4A06'),pick)].replace(b'\xfe',b'\xff')
    root=a[start:pick+6].replace(b'\xfe',b'\xff')+reject+bytes.fromhex('1115101500FF')
    choice=0xC000+(pick+4-start)
    accept=b[:b.index(bytes.fromhex('154612'))]+bytes.fromhex('15')
    accept=accept.replace(b'\xfe',b'\xff')
    # Native 40/19 stores the held record pointer in $13FE; common15 clears it.
    for sid in STONES:accept+=bytes([0x40,0x19,sid,0x00,0xFF,0x1E,0x15])
    lost=b.index(bytes.fromhex('130B98B79E'));lostend=b.index(bytes.fromhex('1215'),lost)+2
    accept+=b[lost:lostend].replace(b'\xfe',b'\xff')
    wake=b.index(bytes.fromhex('108CF6B7'));wakeend=b.index(bytes.fromhex('1215'),wake)+2
    accept+=bytes.fromhex('130C3024')+b[wake:wakeend].replace(b'\xfe',b'\xff')
    accept+=bytes.fromhex('29B802 11151015 00FF')
    # User policy: retain the original font; transliterate unavailable kanji.
    root=root.replace(bytes.fromhex('3FD8'),bytes.fromhex('9691'))
    accept=accept.replace(bytes.fromhex('3FD2'),bytes.fromhex('8F8D'))
    assert len(root)<0x200 and len(accept)<0x200
    return root,accept,choice

def install(q,start,end,phase=None):
    q.p('E220')
    if phase is not None:q.p(f'A95A8F10FF7F A9{phase:02X}8F11FF7F')
    q.p(f'A9{start&255:02X}8D9C12 A9{start>>8:02X}8D9D12 A9228D9E12 A9{end&255:02X}8D9F12 A9{end>>8:02X}8DA012')
    q.p('C2307AFA6828 5CA5A000')

def jump(root,accept,choice,return_end=0xca83):
    q=BranchCode();q.p('08C23048DA5A E220 AD9B12');q.br('D0','delegate')
    q.p('AD9E12 C91B');q.br('D0','overlay')
    q.p('C220 AD9C12 C95DCF');q.br('D0','delegate')
    q.p('AD9F12 C9D2CF');q.br('D0','delegate')
    q.p('ADE01529FF0F C9F900');q.br('D0','delegate')
    q.p('2200E021 C901');q.br('D0','delegate')
    install(q,0xC000,0xC000+len(root),0x20)
    q.mark('overlay');q.p('C922');q.br('D0','delegate')
    q.p('AF10FF7F C95A');q.br('D0','delegate')
    q.p('AF11FF7F C921');q.br('F0','return_end')
    q.p('C920');q.br('D0','delegate')
    q.p(f'C220 AD9C12 C9{choice&255:02X}{choice>>8:02X}');q.br('D0','end_root')
    q.p(f'AD9F12 C9{(0xC000+len(root))&255:02X}{(0xC000+len(root))>>8:02X}');q.br('D0','delegate')
    install(q,0xC200,0xC200+len(accept))
    q.mark('end_root')
    for label,base,data in [('root_end',0xC000,root),('accept_end',0xC200,accept)]:
        p=base+len(data)-2
        q.p(f'AD9C12 C9{p&255:02X}{p>>8:02X}');q.br('F0','clear')
    q.br('D0','delegate')
    q.mark('return_end');q.p(f'C220 AD9C12 C9{(return_end-2)&255:02X}{(return_end-2)>>8:02X}');q.br('D0','delegate')
    q.mark('clear');q.p('E220 A9008F10FF7F8F11FF7F')
    q.mark('delegate');q.p('C2307AFA6828 5C00BC21')
    return q.done()

def return_script(wsc):
    b=record(wsc,0x40b);e=record(wsc,0x40e)
    data=b''
    start=b.index(bytes.fromhex('10130BF7F7'));end=b.index(bytes.fromhex('121015'),start)+3
    data+=b[start:end].replace(b'\xfe',b'\xff')
    data+=bytes.fromhex('130C3002')+e[e.index(bytes.fromhex('10B595')):e.index(bytes.fromhex('101430'))]+bytes.fromhex('1215')
    data+=bytes.fromhex('1B0072 29B803 11151015 00FF')
    return data

def return_resolver(returning):
    # Direct bounded event0072 entry; depth1 call delegates unchanged to native exit.
    q=BranchCode();q.p('08 C23048DA5A E07200');q.br('D0','delegate')
    q.p('C00000');q.br('D0','delegate')
    q.p('ADE01529FF0FC9F400');q.br('D0','delegate')
    q.p('E220 AD84162901');q.br('D0','delegate')
    q.p('AF10FF7F');q.br('D0','delegate')
    q.p('AFF9107E29F0C920');q.br('D0','delegate')
    q.p('A20000 A00000');q.mark('scan');q.p('BF1D107E C9FF');q.br('F0','free')
    q.p('BF1E107E');q.br('D0','next')
    q.mark('free');q.p('C8');q.mark('next');q.p('E8E8 E07C00');q.br('90','scan')
    q.p('98 C909');q.br('90','empty')
    q.p('A95A8F10FF7F A9218F11FF7F')
    # Use the already-verified 62-record insertion geometry, including count0.
    # Parent Unit10 BE00 retains the registered 62-slot helper at BEE4.
    free=0xbee4
    for sid in (0x26,0xe0,0xe1,0xe2,0xe3,0xe4,0xe6,0xe8,0xe9):
        q.p('EA'*15)  # Early grants are disabled; nine-route completion owns them.
    for reg,v in [(0x129c,0),(0x129d,0xc4),(0x129e,0x22),(0x129f,(0xc400+len(returning))&255),(0x12a0,(0xc400+len(returning))>>8)]:q.p(f'A9{v:02X}8D{reg&255:02X}{reg>>8:02X}')
    q.p('C2307AFA6828 BB5C70A000')
    q.mark('empty')
    for reg,v in [(0x129c,0xfe),(0x129d,0xc5),(0x129e,0x22),(0x129f,0),(0x12a0,0xc6)]:q.p(f'A9{v:02X}8D{reg&255:02X}{reg>>8:02X}')
    q.p('C2307AFA6828 BB5C70A000')
    q.mark('delegate');q.p('C2307AFA6828 5C00B221')
    return q.done()

def boat_code():
    q=BranchCode();q.p('08 C230 48 DA 5A')
    # Native coordinate/visible-bit match has already selected vehicle index2.
    q.p('E00200');q.br('D0','fallback')
    q.p('ADE015 29FF0F C9F400');q.br('D0','fallback')
    q.p('E220 ADFC10');q.br('D0','fallback')
    q.p('ADF910 29F0 C920');q.br('D0','fallback')
    q.p('AD9B12');q.br('D0','fallback')
    q.p('AD8416 2901');q.br('D0','fallback')
    q.p('AF10FF7F 0F11FF7F');q.br('D0','fallback')
    q.p('A5F6');q.br('D0','fallback')
    # WSC vehicle3 capacity gate blocks before any return event or boarding.
    q.p('A20000 A00000');q.mark('scan');q.p('BF1D107E C9FF');q.br('F0','free')
    q.p('BF1E107E');q.br('D0','next')
    q.mark('free');q.p('C8');q.mark('next');q.p('E8E8 E07C00');q.br('90','scan')
    q.p('98 C909');q.br('90','handled')
    # Mirror ordinary tile-event request metadata, without NPC actor mutation.
    q.p('A526 8DFD15 ADA011 2930 4A4A4A4A 8DFA15 64FD')
    q.p('C220 A97200 85F0 A90400 850A E220 A94185F6 A91085F7')
    # Native scheduler owns the eventual event-call frame and its lifetime.
    q.mark('handled');q.p('C230 7A FA 68 28 E220 5CFE9801')
    q.mark('fallback');q.p('C230 7A FA 68 28 8A1A290F00 5CD09801')
    return q.done(),q.labels
