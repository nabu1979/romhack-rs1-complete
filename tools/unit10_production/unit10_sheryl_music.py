"""Source-generated pending private-caller music selection; accepted payload unchanged."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from unit9_sheraha_music_fixture import Code

def wrapper() -> tuple[bytes, dict[str, int]]:
    q = Code()
    # Native E=0 ABI. Save full A (including B when M=1), X, Y and original P.
    # DP and DB are never modified; every RAM operand uses explicit long addressing.
    q.emit("08 C230 48 DA 5A E220")
    for name, address, value in (
        ("active", 0x7FFF00, 1), ("pending", 0x7FFF02, 0xC7),
        ("event", 0x7FFF03, 9), ("armed", 0x7FFF07, 1),
        ("scope", 0x7FFF10, 0), ("phase", 0x7FFF11, 0),
    ):
        q.check(name, address, value)
    q.emit("C220")
    q.check("command", 0x7E15F0, 0x0E09, 2)
    # Interpreter DP is1200; actual cursor is126F..1271, not bank-zero006F.
    q.check("vm_cursor", 0x7E126F, 0xD3A0, 2)
    q.emit("E220")
    q.check("vm_bank", 0x7E1271, 0x1D)
    q.check("command_kind", 0x7E1700, 1)
    q.check("requested_song", 0x7E1701, 2)
    q.check("command_parameter", 0x7E1702, 0x0F)
    q.check("native_battle_song", 0x7E13F6, 2)
    q.emit("C220")
    #1658 points above a word return stack beginning165A.16B2 begins native stub.
    q.labels["guard_vm_stack_pointer"] = len(q.data)
    q.emit("AF58167E C95C16"); q.reject_unless(0xB0)  # BCS >=165C
    q.emit("C9B316"); q.reject_unless(0x90)  # BCC <=16B2
    q.emit("4A"); q.reject_unless(0x90)  # BCC: original pointer even
    q.emit("0A 3A 3A AA")
    q.check("vm_return", 0x7E0000, 0x80BC, 2, indexed=True)
    q.labels["rewrite_song"] = len(q.data)
    q.emit("E220 A930 8F01177E")
    q.labels["native"] = len(q.data)
    q.emit("C230 7A FA 68 28 5C048004")
    return q.finish(), q.labels

