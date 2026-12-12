// Node DOM harness, not an Android/browser rendering test.
// Optional: node research/test.cjs /path/to/original.srm
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
assert(!/data:image|base64|reloadBtn/.test(html));
assert.equal((html.match(/type="file"/g) || []).length, 2);
for (const match of html.matchAll(/(?:src="|url\("|image: ')(assets\/[^"')]+)/g)) {
  assert(fs.existsSync(path.join(root, match[1])), match[1]);
}
assert(html.includes('532ms steps(2,end)'));
class Element {
  constructor() { this.children = []; this.dataset = {}; this.listeners = {}; this.attributes = {}; this.classList = { toggle() {} }; }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  append(...children) { this.children.push(...children); }
  replaceChildren() { this.children = []; }
  addEventListener(name, fn) { this.listeners[name] = fn; }
  focus() {}
  pause() { this.paused = true; }
  load() { this.currentTime = 0; this.ended = false; }
  play() { this.paused = false; return Promise.resolve(); }
}
const elements = {};
for (const match of html.matchAll(/id="([^"]+)"/g)) elements[match[1]] = new Element();
const document = {
  getElementById(id) { assert(elements[id], id); return elements[id]; },
  createElement() { return new Element(); },
  querySelector() { return null; }
};
class FileReader {
  readAsArrayBuffer(file) {
    this.result = file.data.buffer.slice(file.data.byteOffset, file.data.byteOffset + file.data.byteLength);
    this.onload();
  }
}
const context = { document, FileReader, indexedDB: { open() { throw Error('storage blocked'); } }, Uint8Array, setInterval() { return 0; } };
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1]
  .replace(' renderSlots();\n for (const [key, character]', ' globalThis.decode = decodeSlots;\n renderSlots();\n for (const [key, character]');
vm.runInNewContext(script, context);
const keys = ['albert', 'jamil', 'gray', 'hawk', 'aisha', 'claudia', 'barbara', 'sif'];
const walk = element => [element, ...element.children.flatMap(walk)];
const sprites = element => walk(element).filter(child => child.className === 'sprite-strip');
assert.equal(sprites(elements.characterGallery).length, 8);
assert(sprites(elements.characterGallery).every(sprite => sprite.height === 25));
assert.equal(elements.musicSelect.children.length, 43);
assert.deepEqual(Array.from(elements.musicSelect.children, option => Number(option.value)), [33,24,31,20,7,16,23,1,11,9,14,2,29,3,25,28,12,17,6,15,19,26,5,27,22,21,18,4,8,0,35,30,41,37,42,32,39,38,13,100,10,34,40]);
assert.equal(elements.musicSelect.value, '31');
assert(elements.musicPrev && elements.musicPlay && elements.musicNext && elements.musicRandom && elements.musicRepeat);
assert(elements.wsrPrev && elements.wsrPlay && elements.wsrNext && elements.wsrRandom && elements.wsrRepeat && elements.wsrFileInput && elements.wsrFileName);
assert(!elements.musicStop && !elements.musicRestart);
assert(elements['spc-player-loop']);
assert(!html.includes('class="loop-control"'));
assert(!elements.wsrStop && !elements.wsrRestart);
assert(!elements.musicStatus && !elements.wsrStatus);
elements.musicPrev.listeners.click();
assert.equal(elements.musicSelect.value, '24');
elements.musicNext.listeners.click();
assert.equal(elements.musicSelect.value, '31');
elements.musicRandom.listeners.click();
assert.equal(elements.musicRandom.attributes['aria-pressed'], 'true');
elements.musicRandom.listeners.click();
assert.equal(elements.musicRandom.attributes['aria-pressed'], 'false');
elements.musicRepeat.listeners.click();
assert.equal(elements.musicRepeat.attributes['aria-label'], '1曲繰り返し');
elements.musicRepeat.listeners.click();
assert.equal(elements.musicRepeat.attributes['aria-label'], '全体繰り返し');
elements.musicRepeat.listeners.click();
assert.equal(elements.musicRepeat.attributes['aria-label'], '繰り返しオフ');
elements.musicSelect.value = '2'; elements.musicSelect.listeners.change();
elements.musicPlay.listeners.click();
const spcDataSource = fs.readFileSync(path.join(root, 'assets/audio/spc-data.js'), 'utf8');
const song30DataSource = fs.readFileSync(path.join(root, 'assets/audio/song30-spc.js'), 'utf8');
const spcContext = { window: {} };
vm.runInNewContext(spcDataSource, spcContext);
vm.runInNewContext(song30DataSource, spcContext);
assert.equal(Object.keys(spcContext.window.RS1_SPC_TRACKS).length, 43);
assert.equal(spcContext.window.RS1_SPC_TRACKS['31'].filename, '02 Theme of Albert.spc');
assert(Buffer.from(spcContext.window.RS1_SPC_TRACKS['31'].data, 'base64').subarray(0, 27).toString().startsWith('SNES-SPC700 Sound File Data'));
const song30 = spcContext.window.RS1_SPC_TRACKS['100'];
assert.equal(song30.filename, 'song30-accepted-4voice.spc');
assert.equal(song30.length, 128);
assert.equal(song30.size, 66048);
const song30Bytes = Buffer.alloc(song30.size);
for (const [offset, data] of song30.chunks) Buffer.from(data, 'base64').copy(song30Bytes, offset);
assert.equal(crypto.createHash('sha256').update(song30Bytes).digest('hex'), 'be18648fbae8f42367a75cd58e8be69cc3941f792775d257a0695b745b252eff');
assert(song30Bytes.subarray(0, 27).toString().startsWith('SNES-SPC700 Sound File Data'));
assert(elements.slotList.children.every(slot => slot.disabled));

