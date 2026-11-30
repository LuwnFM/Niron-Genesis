<div align="center">

# NIRON · GENESIS

**Native bytes. Reproducible origins.**

Minimal strict hexadecimal decoders and a staged native bootstrap assembler.

[![Native CI](https://github.com/LuwnFM/Niron-Genesis/actions/workflows/genesis.yml/badge.svg)](https://github.com/LuwnFM/Niron-Genesis/actions/workflows/genesis.yml)
![Host](https://img.shields.io/badge/host-Linux%20x86__64-252525)
![Runtime](https://img.shields.io/badge/runtime-no%20heap-orange)

[Quick start](#quick-start) · [Bootstrap chain](#bootstrap-chain) · [Benchmarks](docs/BENCHMARKS.md) · [Русский](README.ru.md)

</div>

---

## Three decoders. One strict grammar.

| Linux x86-64 variant | Complete ELF | Explicit buffer | Best use |
|---|---:|---:|---|
| **Minimal** | **250 B** | 8 B | Initial trusted seed |
| **Fast** | **319 B** | 4096 B | General bulk decoding |
| **SIMD** | **628 B** | 4096 B | Dense HEX (baseline SSE2) |

All accept case-insensitive hexadecimal digits, ASCII whitespace, and LF-delimited
`#` comments. Invalid characters and incomplete bytes are rejected. No libc,
heap allocation, dynamic linker or mandatory external compiler. The buffered
variants have different read-ahead and output timing from Minimal.

## Quick start

Materialize the first seed using an independently trusted hex writer
(the following example uses Python only for this initial step):

```sh
python3 -c "from pathlib import Path; Path('g0').write_bytes(bytes.fromhex(Path('genesis/seed/x86_64-linux.hex').read_text()))"
chmod +x g0
./g0 < genesis/fast/x86_64-linux.hex > g0-fast
chmod +x g0-fast
printf '48 65 6c 6c 6f 0a # Hello\n' | ./g0-fast
```

Reproduce the seed without Python:

```sh
./g0-fast < genesis/seed/x86_64-linux.hex > g0-rebuilt
cmp g0 g0-rebuilt
```

See the [seed contract](genesis/seed/README.md) for Windows and ARM64
materialization. Exit statuses: 0 success, 1 I/O error, 2 malformed input.
Discard partial output after failure. The default Linux SIGPIPE disposition
can also terminate the process.

## Bootstrap chain

```mermaid
flowchart LR
  G0["G0 · HEX"] --> NAS0["NAS0 · fixups"]
  NAS0 --> NAS1["NAS1 · symbols"]
  NAS1 --> NAS2["NAS2 · operands"]
  NAS2 --> NAS3["NAS3 · memory"]
  NAS3 --> N["Native machine bytes"]
```

| Stage | Native Linux x64 image | Responsibility |
|---|---:|---|
| [NAS0](genesis/assembler/README.md) | 827 B | Raw bytes, numeric labels and relocation fixups |
| [NAS1](genesis/nas1/README.md) | 1344 B | Named labels and limited mnemonics |
| [NAS2](genesis/nas2/README.md) | 1443 B | Register and immediate instruction encoding |
| [NAS3](genesis/nas3/README.md) | 1213 B | Memory operands and stack operations |

Minimal + NAS0–NAS3 totals **5077 bytes**, excluding optional decoders.
The assembler host is Linux x86-64; supported instruction subsets target
x86-64 and AArch64. Seed images additionally exist for Linux AArch64
(376 B) and Windows x64 (1536 B). Genesis is a raw bootstrap toolkit,
not a complete assembler, linker, or verified source-language compiler.

## Compact NAS profile

The [optional compact stages](optimized/README.md) preserve the baseline
grammar, limits and output bytes. They are checked against the baseline,
GNU as and Clang; the original chain remains available.

| Stage | Baseline ELF | Compact ELF |
|---|---:|---:|
| NAS0 | 827 B | 805 B |
| NAS1 | 1344 B | 1335 B |
| NAS2 | 1443 B | 1382 B |
| NAS3 | 1213 B | 1179 B |
| Minimal + NAS0–NAS3 | 5077 B | **4951 B** |

The compact profile passed 5668 exact differential cases and 35804
independent register/immediate/memory encoding checks; all three
native reproductions of each stage match. No increased workspace.

## Unified NAS

[Unified NAS](unified/README.md) combines all four compact stages into
a single **3536-byte** ELF; with Minimal the bootstrap chain is **3786 B**.
Modes 0–3 preserve each stage's interface, mode a emits the final
machine bytes in one process. It reuses fixed storage and shared parsers,
retaining intermediate limits and validation. The separate chain remains
available. [Mathematical model](docs/UNIFIED_MODEL.md).

| Mixed instruction groups | Separate compact chain | Unified |
|---|---:|---:|
| 128 | 1.7219 ms | 0.7407 ms |
| 512 | 3.1147 ms | 1.9471 ms |

Seven-run CI medians, identical output, startup and pipe I/O included.
Intermediate text still exists; this is shared-kernel composition,
not full single-pass fusion.

## Binary fusion F1

[Optional F1](fused/README.md) (3659 B) replaces the final internal HEX
stream with typed binary records and swaps buffers without copying.
NAS0–NAS3 standalone modes remain intact. Unified (3536 B) remains the
smallest full profile. F1 is slightly faster in the measured workload;
see [computational bounds](docs/COMPUTATIONAL_BOUNDS.md) for exact
representation limits, physical cost models and CPU-specific selection.

## Cardinality encoding (NCE)

[F1-C](fused/compact/README.md) (3636 B) packs bounded table fields and
skips impossible mnemonic matches. Raw and mixed input are faster
in the measured workload; 13-bit relocation packing remains experimental
(3806 B) and does not reduce reserved stack yet.
[Proofs, tradeoffs and measured medians](docs/NCE.md). Optional [block and prefix research](docs/NCE_BLOCKS.md) compares 9/14-bit, sparse-mask and base-21 native kernels without changing the trusted chain.

## Performance

**Measured medians, milliseconds; smaller is faster.** Local Linux x86-64,
Intel Xeon Platinum 8573C, file I/O and process startup included, exact
output verified. Different workloads and revision-specific measurements
must not be treated as universal speedups.

| Dense HEX, decoded size | 16 KiB | 1 MiB |
|---|---:|---:|
| Minimal 250 B | 17.94 | 1002.00 |
| Stage0 hex0 229 B | 16.47 | 994.87 |
| Fast 319 B | 0.61 | 17.52 |
| GNU basenc 9.7 | 3.05 | 7.67 |

Five-run initial comparison. A separate five-run SIMD test measured
6.105 ms for 1 MiB dense HEX, versus Fast 15.610 ms and GNU basenc 8.497 ms.
Formatted input instead favored Fast (20.261 ms vs SIMD 25.393 ms).

| Identical rel32 jumps | Complete ELF | 1024 | 8192 |
|---|---:|---:|---:|
| Stage0 hex1 | 622 B | 5.7889 | 43.1101 |
| NAS0 baseline | 827 B | 1.6232 | 1.5729 |
| NAS0 compact | 805 B | 1.5905 | 1.6832 |
| GNU as 2.44 + objcopy | 954752 B combined | 6.2855 | 12.6653 |

Seven-run local comparison, identical flat x86-64 machine bytes (5120 and
40960 bytes). Stage0 uses filename arguments, NAS0 stdin/stdout, and GNU
as writes an object before objcopy extracts .text. Dynamic libraries
excluded from GNU tool sizes. Stage0 hex1 is smaller, but its label
grammar, input/error behavior and supported fixups differ. GNU as and
NASM cover much larger instruction sets and object formats. Helix's
published five bootstrap rungs total 4423 B (different functionality).
No full functional equivalence or world-record claim.

A separate CI run measured the whole mixed-instruction pipeline
(NAS3 → NAS2 → NAS1 → NAS0) against GNU as + objcopy:

| Repetitions of movabs/store/add | 128 | 512 |
|---|---:|---:|
| Original NAS chain | 1.3069 ms | 2.5039 ms |
| Compact NAS chain | 1.3244 ms | 2.4439 ms |
| GNU as + objcopy | 3.1756 ms | 4.2351 ms |

Seven-run CI medians, identical 2689/10753-byte outputs; see
[methodology, per-stage medians and all results](docs/BENCHMARKS.md). Reproduce with
`python tests/benchmark_nas.py` (optionally `--stage0-hex1 /path/to/hex1`).

## Where Genesis fits

| Use case | Why Genesis | Boundary |
|---|---|---|
| Source bootstrap and audit | Tiny inspectable seed, deterministic native bytes, no libc/heap after initial materialization | Trust the initial byte writer, OS and CPU |
| Custom compiler backend experiments | Named and numeric symbols, fixed relocation semantics, partial x64/AArch64 instruction encoders | Not a general assembler/linker; 64 KiB source/output and 256 symbols |
| Small firmware / OS / binary fixtures | Generate flat bytes and test instruction encoding without a full external compiler | Host assembler is Linux x64; no firmware linker or flash tool |
| Bulk HEX transport | Fast or SSE2 with strict syntax and bounded 4096 B buffer | No cryptographic authentication; discard output on errors |

Strengths: compact size, explicit resource bounds, exact reproducibility,
strict parsing, independent tests, offline use. Trade-offs: restricted ISA
coverage, intermediate textual lowering in NAS1–NAS3, fixed prototype
capacities, no general macros/object linker/debug information; the
full pipeline pays process and intermediate parsing costs. No claim
that Genesis is generally faster than production assemblers.

## Verification

Canonical executable HEX images are the bootstrap source of truth.
NAS sources and readable assembly audit descriptions are checked independently.
Python, GNU as and Clang are test-only tools. CI tests native seeds on
Linux x86-64/AArch64 and Windows x64; ISA oracles on Linux x86-64.
The [history](history/README.md) preserves previous 331-byte and 255-byte
seeds without including them in the current chain.

Genesis originates in [Niron SDO](https://github.com/LuwnFM/Niron-SDO),
an experimental systems language. Crystal executable writers and semantic
verification remain in that project. Genesis can be used without it.

## NiCE-Adaptive

[NiCE-Adaptive A0](adaptive/README.md) is a 1026-byte native selector/encoder for five exact representations with a checked frame-size budget, allowed format mask and caller-supplied cost estimates. [Model and next steps](docs/NICE_ADAPTIVE.md). [A1](adaptive/decode/README.md) adds an 808-byte checked decoder. Experimental, not a replacement for F1-C.

The [F1-16 dispatch audit](docs/F1_DISPATCH.md) evaluates direct loads,
LODSW and sign-bit layouts against F1-C with measured medians. No
consistent speed advantage was found; F1-C remains unchanged.

[NiCE-Adaptive A2](adaptive/blocks/README.md) adds exact size-first block selection with global fallback (1199 B encoder / 878 B decoder). No change to F1-C.

## Sparse relocation fusion

[Optional F2-Sparse](fused/sparse/README.md) (3842 B) separates raw bytes from offset-indexed relocation events and avoids re-reading raw bytes on the second pass. Measured modest improvements on raw/mixed inputs and real canonical Genesis images, but slower dense jumps and +206 B over F1-C. F1-C remains unchanged.
