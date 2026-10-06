#!/usr/bin/env python3
"""Check pinned saved evidence only. Never loads or executes the emulator core."""
import argparse
import hashlib
import json
import re
import struct
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Elf:
    """Read ELF64 dynamic data using program headers; section headers are unnecessary."""
    def __init__(self, data):
        self.data = data
        require(data[:6] == b'\x7fELF\x02\x01', 'expected little-endian ELF64')
        off = struct.unpack_from('<Q', data, 32)[0]
        size, count = struct.unpack_from('<HH', data, 54)
        headers = [struct.unpack_from('<IIQQQQQQ', data, off + i * size) for i in range(count)]
        self.loads = [h for h in headers if h[0] == 1]
        dyn = next(h for h in headers if h[0] == 2)
        self.dynamic = {}
        for at in range(dyn[2], dyn[2] + dyn[5], 16):
            tag, value = struct.unpack_from('<QQ', data, at)
            if not tag:
                break
            self.dynamic[tag] = value
        self.relocs = {}
        for address, length in [(self.dynamic[7], self.dynamic[8]), (self.dynamic[23], self.dynamic[2])]:
            for at in range(self.offset(address), self.offset(address) + length, 24):
                target, info, addend = struct.unpack_from('<QQq', data, at)
                self.relocs[target] = (info >> 32, addend)

    def offset(self, address):
        for h in self.loads:
            if h[3] <= address < h[3] + h[5]:
                return h[2] + address - h[3]
        raise ValueError('unmapped file address ' + hex(address))

    def symbol(self, number):
        at = self.offset(self.dynamic[6]) + number * self.dynamic[11]
        name, _, _, _, value, _ = struct.unpack_from('<IBBHQQ', self.data, at)
        start = self.offset(self.dynamic[5]) + name
        return self.data[start:self.data.index(0, start)].decode(), value

    def relocation(self, address):
        number, addend = self.relocs[address]
        name, value = self.symbol(number)
        return name, value, addend

    def call(self, address):
        at = self.offset(address)
        require(self.data[at] == 0xe8, 'expected direct call at ' + hex(address))
        target = address + 5 + struct.unpack_from('<i', self.data, at + 1)[0]
        plt = self.offset(target)
        skip = 4 if self.data[plt:plt + 4] == bytes.fromhex('f30f1efa') else 0
        require(self.data[plt + skip:plt + skip + 2] == b'\xff\x25', 'expected PLT jump')
        got = target + skip + 6 + struct.unpack_from('<i', self.data, plt + skip + 2)[0]
        return target, got, self.relocation(got)[0]


def counters(path):
    result = {}
    for line in path.read_text().splitlines():
        kind, address, value = line.split('\t')
        key = kind, int(address, 16)
        require(key not in result, 'duplicate counter entry')
        result[key] = int(value)
    return result


def state(path):
    return dict(line.split('=', 1) for line in path.read_text().splitlines())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', type=Path, required=True)
    parser.add_argument('--stdout', type=Path, required=True)
    parser.add_argument('--historical-root', type=Path, required=True)
    parser.add_argument('--evidence', type=Path, default=Path(__file__).with_name('logger_evidence.json'))
    args = parser.parse_args()
    evidence = json.loads(args.evidence.read_text())
    require(evidence['status'] == 'PINNED_LOGGER_SEMANTICS_CURRENT_CAUSE_UNPROVED', 'scope changed')
    require(evidence['current_cause_proved'] is False and evidence['all_warnings_harmless'] is False, 'unsupported conclusion')
    data = args.core.read_bytes()
    require(sha(data) == evidence['core_sha256'], 'core identity')
    elf = Elf(data)
    for span in evidence['static_spans']:
        address = int(span['offset'], 16)
        require(elf.offset(address) == address, 'file offset / virtual address identity')
        require(sha(data[address:address + span['length']]) == span['sha256'], 'static span ' + span['meaning'])
    for call in evidence['resolved_calls']:
        got = elf.call(int(call['site'], 16))
        require(got == (int(call['plt'], 16), int(call['got'], 16), call['symbol']), 'call relocation ' + call['site'])
    vt = evidence['master_clock_vtable']
    require(elf.relocation(int(vt['slot'], 16)) == (vt['symbol'], int(vt['target'], 16), 0), 'console clock vtable')
    log = args.stdout.read_bytes()
    require(sha(log) == evidence['stdout']['sha256'], 'stdout identity')
    lines = log.decode().splitlines()
    addresses = re.findall(r'^\[CPU\] Uninitialized memory read: \$([0-9A-F]{6})$', log.decode(), re.M)
    require(len(lines) == len(addresses) == len(set(addresses)) == evidence['stdout']['raw_count'] == evidence['stdout']['unique_bus_addresses'] == 8075, 'stdout raw / unique agreement')
    historical = evidence['historical']
    root = args.historical_root
    require(sha((root / 'diagnostic_evidence.json').read_bytes()) == historical['aggregate_sha256'], 'historical aggregate identity')
    for name in historical['cases']:
        boot = root / name / 'boot_counters.tsv'
        loaded = root / name / 'loaded_counters.tsv'
        require(sha(boot.read_bytes()) == sha(loaded.read_bytes()) == historical['sample_counter_sha256'], 'historical counter identities')
        a, b = counters(boot), counters(loaded)
        require(a == b and len(a) == historical['sample_entries_per_case'] == 48 and all(value == 0 for value in b.values()), '48 sampled counter observations')
        require(len({address for _, address in a}) == historical['sample_addresses'] == 12, 'sample address count')
        require({kind for kind, _ in a} == set(historical['counter_kinds']) == {'readCount', 'writeCount', 'lastReadClock', 'lastWriteClock'}, 'sample counter kinds')
        before, after = state(root / name / 'boot.state'), state(root / name / 'loaded.state')
        require(int(before['masterClock']) == 306910 and int(after['masterClock']) == 511746086, 'historical restored clocks')
    print(json.dumps({'status': evidence['status'], 'core_identity': True, 'static_spans': len(evidence['static_spans']), 'resolved_calls': len(evidence['resolved_calls']), 'stdout_raw_unique': 8075, 'historical_cases': len(historical['cases']), 'current_cause_proved': False, 'emulator_runs': 0}, sort_keys=True))


if __name__ == '__main__':
    main()