function checksum(bytes, base) {
  let value = 0;
  for (let p = base; p < base + 0x9FC; p += 2) value = (value + bytes.readUInt16LE(p)) & 0xFFFF;
  bytes.writeUInt16LE(value, base + 0x9FC);
}
// Synthetic fixtures are memory-only, never written over a game save.
function fixture(slot, id) {
  const bytes = Buffer.alloc(8192, 0x60);
  const base = slot * 0xA00;
  bytes.fill(0, base, base + 0xA00);
  bytes[base + 8] = id;
  bytes.writeUInt16LE(0xCDCD, base + 0x9FE);
  checksum(bytes, base);
  return bytes;
}
for (let slot = 0; slot < 3; slot++) {
  for (let id = 0; id < 8; id++) {
    const decoded = context.decode(fixture(slot, id));
    assert.equal(decoded[slot].character, keys[id]);
    assert(decoded.every((entry, i) => entry.state === (i === slot ? 'saved' : 'empty')));
  }
}
const damaged = fixture(0, 0);
damaged[12] ^= 1;
assert.equal(context.decode(damaged)[0].state, 'damaged');
assert.throws(() => context.decode(Buffer.alloc(8192)));
assert.throws(() => context.decode(Buffer.alloc(8191)));
assert.equal(context.decode(fixture(0, 255))[0].character, null);
const special = fixture(0, 0);
special[11] |= 0x40; checksum(special, 0);
assert.equal(context.decode(special)[0].character, null);

(async () => {
  const inputPath = process.argv[2];
  const bytes = inputPath ? fs.readFileSync(inputPath) : fixture(0, 0);
  const before = crypto.createHash('sha256').update(bytes).digest('hex');
  await elements.fileInput.listeners.change({ target: { files: [{ name: 'sample.srm', size: bytes.length, data: bytes }] } });
  assert.equal(sprites(elements.slotList)[0].src, 'assets/characters/albert.png');
  assert.equal(sprites(elements.slotList).length, 1);
  elements.slotList.children[0].onclick();
  assert.equal(sprites(elements.detailCharacter)[0].src, 'assets/characters/albert.png');
  elements.backBtn.onclick();
  elements.modeBtn.onclick();
  assert.equal(sprites(elements.slotList).length, 2);
  elements.modeBtn.onclick();
  assert.equal(sprites(elements.slotList).length, 1);
  assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), before);
  if (inputPath) assert.equal(crypto.createHash('sha256').update(fs.readFileSync(inputPath)).digest('hex'), before);
  console.log('PASS: 8 IDs × 3 slots; empty/damaged/unknown/special cases; 8 animated assets; one picker; original SRAM read; detail/back; example toggle; no source modification.');
})().catch(error => { console.error(error); process.exit(1); });
