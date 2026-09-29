(() => {
'use strict';

const SIZE = 8192;
const SLOT_SIZE = 0xA00;
const PARTY_RECORD_SIZE = 0x4C;
const PARTY_LIMIT = 6;
const ITEM_NAMES = ["レイピア","エストック","ヴェルニーレイピア","大地の剣","アイアンソード","スティールソード","ガーラルソード","レフトハンドソード","アクス","バトルアクス","ガーラルアクス","ジルコンのおの","バスタードソード","グレートソード","ヴェルニーソード","アイスソード","スピア","ハルベルト","ガーラルスピア","ウコムのほこ","弓","大弓","ヴェルニーの弓","エリスの弓","メイス","フレイル","ガーラルフレイル","アンバーのつち","きのたて","アイアンシールド","ヴェルニーシールド","マルダーの盾","パンチ","キック","ムチ","シェリルの指輪","せいはい","ナイトハルトのけん","オブシダンソード","メイジスタッフ","死の剣","サルーインソード","アイテム４２","アイテム４３","ほのお","ふぶき","いなずま","どくぎり","にらみ","かおり","くちばし","かふん","","した","しっぽ","しょくしゅ","きば","ねんえき","はり","ダブルアタック","アイテム６０","アイテム６１","アイテム６２","アイテム６３","きずぐすり","こうきゅうきずぐすり","さいこうのきずぐすり","火のもと","水のもと","土のもと","風のもと","光のもと","闇のもと","気のもと","邪気のもと","魔のもと","幻のもと","せきかをとく","腕力の本","体力の本","きようさの本","すばやさの本","知力の本","精神の本","リフレッシュドリンク","マジカルシェルター","ばんのうやく","バンパイアキラー","あまぐもの腕輪","たまご","アイテム９０","キック","こんぼう","シックル","つの","たいあたり","ハサミ","サンゴミサイル","ちょうおんぱ","ちをすう","ドレイン","あわ","なきごえ","すなあらし","スミ","ぼうぎょ","しがみつき","からみつき","じしん","いと","からにはいる","ぶんれつ","ダブルアタック","まるた","火のゆらめき","水のながれ","土のぬくもり","風のささやき","もどす","ねむり","マヒ","スターソード","ダークソード","うしろへさがる","まえへでる","にげる","ぼうぎょ","なにもしない","リングメイル","ブロンズアーマー","ハードレザーアーマー","チェーンメイル","アイアンアーマー","スケイルメイル","スチールアーマー","ガーラルアーマー","ヴェルニーアーマー","死のよろい","スペシャルアーマー２","ブラックアーマー","ゴッズアーマー","かわのぼうし","チェーンヘルム","アイアンヘルム","スチールヘルム","ヴェルニーヘルム","ガーラルヘルム","けがわ","たかい指輪","","火神防御輪","スペシャルヘルム２","ブラックヘルム","ゴッズヘルム","レザーグラブ","くさりのこて","てつのこて","はがねのこて","ヴェルニーのこて","ガーラルのこて","スペシャルこて２","ブラックガントレット","ゴッズガントレット","かわのくつ","チェーンブーツ","アイアンブーツ","スチールブーツ","ヴェルニーブーツ","ガーラルブーツ","スペシャルブーツ２","ブラックブーツ","ゴッズブーツ","アクアマリン","トパーズ","ムーンストーン","オパール","ルビー","アメジスト","ブラックダイア","ダイヤモンド","エメラルド","お守り","ガーディアンリング","ルビーのゆびわ","アメジスト","オパール","トパーズ","アクアマリン","ムーンストーン","ブラックダイア","ダイヤモンド","エメラルド","シェリルの指輪","アイテム２０２","アイテム２０３","アイテム２０４","アイテム２０５","アイテム２０６","アイテム２０７","アイテム２０８","アイテム２０９","アイテム２１０","アイテム２１１","アイテム２１２","アイテム２１３","アイテム２１４","アイテム２１５","アイテム２１６","アイテム２１７","アイテム２１８","アイテム２１９","アイテム２２０","アイテム２２１","アイテム２２２","アイテム２２３","アイテム２２４","アイテム２２５","アイテム２２６","アイテム２２７","アイテム２２８","アイテム２２９","アイテム２３０","アイテム２３１","アイテム２３２","アイテム２３３","アイテム２３４","アイテム２３５","アイテム２３６","アイテム２３７","アイテム２３８","アイテム２３９","アイテム２４０","アイテム２４１","アイテム２４２","アイテム２４３","アイテム２４４","アイテム２４５","アイテム２４６","アイテム２４７","アイテム２４８","アイテム２４９","アイテム２５０","アイテム２５１","アイテム２５２","アイテム２５３","アイテム２５４","アイテム２５５"];
const PLACE_NAMES = ["メルビル","迷いの森","ゴールドマイン","ローバーン","ベイルこうげん","ブルエーレ","アイアンロック","パイレーツコー‥","サンゴ海","マスク島","カント島","ゴドンゴ","ジャングル","ウェイプ","ジェルトン","トマエ火山","そうげん","ジュエルビースト","どうくつ","ダンジョン","ほくとうのむら","きたのむら","ウエストエンド","バンパイア","ニューロード","みなみエスタミル","コパーとうげ","タルミッタ","アサシンギルド","マラル湖","ミルザブール","モンスター","バイゼルハイム","コンスタンツ","オイゲンシュタ‥","テオドール","バルハラント","ノースポイント","カクラムさばく","オールドキャッ‥","ウロ","ガレサステップ","スカーブ山","クリスタルシティ","クリスタルレイク","アルツール","イスマス","オービル","グレートピット","魔の島","水竜の神‥","めいふ","巨人のさと","さばくのちか","月のしんでん","シルバーのどう‥","きょうりゅうのす","ゲッコぞくのむら","タラールぞくの‥","メルビルげすい","エスタミルげすい","セケトきゅうでん","ガトのむら","とうけつこ","にしのどうくつ","みなみのどうくつ","ひがしのどうくつ","ざいほうのあな","きたエスタミル","","","","","","","","","しょうせん","ラストダンジョン","さいごのしれん"];
const FATHER_CLASSES = ["戦士","せいせんし","ぶとうか","魔戦士","そうりょ","シーフ","しじん","魔術士"];
const MOTHER_CLASSES = ["女戦士","せいせんし","ぶとうか","魔戦士","そうりょ","シーフ","魔術士","うらないし"];
const SPELL_LINES = ["火","水","土","風","光","闇","邪気","気","魔術","幻術"];
const STAT_NAMES = ["腕力","体力","器用さ","素早さ","知力","精神","愛","魅力"];

const SINGLE = new Map();
function addRange(start, text) { [...text].forEach((ch, i) => SINGLE.set(start + i, ch)); }
[
 [0x4C,"－"],[0x4D,"ヴ"],[0x4E,"が"],[0x4F,"ぎ"],[0x50,"ぐ"],[0x51,"げ"],[0x52,"ご"],
 [0x53,"ざ"],[0x54,"じ"],[0x55,"ず"],[0x56,"ぜ"],[0x57,"ぞ"],[0x58,"だ"],[0x59,"ぢ"],[0x5A,"づ"],[0x5B,"で"],[0x5C,"ど"],
 [0x5D,"ば"],[0x5E,"び"],[0x5F,"ぶ"],[0x60,"べ"],[0x61,"ぼ"],
 [0x62,"ガ"],[0x63,"ギ"],[0x64,"グ"],[0x65,"ゲ"],[0x66,"ゴ"],[0x67,"ザ"],[0x68,"ジ"],[0x69,"ズ"],[0x6A,"ゼ"],[0x6B,"ゾ"],
 [0x6C,"ダ"],[0x6D,"ヂ"],[0x6E,"ヅ"],[0x6F,"デ"],[0x70,"ド"],
 [0x71,"バ"],[0x72,"ビ"],[0x73,"ブ"],[0x74,"ベ"],[0x75,"ボ"],
 [0x76,"ぱ"],[0x77,"ぴ"],[0x78,"ぷ"],[0x79,"ぺ"],[0x7A,"ぽ"],[0x7B,"パ"],[0x7C,"ピ"],[0x7D,"プ"],[0x7E,"ペ"],[0x7F,"ポ"],
 [0xF2,"Ｈ"],[0xF3,"Ｐ"],[0xF4,"゛"],[0xF5,"゜"],[0xF6,"ー"],[0xF7,"‥"],[0xF8,"！"],[0xF9,"？"],[0xFA,"／"],[0xFB,"："],[0xFC,"（"],[0xFD,"）"],[0xFE,"￣"],[0xFF,"＿"]
].forEach(([code, ch]) => SINGLE.set(code, ch));
addRange(0x80, "０１２３４５６７８９");
addRange(0x8A, "あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんっゃゅょ");
addRange(0xBC, "アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワンァィゥェォッャュョ");

const EXT_3F = [..."火水土風光闇邪気魔幻術法頭体腕足首指盾力父母男女大地剣弓知精神鳥攻撃防御輪愛魅波竜影破睡生命戦士翔霧巨人迷森海湖月島山雷本死夢想必円舞流殺一文透明字震凍二国帝城乱主妻娘弟皇太子殿下上朝騎彗隊突日後私斬団敵飛東西南北金王射族領船公都夫兵星宮長軍中海号冷狂悪助"];
const EXT_3F_KNOWN = new Map(EXT_3F.map((ch, i) => [i, ch]));

function hex(value, width = 2) {
  return Number(value).toString(16).toUpperCase().padStart(width, "0");
}
function word(bytes, address) {
  return bytes[address] | (bytes[address + 1] << 8);
}
function decodeText(bytes, start, length) {
  const out = [];
  const end = start + length;
  for (let i = start; i < end; i++) {
    const b = bytes[i];
    if (b === 0x00) break;
    if (b === 0x3F && i + 1 < end) {
      const ext = bytes[++i];
      out.push(EXT_3F_KNOWN.get(ext) || "［3F" + hex(ext) + "］");
      continue;
    }
    if (b === 0x2F && i + 1 < end) {
      const ext = bytes[++i];
      if (ext >= 1 && ext <= 26) out.push(String.fromCharCode("Ａ".charCodeAt(0) + ext - 1));
      else if (ext === 0x1B) out.push("”");
      else if (ext === 0x1C) out.push("２");
      else out.push("［2F" + hex(ext) + "］");
      continue;
    }
    out.push(SINGLE.get(b) || "［" + hex(b) + "］");
  }
  return out.join("");
}
function readFlag(bytes, slotBase, flag) {
  const packed = bytes[slotBase + 0x89D + (flag >> 1)];
  return (flag & 1) ? packed & 0x0F : packed >> 4;
}
function popcount8(value) {
  value &= 0xFF;
  let count = 0;
  while (value) { count += value & 1; value >>>= 1; }
  return count;
}
function itemName(id) {
  return ITEM_NAMES[id] || "アイテムID " + hex(id);
}
function decodeEquipment(bytes, start, count, weapon = false) {
  const result = [];
  for (let i = 0; i < count; i++) {
    const id = bytes[start + i * 2];
    const value = bytes[start + i * 2 + 1];
    if (id === 0xFF) continue;
    result.push({ slot: i, id, name: itemName(id), value, proficiency: weapon ? value : null });
  }
  return result;
}
function decodeSpells(bytes, start) {
  const result = [];
  for (let pair = 0; pair < 5; pair++) {
    const encodedCurrent = bytes[start + pair];
    const odd = (encodedCurrent & 0x80) !== 0;
    const line = pair * 2 + (odd ? 1 : 0);
    const current = encodedCurrent & 0x7F;
    const max = bytes[start + 5 + pair];
    const learned = bytes[start + 10 + pair];
    if (current || max || learned) {
      result.push({ line, name: SPELL_LINES[line], current, max, learned, learnedCount: popcount8(learned) });
    }
  }
  return result;
}
function decodeCharacter(bytes, start) {
  const id = bytes[start + 0x08];
  const bio = bytes[start + 0x09];
  const normalStatus = bytes[start + 0x0A];
  const fatalStatus = bytes[start + 0x0B];
  const parent = bytes[start + 0x10];
  const stats = {};
  STAT_NAMES.forEach((name, i) => stats[name] = bytes[start + 0x14 + i]);
  return {
    name: decodeText(bytes, start, 8),
    id,
    bio,
    female: (bio & 0x80) !== 0,
    leftHanded: (bio & 0x40) !== 0,
    normalStatus,
    fatalStatus,
    specialGraphic: (fatalStatus & 0x40) !== 0,
    hp: word(bytes, start + 0x0C),
    maxHp: word(bytes, start + 0x0E),
    fatherId: parent & 0x0F,
    motherId: parent >> 4,
    father: FATHER_CLASSES[parent & 0x0F] || "ID " + hex(parent & 0x0F, 1),
    mother: MOTHER_CLASSES[parent >> 4] || "ID " + hex(parent >> 4, 1),
    growth: {
      vitality: bytes[start + 0x11],
      agility: bytes[start + 0x12],
      intelligence: bytes[start + 0x13]
    },
    stats,
    spells: decodeSpells(bytes, start + 0x1C),
    pityCounter: bytes[start + 0x2B],
    armor: decodeEquipment(bytes, start + 0x2C, 7, false),
    weapons: decodeEquipment(bytes, start + 0x3A, 8, true)
  };
}
function decodeInventory(bytes, slotBase) {
  const totals = new Map();
  for (let i = 0; i < 64; i++) {
    const address = slotBase + 0x81D + i * 2;
    const id = bytes[address];
    const count = bytes[address + 1];
    if (id === 0xFF || count === 0) continue;
    const entry = totals.get(id) || { id, name: itemName(id), count: 0, slots: [] };
    entry.count += count;
    entry.slots.push(i);
    totals.set(id, entry);
  }
  return [...totals.values()];
}
function stoneState(bytes, base, flag, handedOffValue = null) {
  const value = readFlag(bytes, base, flag);
  if (value === 0x0F) return { value, label: "取得済み" };
  if (handedOffValue !== null && value === handedOffValue) return { value, label: "譲渡済み" };
  return { value, label: "未取得" };
}
function decodeSlot(bytes, index) {
  const base = index * SLOT_SIZE;
  if (word(bytes, base + 0x9FE) !== 0xCDCD) return { state: "empty", index };
  let checksum = 0;
  for (let offset = 0; offset < 0x9FC; offset += 2) checksum = (checksum + word(bytes, base + offset)) & 0xFFFF;
  const storedChecksum = word(bytes, base + 0x9FC);
  if (checksum !== storedChecksum) return { state: "damaged", index, checksum, storedChecksum };

  const partySizeRaw = bytes[base + 0x99D];
  const partySize = Math.min(partySizeRaw, PARTY_LIMIT);
  const party = [];
  for (let i = 0; i < partySize; i++) party.push(decodeCharacter(bytes, base + i * PARTY_RECORD_SIZE));
  const protagonist = party[0] || decodeCharacter(bytes, base);
  const placeId = bytes[base + 0x9A3];
  const hour = bytes[base + 0x99F];
  const minute = bytes[base + 0x99E];
  const routeInfo = readFlag(bytes, base, 0xB4);
  return {
    state: "saved",
    index,
    checksum,
    storedChecksum,
    characterId: protagonist.id,
    specialGraphic: protagonist.specialGraphic,
    protagonist,
    party,
    partySize,
    partySizeRaw,
    time: hour + ":" + String(minute).padStart(2, "0"),
    hour,
    minute,
    placeId,
    place: PLACE_NAMES[placeId] || (placeId < 0x50 ? "地点名なし" : "地点ID " + hex(placeId)),
    locationId: word(bytes, base + 0x809),
    x: bytes[base + 0x80B],
    y: bytes[base + 0x80C],
    gold: word(bytes, base + 0x806),
    jewels: bytes[base + 0x808],
    inventory: decodeInventory(bytes, base),
    battleCount: word(bytes, base + 0x925),
    charity: readFlag(bytes, base, 0xB5),
    infamy: readFlag(bytes, base, 0xB6),
    virtue: readFlag(bytes, base, 0xB7),
    routeInfo,
    routes: {
      oldCastle: (routeInfo & 0x01) !== 0,
      underworld: (routeInfo & 0x02) !== 0,
      finalTrial: (routeInfo & 0x04) !== 0
    },
    stones: {
      ruby: stoneState(bytes, base, 0x5E),
      aquamarine: stoneState(bytes, base, 0x5A, 0x01),
      topaz: stoneState(bytes, base, 0x5F),
      opal: null,
      diamond: null,
      blackDiamond: null,
      moonstone: stoneState(bytes, base, 0x5B),
      emerald: null,
      amethyst: stoneState(bytes, base, 0x63),
      obsidian: stoneState(bytes, base, 0x5D, 0x01)
    }
  };
}
function decodeSlots(bytes) {
  if (!(bytes instanceof Uint8Array)) bytes = new Uint8Array(bytes);
  if (bytes.length !== SIZE) throw new Error("8,192バイトのSRAMが必要です");
  const result = [0, 1, 2].map(index => decodeSlot(bytes, index));
  if (!result.some(record => record.state !== "empty")) {
    throw new Error("保存枠の識別印がありません。ロマサガの有効なセーブを確認できませんでした。");
  }
  return result;
}

globalThis.RS1SaveParser = Object.freeze({
  SIZE,
  SLOT_SIZE,
  ITEM_NAMES,
  PLACE_NAMES,
  SPELL_LINES,
  decodeText,
  readFlag,
  decodeCharacter,
  decodeSlot,
  decodeSlots
});
})();