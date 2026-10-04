#!/usr/bin/env python3
"""Build bounded material/init probes only; never promote them as quest fixtures."""
import hashlib
CURRENT='4f091ffeee17e7cd0031374bcd098741bdf1bdcbce2c1b5581ca4a7787a190e0'
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise ValueError(m)
def op47(a,v):return bytes([0x47,a>>8,a&255,v])
def build(b,standing):
 old=b[0x114200:0x1142cf];k=old.index(bytes.fromhex("130c3024"))
 need(sha(b)==CURRENT,"current pin")
 insert=bytearray()
 # Queue must be overwritten before enabling settings08; no random F1 left active.
 for actor in [0xa,9,0xc,8,0xb,7]:
  insert+=bytes([0x4a,actor,1,0])
  for a,v in [(0x1165+actor,0),(0x147c+2*actor,0xff if standing else 0xa8),(0x147d+2*actor,0 if standing else 2),(0x145d+actor,0xa if standing else 0x68),(0x143e+actor,8 if standing else 0)]:insert+=op47(a,v)
 new=old[:k]+insert+old[k:];need(len(new)==351 and len(insert)==144,'bound')
 c=bytearray(b);c[0xcfc94:0xcfc96]=bytes.fromhex('b506');c[0x114200:0x114200+len(new)]=new
 edits=[]
 for before,after in [(bytes.fromhex('a9cf8d9f12a9c28da012'),bytes.fromhex('a95f8d9f12a9c38da012')),(bytes.fromhex('ad9c12c9cdc2'),bytes.fromhex('ad9c12c95dc3'))]:
  block=b[0x10e100:0x10e21b];need(block.count(before)==1,'operand unique');off=0x10e100+block.index(before);c[off:off+len(before)]=after;edits.extend(i for i in range(off,off+len(before))if c[i]!=b[i])
 c[0x7fdc:0x7fe0]=bytes(4);cs=(sum(c)+510)&65535;c[0x7fdc:0x7fe0]=(cs^65535).to_bytes(2,'little')+cs.to_bytes(2,'little');diff=[i for i,(x,y)in enumerate(zip(b,c))if x!=y];allowed=set(range(0x114200,0x11435f))|set(range(0x7fdc,0x7fe0))|{0xcfc94,0xcfc95}|set(edits);need(not set(diff)-allowed,'outside changes')
 return c,dict(probe_only=True,standing=standing,parent_sha256=sha(b),output_sha256=sha(c),new_ram=0,new_actors=0,insert_bytes=len(insert),insert_offset=f'{0x114200+k:06X}',wake=f'22:{0xc200+k+len(insert):04X}',end='22:C35F',insert_hex=insert.hex().upper(),changed_bytes=[dict(offset=f'{i:06X}',before=f'{b[i]:02X}',after=f'{c[i]:02X}')for i in diff])
