"""Bounded independent audit of the reviewed 2026-09-23 field/battle PoC.

Inputs remain outside GitHub. This checks recorded evidence and the original
ROM's unchanged hook bytes; it does not rebuild or run the PoC ROM.
"""

import argparse
import hashlib
import io
import json
import zipfile
from pathlib import Path


CHECKPOINT_SHA256 = "9c082ca0ba97583344e93785adf6942f096573c8081766352358fccc36baf3ac"
SFC_SHA256 = "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b"
PREFIX = "analysis/work/sheryl_event/"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("checkpoint", type=Path)
    ap.add_argument("sfc_rom", type=Path)
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()

    assert sha256(args.checkpoint.read_bytes()) == CHECKPOINT_SHA256
    original = args.sfc_rom.read_bytes()
    assert len(original) == 1048576 and sha256(original) == SFC_SHA256

    with zipfile.ZipFile(args.checkpoint) as z:
        assert z.testzip() is None

        def read(path):
            return z.read(PREFIX + path)

        manifest = json.loads(read("connection_manifest.json"))
        result = json.loads(read("validation.json"))
        builder = read("build_connection_probe.py").decode()
        checker = read("verify_connection.py").decode()
        assert result["rom_sha256"] == manifest["output_sha256"]
        assert manifest["base_sha256"] == "aff5231b1721b97bba882ea9e9fb7d6a20aac8c35fa788ee9c60699bc9b53b5f"
        assert manifest["script_bytes"] == 21
        assert len(manifest["edits"]) == 14
        assert len({int(e["offset"], 16) for e in manifest["edits"]}) == 14
        assert all(len(bytes.fromhex(e["before"])) == len(bytes.fromhex(e["after"])) for e in manifest["edits"])
        assert "put(0x201a," in builder and "put(0xc0d6," in builder
        assert "ret.index('cpu=02:C001')" in checker
        # These hooks still have their native bytes in the original Rev.1 ROM.
        original_hooks = {"0xc0d6", "0xc139"}
        for e in manifest["edits"]:
            if e["offset"] in original_hooks:
                start = int(e["offset"], 16)
                assert original[start:start + len(bytes.fromhex(e["before"]))] == bytes.fromhex(e["before"])

        start = read("ui_fixed_start_v2/trace.tsv").decode()
        attack = read("ui_fixed_attack/trace.tsv").decode()
        win = read("ui_fixed_victory/trace.tsv").decode()
        ret = read("ui_fixed_return/trace.tsv").decode()
        finish = read("ui_fixed_dialogue/trace.tsv").decode()
        assert "enemy=40000/40000" in start and "battle=A5:01:09" in start
        assert "enemy=50/40000" in attack and "seed=53:09" in attack
        assert "enemy=0/40000" in win
        assert ret.index("cpu=02:C001") < ret.index("cpu=01:C139") < ret.index("at=22:B100")
        assert "FIELD SCOPE ENDED" in ret + finish
        ram = read("ui_fixed_dialogue/ram.bin")
        assert ram[0x1FF00:0x1FF12] == bytes(18) and ram[0x1FF41] == 0
        assert ram[0x129B] == 0
        assert ram[0x145D + 22] == 0x48

        # The original checkpoint verifier also compares visual output. Here
        # report a digest of decoded RGB pixels, without copying images.
        from PIL import Image
        left = Image.open(io.BytesIO(read("talk_probe2/frame_180.png"))).convert("RGB")
        right = Image.open(io.BytesIO(read("native_dialogue_control/frame_180.png"))).convert("RGB")
        assert left.size == right.size and left.tobytes() == right.tobytes()

        summary = {
            "checkpoint_sha256": CHECKPOINT_SHA256,
            "sfc_rom_sha256": SFC_SHA256,
            "zip_entries_crc_pass": len(z.infolist()),
            "checked_manifest_edits": len(manifest["edits"]),
            "verified_original_hook_offsets": sorted(original_hooks),
            "reported_probe_rom_sha256": result["rom_sha256"],
            "reported_probe_base_sha256": manifest["base_sha256"],
            "trace_order_battle_cleanup_field_return_postdialogue": True,
            "trace_battle_max_hp_40000_remaining_hp_reduced_to_50": True,
            "postdialogue_context_flags_cleared": True,
            "other_npc_frame_rgb_equal": True,
            "scope": "Static audit of a previous recorded PoC; no new dynamic replay, no production RAM/ABI guarantee",
        }
    output = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(output)
    print(output, end="")


if __name__ == "__main__":
    main()
