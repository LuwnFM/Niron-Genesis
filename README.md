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

## Performance

For 1 MiB decoded data in one local file-I/O benchmark (median of five runs),
Fast took 15.61 ms, SIMD 6.11 ms and GNU basenc 8.50 ms on dense HEX.
Formatted HEX favored Fast: 20.26 ms versus SIMD 25.39 ms.
These are measured results for a particular environment, not universal speed
guarantees. See [methodology and competitor comparison](docs/BENCHMARKS.md).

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
