# History

- Initial strict Minimal: 331-byte Linux x64 ELF.
- Compact Minimal: 255 bytes, strict grammar retained.
- Buffered Fast: 344-byte ELF, 4096-byte in-place buffer.
- Current Minimal: 250 bytes; Fast: 319 bytes; SSE2 SIMD: 628 bytes.
- NAS0–NAS3: independent native bootstrap stages for x64 and AArch64 instruction subsets.
- Standalone Genesis extraction from Niron SDO, with native CI, independent oracles,
  benchmark harness and historical seeds.

Historical versions are not part of the current minimum toolchain.
