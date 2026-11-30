<div align="center">

# NIRON · GENESIS

**Native bytes. Reproducible origins.**

Tiny bootstrap tools, exact cardinality encoding and scalable native binary tooling.

[![Native CI](https://github.com/luwn-dev/Niron-Genesis/actions/workflows/genesis.yml/badge.svg)](https://github.com/luwn-dev/Niron-Genesis/actions/workflows/genesis.yml)

[Русский](README.ru.md) · [Documentation](docs/README.md) · [Benchmarks](docs/BENCHMARKS.md)

</div>

## Native bootstrap

| Linux x86-64 tool | ELF | Purpose |
|---|---:|---|
| [Minimal](genesis/seed/README.md) | 250 B | Initial strict HEX seed |
| [Fast](genesis/fast/README.md) | 319 B | Buffered HEX |
| [SIMD](genesis/simd/README.md) | 628 B | Dense HEX (SSE2) |
| [Unified NAS](unified/README.md) | 3536 B | Smallest complete NAS profile |
| [F1-C](fused/compact/README.md) | 3636 B | Binary records and compact tables |
| [F2-Sparse](fused/sparse/README.md) | 3842 B | Raw bytes and separate relocation events |
| [NiCE-Fusion U0](fusion/direct/README.md) | 3913 B | Binary groups across upper NAS stages |
| [NiCE-Fusion Link L0](fusion/link/README.md) | 937 B | Streaming global relocations |
| [NiCE-Fusion L1](fusion/modules/README.md) | 1219 B | Indexed module placement |
| [NiCE-Fusion P0](fusion/producer/README.md) | 952 B | Experimental named-module producer |
| [NiCE-Fusion P1](fusion/producer/indexed/README.md) | 1050 B | Checked sorted-index name resolution |
| [NiCE-Fusion P2](fusion/producer/sort/README.md) | 1295 B | Native disk index construction |

Minimal + Unified = **3786 bytes**. F1-C remains the compact binary NAS profile; F2 is optional. Sizes are executable bytes, not RAM. NAS hosts: Linux x86-64; supported target subsets: x86-64 and AArch64. Seed also runs on Linux ARM64 and Windows x64.

```sh
# Initial materialization with an independently trusted HEX writer:
python3 -c "from pathlib import Path; Path('g0').write_bytes(bytes.fromhex(Path('genesis/seed/x86_64-linux.hex').read_text()))"
chmod +x g0
./g0 < unified/x86_64-linux.hex > nas
chmod +x nas
./nas 0 < unified/x86_64-linux.nas0 > nas-rebuilt
cmp nas nas-rebuilt
./nas a < examples/memory42-x64.nas3 > machine.bin
```

No heap, libc or mandatory external compiler in the native path after initial materialization. Canonical HEX/NAS sources are reproduced byte-for-byte; readable assembly, Python and external assembler oracles are for independent audit.

## Performance

Selected same-output medians (ms); see [methodology and competitor comparisons](docs/BENCHMARKS.md).

| Decoder | ELF | Dense HEX, 1 MiB |
|---|---:|---:|
| Stage0 hex0 | 229 B | 994.87 |
| Minimal | 250 B | 1002.00 |
| Fast | 319 B | 17.52 |
| GNU basenc 9.7 | 59816 B | 7.67 |

Separate five-run test: SIMD 6.105 ms, Fast 15.610 ms, GNU basenc 8.497 ms. Formatted input favored Fast. Different grammars, runtime dependencies and measurement runs; no record or universal speed claim.

| Full NAS profile | ELF | Minimal + profile |
|---|---:|---:|
| Original stages | 4827 B | 5077 B |
| Archived compact stages | 4701 B | 4951 B |
| Unified | 3536 B | 3786 B |
| Archived F1 | 3659 B | 3909 B |
| F1-C | 3636 B | 3886 B |
| F2-Sparse | 3842 B | 4092 B |
| NiCE-Fusion U0 | 3913 B | 4163 B |

## NiCE — Niron Cardinality Encoding

Exact, lossless representation selection by state cardinality, context and measured processing cost. For 5376 independent alternatives, 13 bits is the minimum fixed record width; it is not the minimum for variable-length or block streams.

| Method | Encoded bits / record* | Status |
|---|---:|---|
| Dense16 (F1) | 16 | Active binary NAS |
| NiCE-8 | 8 | Raw-only context |
| NiCE-13 | 13 | Experimental split planes |
| NiCE-E | 8/16/24 | Experimental escape code |
| NiCE-P | 9/14 | Native research kernel |
| NiCE-M8 | 9 + 8p | Native sparse-mask kernel |
| NiCE-B5/64 | 12.8 | Native base-21 block kernel |
| NiCE-B5/62 | 12.4 | Exact theoretical block width |
| Balanced prefix | 9/13/14 | Theoretical candidate |

*p is the nonzero-category fraction; full groups, before frame/tail overhead. See [individual comparisons and proofs](docs/NICE.md), [native codec measurements](docs/NICE_BLOCKS.md), and [computational bounds](docs/COMPUTATIONAL_BOUNDS.md).

## NiCE-Fusion and scalability

The F3 successor direction is **NiCE-Fusion**. U0 bypasses generated HEX at both upper NAS boundaries, preserving public modes and virtual capacity. It remains optional. Link L0 removes fixed 64 KiB / 256-symbol caps for a prelaid binary image, with 4 KiB transfer buffer and explicit output budget. Verified 1 MiB, 10001 symbols, 10000 fixups; native cross-region call. NAS source limits remain. Full object linking, expanded ISA, debug information and complete elimination of textual tokens are still planned.

Genesis is a bootstrap and binary tooling layer, not a complete commercial application compiler. [Scaling roadmap](docs/SCALING.md) · [Niron SDO](https://github.com/luwn-dev/Niron-SDO).

[Native L1](fusion/modules/README.md) places indexed flat modules and
feeds L0 using fixed scratch space. [P0](fusion/producer/README.md)
resolves names into L1 indices with fixed scratch, but quadratic search.
[P1](fusion/producer/indexed/README.md) verifies a supplied sorted index
and resolves names in O(S + R log(1+S)) name operations. [P2](fusion/producer/sort/README.md)
constructs the index natively in the required output file with fixed memory;
P2+P1 includes sorting and resolution in O((S+R) log(1+S)) name operations.
Crystal still needs a verified IR emitter; the native P0/L1/L0 chain is
an experimental flat-image path, not a general compiler.

## Repository

- `genesis/` — seeds and independent NAS stages.
- `unified/`, `fused/compact/`, `fused/sparse/`, `fusion/` — current assembler and scaling profiles.
- `research/` — optional codecs; `archive/` — superseded images and comparison baselines.
- `docs/`, `examples/`, `tests/` — contracts, reproducible examples and audit.
- [History](CHANGELOG.md) · [Archive](archive/README.md).

## NiCE-Adaptive

| Stage | Encoder | Decoder | Purpose |
|---|---:|---:|---|
| A0/A1 | 1026 B | 808 B | Exact whole-stream selection and strict decoding |
| A2 | 1199 B | 878 B | Per-256-record selection with global fallback |

A2 never exceeds the smallest allowed global frame under size-first selection. On clustered synthetic input: 31358 → 28711 B; no universal speedup or reserved-memory reduction claimed. A0 also supports supplied cost estimates. Not integrated into the default NAS hot path.

[Adaptive contracts and measurements](docs/NICE_ADAPTIVE.md) · [A2](adaptive/blocks/README.md).
