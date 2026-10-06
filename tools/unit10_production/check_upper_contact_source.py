"""Read-only bounded current-state map/contact assessment. Never runs an emulator."""
from pathlib import Path
from collections import deque
import hashlib, json
ROOT = Path('/workspace/scratch/879b949cdddc')
RAM = ROOT / 'rs1-unit10-magic-strengthened/candidate_cold_load/final.ram'
ROM = ROOT / 'rs1-unit10-sheryl/build-v4/candidate.sfc'
ORIGINAL = Path('/workspace/shared/rs1-private-continuation/RS1_PRIVATE_HANDOFF_DOTS_2026-10-04/private/original.sfc')
r = RAM.read_bytes()
c = ROM.read_bytes()
s = ORIGINAL.read_bytes()
sha = lambda b: hashlib.sha256(b).hexdigest()
w = lambda b, a: int.from_bytes(b[a:a + 2], 'little')
xy = lambda p: f'{p[0]:02X}:{p[1]:02X}'
if not sha(c) == 'ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b':
    raise ValueError("Source precondition: sha(c) == 'ed4365c6f7e3d84c9a665f74612dd16490a8f867137bb54e2a688d2cb7d9c65b'")
if not (r[4107:4109] == bytes.fromhex('754a') and r[4403:4405] == bytes.fromhex('7549')):
    raise ValueError("Source precondition: r[4107:4109] == bytes.fromhex('754a') and r[4403:4405] == bytes.fromhex('7549')")
if not (r[4345] == 16 and w(r, 5600) & 4095 == 249):
    raise ValueError('Source precondition: r[4345] == 16 and w(r, 5600) & 4095 == 249')
if not (r[4512] & 128 == 0 and r[4347] == 0 and (r[6148] & 8 == 0)):
    raise ValueError('Source precondition: r[4512] & 128 == 0 and r[4347] == 0 and (r[6148] & 8 == 0)')
if not w(r, 6372) == 3840:
    raise ValueError('Source precondition: w(r, 6372) == 3840')
bounds = (110, 124, 65, 127)

def tile(p):
    x, y = p
    raw = [r[b + y * 128 + x] for b in (8192, 24576)]
    props = [0 if i == 0 and t & 127 == 0 else w(s, 841472 + 2 * (t & 127)) for i, t in enumerate(raw)]
    return dict(raw=[f'{a:02X}' for a in raw], properties=[f'{a:04X}' for a in props], open=not (props[0] | props[1]) & 32768)
actors = {tuple(r[4391 + 2 * i:4393 + 2 * i]): i for i in range(6, w(r, 6268)) if not r[4453 + i] & 64}
area = {(x, y) for y in range(bounds[2], bounds[3] + 1) for x in range(bounds[0], bounds[1] + 1)}

def component(start):
    q = deque([start])
    seen = {start}
    while q:
        x, y = q.popleft()
        for p in [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]:
            if p in area and p not in seen and (p not in actors) and tile(p)['open']:
                seen.add(p)
                q.append(p)
    return seen
front = component((117, 74))
north = component((117, 72))
if not not front & north:
    raise ValueError('Source precondition: not front & north')

def boundary(comp):
    return [xy(p) for p in sorted(comp) if p[0] in bounds[:2] or p[1] in bounds[2:]]
if not (not boundary(front) and (not boundary(north))):
    raise ValueError('Source precondition: not boundary(front) and (not boundary(north))')
events = [dict(xy=xy(tuple(r[a:a + 2])), event=f'{w(r, a + 2):04X}') for a in range(5434, 5434 + w(r, 6283), 4)]
entries = []
for eid in range(1280, 2302):
    a = 845824 + 4 * (eid - 1280)
    mp = w(s, a)
    p = tuple(s[a + 2:a + 4])
    if mp & 4095 == 249:
        entries.append(dict(event=f'{eid:04X}', file=f'{a:06X}', bytes=s[a:a + 4].hex(), map=f'{mp:04X}', xy=xy(p), in_north_component=p in north))
if not not any((z['in_north_component'] for z in entries)):
    raise ValueError("Source precondition: not any((z['in_north_component'] for z in entries))")
spans = [(35951, 35995, 'raw-high-bit display request'), (36067, 36492, 'native terrain and traversal predicate'), (37543, 37608, 'forced movement terrain selector'), (37948, 38092, 'actor contact dispatch'), (38398, 38497, 'coordinate event dispatch'), (41486, 41503, 'map index: base + y*128 + x'), (47830, 47973, 'native map transition record selection'), (48780, 48841, 'event class dispatcher'), (841472, 841728, 'original tile property table'), (845824, 849912, 'native transition destination table 0500..08FD')]
proof = []
for a, b, role in spans:
    if not c[a:b] == s[a:b]:
        raise ValueError(role)
    proof.append(dict(file_start=f'{a:06X}', file_end_exclusive=f'{b:06X}', role=role, sha256=sha(s[a:b]), candidate_matches_original=True))
