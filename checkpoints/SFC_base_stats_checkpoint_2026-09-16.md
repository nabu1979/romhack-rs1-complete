# SFC base-stats checkpoint — 2026-09-16

Reviewed: 2026-09-27

- report SHA-256: `3f1e4d02b4d8f4286765f712cbd6167bba7c18ba6f4da655b68aa1101930a7b6`
- ZIP size: `2,505,633 bytes`
- ZIP SHA-256: `3da6cccab1401ec881073e699fbfa3bdb1241cab423d396aac8d43519043e007`
- entries: `138`
- expanded total: `3,124,148 bytes`
- ZIP CRC: pass

Accepted as the repaired continuation baseline after scoped-spawn.

Validation summary:
- stats: `30,63,97,53,80,57,40,120`,
- register/context/stack comparisons: 9,
- unchanged actor cases: 8,
- allocation-failure zero-result case checked,
- ROM definition bytes observed: 24,
- selected action: `81:07`,
- private RNG end: `52:0F`,
- old hook failure-branch conflict repaired: true,
- observed AI path copies only latter four current stats,
- all stat effects validated: false,
- full enemy conversion: false.

Binary ROM/states remain outside GitHub; this file records identity and reviewed scope.
