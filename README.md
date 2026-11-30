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

## Assembler profiles

| Linux x86-64 profile | ELF size | Role |
|---|---:|---|
| [NAS0–NAS3](genesis/assembler/README.md) | 4827 B | Four independently auditable bootstrap stages |
| [Compact NAS0–NAS3](optimized/README.md) | 4701 B | Smaller byte-equivalent stages |
| [Unified NAS](unified/README.md) | 3536 B | Smallest complete NAS profile, five modes |
| [F1-C](fused/compact/README.md) | 3636 B | Binary records and NiCE-packed table headers |
| [F2-Sparse](fused/sparse/README.md) | 3842 B | Separate raw bytes and sparse relocation events |

The 250 B G0 seed brings Unified NAS's total bootstrap size to **3786 B**.
The NAS tools run on Linux x86-64 and encode subsets of x86-64 and
AArch64. Each assembly retains stage-specific 64 KiB capacities and
256-symbol limits. See the [benchmarks](docs/BENCHMARKS.md) for workload
and tool comparisons and the [archive](archive/README.md) for the original
F1 and older seeds.

## NiCE and NiCE-Fusion

[NiCE](docs/NICE.md) (Niron Cardinality Encoding) describes exact
representations for finite instruction and relocation data. The
[variant comparison](docs/NICE_VARIANTS.md) covers individual formats,
measured trade-offs and NiCE-Adaptive A0–A2.

[NiCE-Fusion](docs/SCALING.md) is the name of the former F3 research
direction. Its [native L0 relocator](fusion/link/README.md) applies
checked fixups to flat images with 64-bit offsets. The [L1 module
driver](fusion/README.md) aligns independently assembled inputs, resolves
names and feeds L0. Builds can span the per-unit NAS limits. The scaling
roadmap covers object formats, source-level debugging and broader ISA and
platform support.

## Verification

The canonical HEX images are audited against assembly sources and checked
for native reproduction. [CI](.github/workflows/genesis.yml) tests G0 on
Linux x86-64/AArch64 and Windows x64, and runs NAS and relocation tests on
Linux x86-64. Genesis originated in [Niron SDO](https://github.com/LuwnFM/Niron-SDO).
