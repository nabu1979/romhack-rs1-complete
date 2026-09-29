const fs = require('fs');
const vm = require('vm');
const path = require('path');

const parserPath = path.join(__dirname, '..', 'assets', 'save-parser.js');
vm.runInThisContext(fs.readFileSync(parserPath, 'utf8'), { filename: parserPath });

const bytes = new Uint8Array(8192);
bytes.fill(0x60);
bytes.fill(0, 0, 0xA00);
const word = (a, v) => { bytes[a] = v & 0xFF; bytes[a + 1] = (v >> 8) & 0xFF; };

[0xBC,0xE4,0x74,0xE4,0xCF,0,0,0].forEach((v,i) => bytes[i] = v);
bytes[0x08] = 0;
bytes[0x09] = 0x40;
word(0x0C, 60);
word(0x0E, 60);
[5,6,4,4,4,5,5,4].forEach((v,i) => bytes[0x14+i] = v);
for (let i = 0; i < 5; i++) bytes[0x1C+i] = 0x80;
bytes.fill(0xFF, 0x2C, 0x4A);
bytes[0x2E] = 0x81; bytes[0x2F] = 1;
bytes[0x3A] = 0x04; bytes[0x3B] = 0;
bytes[0x3C] = 0x08; bytes[0x3D] = 0;

word(0x806, 200);
bytes[0x808] = 0;
word(0x809, 0x0812);
bytes[0x80B] = 20;
bytes[0x80C] = 13;
for (let a = 0x81D; a <= 0x89C; a += 2) { bytes[a] = 0xFF; bytes[a+1] = 0xFF; }
bytes[0x81D] = 0x40; bytes[0x81E] = 3;
bytes[0x81F] = 0x40; bytes[0x820] = 3;
bytes[0x89E] = 0x80;
bytes[0x8A4] = 0x20;
bytes[0x8BD] = 0xF0;
bytes[0x8ED] = 0x10;
word(0x925, 0);
bytes[0x99D] = 1;
bytes[0x99E] = 1;
bytes[0x99F] = 0;
bytes[0x9A3] = 0x2E;

let checksum = 0;
for (let a = 0; a < 0x9FC; a += 2) checksum = (checksum + (bytes[a] | bytes[a+1] << 8)) & 0xFFFF;
word(0x9FC, checksum);
word(0x9FE, 0xCDCD);

const record = globalThis.RS1SaveParser.decodeSlots(bytes)[0];
const assert = (condition, label) => { if (!condition) throw new Error(label); };
assert(record.state === 'saved', 'slot state');
assert(record.protagonist.name === 'アルベルト', 'name');
assert(record.protagonist.leftHanded === true, 'dominant hand');
assert(record.protagonist.hp === 60 && record.protagonist.maxHp === 60, 'hp');
assert(record.place === 'イスマス' && record.time === '0:01', 'place/time');
assert(record.gold === 200 && record.jewels === 0, 'money');
assert(record.battleCount === 0 && record.virtue === 0 && record.infamy === 0 && record.charity === 0, 'progress');
assert(record.inventory.length === 1 && record.inventory[0].name === 'きずぐすり' && record.inventory[0].count === 6, 'inventory');
assert(record.protagonist.weapons.map(x => x.name).join(',') === 'アイアンソード,アクス', 'weapons');
assert(record.protagonist.armor.length === 1 && record.protagonist.armor[0].name === 'ブロンズアーマー', 'armor');
assert(record.protagonist.spells.length === 0, 'spells');
console.log('PASS save-parser synthetic regression');
