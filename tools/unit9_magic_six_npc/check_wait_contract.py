#!/usr/bin/env python3
"""Read-only ROM checks for Unit9 Magic wait analysis; never runs/builds a ROM.

The counter model covers verified phase/E2 branches only, not CPU execution.
Source interpretation and the narrow insufficiency conclusion remain separate
from these byte/identity assertions. All checks survive python -O.
"""
import argparse
import hashlib
import json
from pathlib import Path

IDENTITIES = {
    "sfc": "c4f6339bc8ca41874cfb2922018da5ff695e9208e00c94e3abfdd7907fa04c8b",
    "wsc": "82d050720dbc52a510dca1fb8cf16d84ea5dd0d19936cac2b15b36f86c309412",
    "current": "4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0",
}
ANCHORS = (
    ("sfc", 0x00C384, "208dc3208dc3208dc3", "Three calls followed by actor-service fall-through"),
    ("sfc", 0x008484, "a583290ff00ea51cd009a5833aa6859f00a37e60e68560", "Player En phase gate and decrement"),
    ("sfc", 0x008172, "e61ba51cc9109003641c60e61c60", "Phase cycles through 0..16"),
    ("sfc", 0x00834A, "64f6a51cd0b7e687a587cf00a37e90ad", "Player-loop cycle-limit exit"),
    ("wsc", 0x383C06, "3c017503e930fe", "0F operand01 selects wait-state handler"),
    ("wsc", 0x383A3D, "c60667f204e94202", "Set wait state04"),
    ("wsc", 0x38392C, "e858f67303e97111", "Actor work call and carry-busy branch"),
)
SEGMENTS = {
    "sfc": (
        (0x0082E2, 0x0084C7), (0x00C384, 0x00C46F),
        (0x00C4C0, 0x00C7AF), (0x00CA8B, 0x00CAF7),
        (0x00D8B0, 0x00D916), (0x00D981, 0x00D9D8),
        (0x00815D, 0x008180), (0x0032BA, 0x0032FA),
        (0x002606, 0x0026DC), (0x0047A4, 0x0047BC),
    ),
    "wsc": (
        (0x382F87, 0x3830E0), (0x383273, 0x38341F),
        (0x38390A, 0x383961), (0x383A3D, 0x383A45),
        (0x383C06, 0x383C0D),
    ),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check(sfc, wsc, current):
    data = dict(sfc=sfc, wsc=wsc, current=current)
    for role, expected in IDENTITIES.items():
        require(sha(data[role]) == expected, role + " identity")
    anchors = []
    for role, start, hexbytes, meaning in ANCHORS:
        expected = bytes.fromhex(hexbytes)
        require(data[role][start:start + len(expected)] == expected,
                f"{role} anchor {start:06X}")
        anchors.append(dict(role=role, file_offset=f"{start:06X}",
                            bytes=hexbytes.upper(), interpretation=meaning))
    for start, end in SEGMENTS["sfc"]:
        require(sfc[start:end] == current[start:end],
                f"current SFC source unchanged {start:06X}..{end:06X}")

    # This is the same bounded arithmetic model used during investigation.
    # Assumptions: player dispatch remains eligible, En starts at E2,
    # queue count is02, and each modeled body iteration calls phase update.
    cases = []
    for initial_phase in range(17):
        phase, units, cycles, iterations = initial_phase, 2, 0, 0
        while cycles < 2:
            iterations += 1
            phase = 0 if phase >= 16 else phase + 1
            if phase == 0:
                units -= 1
                cycles += 1
        require(iterations == 34 - initial_phase and units == 0,
                f"counter-model phase {initial_phase}")
        cases.append(dict(initial_phase=initial_phase,
                          body_iterations=iterations,
                          exit_cycle_count=cycles,
                          residual_player_opcode="E0"))

    segments = {
        role: [dict(file_start=f"{start:06X}",
                    file_end_exclusive=f"{end:06X}",
                    sha256=sha(data[role][start:end]))
               for start, end in ranges]
        for role, ranges in SEGMENTS.items()
    }
    return dict(
        status="READ_ONLY_STATIC_CODE_AND_COUNTER_MODEL",
        input_identities={role: dict(bytes=len(data[role]), sha256=value)
                          for role, value in IDENTITIES.items()},
        anchors=anchors,
        anchors_verified=len(anchors),
        current_sfc_unchanged_in_examined_segments=True,
        counter_model=dict(period=17, cases=cases, cases_verified=len(cases),
                           unit="unobstructed player-loop body iterations",
                           excludes=["bit20 prelude", "final player drain loop",
                                     "ineligible player-dispatch iterations"]),
        source_segments=segments,
        conclusion="Investigated native 4A/player-En/0F01 facilities do not establish the WSC stagger-and-all-actor-completion contract.",
        limits=[
            "Not proof that every possible native event facility is incapable",
            "Byte assertions and an arithmetic branch model are not CPU/runtime execution",
            "No measured WSC or SFC video-frame timing or visual-spacing equivalence",
            "No ROM, event, interpreter, actor, RAM-allocation, or repository modification by this checker",
            "No helper implementation, hook placement, new opcode, or new RAM selected",
            "No Magic or Unit9 overall completion claim",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ("sfc", "wsc", "current", "output"):
        parser.add_argument("--" + role, type=Path, required=True)
    args = parser.parse_args()
    result = check(args.sfc.read_bytes(), args.wsc.read_bytes(),
                   args.current.read_bytes())
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(result["status"])


if __name__ == "__main__":
    main()
