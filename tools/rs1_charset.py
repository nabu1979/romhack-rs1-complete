#!/usr/bin/env python3
"""Shared RS1 one-byte/0x3F-prefixed text decoder used by SFC and WSC data."""

from __future__ import annotations


def _row(start: int, chars: list[str | None], out: dict[int, str]) -> None:
    if len(chars) != 16:
        raise ValueError((hex(start), len(chars)))
    for i, c in enumerate(chars):
        if c is not None:
            out[start + i] = c


SINGLE: dict[int, str] = {}
_row(0x40, [None,None,None,None,None,None,None,None,None,None,None,None,"－","ヴ","が","ぎ"], SINGLE)
_row(0x50, list("ぐげござじずぜぞだぢづでどばびぶ"), SINGLE)
_row(0x60, list("べぼガギグゲゴザジズゼゾダヂヅデ"), SINGLE)
_row(0x70, list("ドバビブベボぱぴぷぺぽパピプペポ"), SINGLE)
_row(0x80, list("０１２３４５６７８９あいうえおか"), SINGLE)
_row(0x90, list("きくけこさしすせそたちつてとなに"), SINGLE)
_row(0xA0, list("ぬねのはひふへほまみむめもやゆよ"), SINGLE)
_row(0xB0, list("らりるれろわをんっゃゅょアイウエ"), SINGLE)
_row(0xC0, list("オカキクケコサシスセソタチツテト"), SINGLE)
_row(0xD0, list("ナニヌネノハヒフヘホマミムメモヤ"), SINGLE)
_row(0xE0, ["ユ","ヨ","ラ","リ","ル","レ","ロ","ワ","ン","ァ","ィ","ゥ","ェ","ォ","ッ","ャ"], SINGLE)
_row(0xF0, ["ュ","ョ","Ｈ","Ｐ",None,"ー","‥","！","？","／","：","（","）"," ",None,None], SINGLE)

KANJI: dict[int, str] = {}
_row(0x00, list("火水土風光闇邪気魔幻術法頭体腕足"), KANJI)
_row(0x10, list("首指盾力父母男女大地剣弓知精神鳥"), KANJI)
_row(0x20, list("攻撃防御輪愛魅波竜影破睡生命戦士"), KANJI)
_row(0x30, list("翔霧巨人迷森海湖月島山雷本死夢想"), KANJI)
_row(0x40, list("必円舞流殺一文透明字震凍二国帝城"), KANJI)
_row(0x50, list("乱主妻娘弟皇太子殿下上朝騎彗隊突"), KANJI)
_row(0x60, list("日後私斬団敵飛東西南北金王射族領"), KANJI)
_row(0x70, list("船公都夫兵星宮長軍中海号冷狂悪助"), KANJI)
_row(0x80, ["ア","イ","ウ","エ","オ","カ","キ","ク","恐","コ","サ","シ","ス","盗","界","タ"], KANJI)
_row(0x90, ["チ","ツ","テ","ト","雪","ニ","道","々","敗","ハ","痺","フ","名","誉","麻","ミ"], KANJI)
_row(0xA0, ["ム","メ","物","木","ユ","世","ラ","リ","ル","十","ロ","陸","ン","者","陛","ュ"], KANJI)
_row(0xB0, ["旅","－","ァ","ザ","穴","バ","ゴ","ガ","ビ","ド","ィ","賊","衝","三","段","残"], KANJI)


def decode(data: bytes, stop=(0xFF,), controls: bool = True) -> str:
    out: list[str] = []
    i = 0
    while i < len(data):
        b = data[i]
        if b in stop:
            break
        if b == 0x3F and i + 1 < len(data):
            c = KANJI.get(data[i + 1])
            out.append(c if c is not None else f"<3F{data[i+1]:02X}>")
            i += 2
            continue
        c = SINGLE.get(b)
        if c is not None:
            out.append(c)
        elif controls:
            out.append(f"<{b:02X}>")
        i += 1
    return "".join(out)


def encode(text: str) -> bytes:
    single_rev = {v: k for k, v in SINGLE.items()}
    kanji_rev = {v: k for k, v in KANJI.items()}
    out = bytearray()
    for c in text:
        if c in single_rev:
            out.append(single_rev[c])
        elif c in kanji_rev:
            out.extend((0x3F, kanji_rev[c]))
        else:
            raise ValueError(f"unmapped character: {c!r}")
    return bytes(out)