contact = c[1178960:1178976]
if not contact.hex() == '754a744975487649070c080d070c080b':
    raise ValueError("Source precondition: contact.hex() == '754a744975487649070c080d070c080b'")
report = dict(status='BOUNDED_SOURCE_ASSESSMENT_NO_CREDIBLE_ORDINARY_UPPER_ROUTE', runtime_started=False, rom_changes=0, game_state_writes=0, inputs=dict(ram=str(RAM), ram_sha256=sha(r), candidate_sha256=sha(c), original_sha256=sha(s)), contact=dict(source='rs1-unit10-sheryl/factoring/magic_prefix_sources.py:43-48; magic_gate_sources.py', table_file='11FD50', table_hex=contact.hex(), upper=dict(hero='75:48', mage='75:49', selected_actor='06', contact_direction='02 (down toward mage)', event='02D0', camera1805_1806='0000', layout='C7'), guard='contact() checks15F9=06,15FA<04,exact hero coordinate indexed by15FA,1805/1806=0000. Outer jump gate retains mapF9/native script/progress/inventory gates. Upper row emits C7. Contact failure returns0/delegates; a table row is not ordinary reachability or runtime PASS.'), current=dict(hero='75:4A', mage='75:49', map='0F9', B8B9='10', plane11A0=f'{r[4512]:02X}', DP04=f'{r[6148]:02X}', actor_count=w(r, 6268)), bounded_geometry=dict(bounds_inclusive=[f'{v:02X}' for v in bounds], cells=len(area), front_cells=len(front), north_cells=len(north), connected=False, front_boundary_cells=boundary(front), north_boundary_cells=boundary(north), predicate='Normal-plane static terrain/active-actor graph. Native terrain rejects targets with bit8000; all blocked perimeter cells here have E000. Does not model native event teleports or story-driven changes.', local_neighbours={xy(p): dict(tile(p), actor=actors.get(p)) for p in [(117, 72), (116, 72), (118, 72), (117, 73), (117, 71)]}), component_events=dict(front=[e for e in events if tuple((int(v, 16) for v in e['xy'].split(':'))) in front], north=[e for e in events if tuple((int(v, 16) for v in e['xy'].split(':'))) in north]), transition_destinations=[dict(event=f'{eid:04X}', file=f'{845824 + 4 * (eid - 1280):06X}', bytes=s[845824 + 4 * (eid - 1280):845828 + 4 * (eid - 1280)].hex(), map=f'{w(s, 845824 + 4 * (eid - 1280)) & 4095:03X}', xy=xy(tuple(s[845826 + 4 * (eid - 1280):845828 + 4 * (eid - 1280)]))) for eid in [1783, 1391]], native_F9_entries=entries, forced_east_corridor=dict(tile='7B:44..6F upper raw08/property0312; lower rawAC/property0012', source='01:92A7..92E7 derives DP1F=88 from upper0312; historical normal input from7B:43 runs south until056F at7B:70.', existing_runtime='rs1-unit10-magic/04_native_slide/trace.tsv and result.json; post-acceptance historical path only, not upper-contact proof'), conclusion='No local walking route around present mage. Extended north/front components are closed and disjoint. Their native coordinate events do not enter north, and no native transition-table destination intoF9 lies in north. Do not run a guessed upper route or label four-direction PASS.', remaining_uncertainty='A different native script-driven placement, state-dependent map/actor change, or broader story route into the north component is not ruled out by this bounded assessment. No such route has been evidenced, and no current-source ordinary-input upper example is available. Upper remains implemented-source-only/runtime-unverified.', runtime_stop_condition='No runtime justified by this evidence. If a separately evidenced route is later provided, stop on unexpected map/event/actor contact; certify hero75:48,selected06,direction02,event02D0,camera0000 before acceptance. No coordinates/flags/boats injection.', sources=proof)
weak = (ROOT / 'rs1-unit10-magic/candidate_cold_load/final.ram').read_bytes()
comparisons = []
for name, a, b in [('native map tile planes', 8192, 40960), ('active actor positions', 4391, 4429), ('coordinate events', 5434, 5510)]:
    if r[a:b] != weak[a:b]:
        raise ValueError('Weak/candidate region changed: ' + name)
    comparisons.append(dict(region=name, start=f'{a:04X}', end_exclusive=f'{b:04X}', matches_original_weak_cold_load=True, sha256=sha(r[a:b])))
report['inputs']['weak_cold_load_comparison'] = comparisons
report['remaining_uncertainty'] += ' Special native08FE/08FF returns restore a previously saved coordinate rather than a fixed destination; none establishes first access to north from this current start.'
expected = Path(__file__).resolve().parents[2] / 'research/evidence/UNIT10_UPPER_CONTACT_REACHABILITY_2026-10-06.json'
if report != json.loads(expected.read_text()):
    raise ValueError('Recomputed upper-source report differs')
print(json.dumps(dict(status='BOUNDED_UPPER_SOURCE_RECOMPUTED', front_cells=len(front), north_cells=len(north), native_F9_entries=len(entries), runtime_started=False)))
