# NiCE-Fusion

NiCE-Fusion is the project name for the former F3 direction. It covers
two related tracks: compiling larger programs from bounded units, and
fusing NAS passes through a typed instruction representation. The
scaling track now has a native relocation kernel and a hosted driver.

## Building past the local NAS limits

| Constraint | Implemented | Next step |
|---|---|---|
| 64 KiB source/output per NAS unit | [L1](../fusion/README.md) lays out separately assembled flat modules with checked 64-bit offsets and an explicit image budget | Emit module records directly from NAS or Niron SDO so builds can split units at function or section boundaries |
| 256 NAS symbols per unit | L1 assigns global indices for local definitions and exported names; [L0](../fusion/link/README.md) checks the indexed directory | Add a versioned on-disk object format and indexed symbol storage for large hosted builds |
| Flat images only | L0 applies checked ABS64, x86 relative fields and AArch64 branches; L1 resolves module references | Add section permissions, entry points and addends, then emit ELF on Linux and COFF for Windows toolchain integration |
| Restricted x86-64 and AArch64 instruction subsets | The existing audited NAS subsets remain available | Extend per-target instruction tables with independent encoding oracles; plan checked thunks for branch targets beyond immediate range |
| No source-level debug information | Module offsets survive up to layout | Carry source spans and instruction offsets through relocation; emit a source-map sidecar first, then DWARF or CodeView for the selected target |

L1 aligns the absolute load address of each module. For base address
`B`, previous end offset `E` and power-of-two alignment `A`, its start
offset is `align_up(B + E, A) - B`. A symbol at local offset `q`
gets the start offset plus `q`. A REL32 at field offset `p` stores
`symbol_offset - (p + 4)` only if it fits a signed 32-bit field.
L0 validates offsets and patches before streaming the image. Its fixed
native scratch is 4224 bytes plus up to 16 bytes call scratch. The
hosted driver's metadata, temporary disk and image budget are
documented in the [L1 contract](../fusion/README.md).

## NAS pass fusion

Replace the NAS2/NAS3 text handoffs with typed instruction and relocation
records. Resolve operands through one checked encoder and measure the
end-to-end size, scratch and throughput against Unified, F1-C and
F2-Sparse. Preserve exact output and legacy stage error ordering.
[NiCE-Adaptive](NICE_ADAPTIVE.md) is a candidate for transport or storage
of typed records after measuring conversion and decoding costs; the
current module driver uses the L0 offset table and flat bytes. The
earlier F3 target of an assembler image below 3536 bytes is a research
goal. L0's 937 bytes measure only the relocation executable.

## Application toolchains

For a hosted backend, start with Linux ELF and a C ABI module that
links against an existing runtime. On Windows, add COFF output and let
the system linker produce a PE executable. Validate stack alignment,
calling convention, sections, symbol visibility and debugger source
locations with a small cross-language program on each target. For web,
add a WebAssembly target and explicit host imports. For mobile, target
the applicable SDK and ABI through its native build and packaging
tools. These targets also need a source compiler, runtime bindings,
dependency management and build tooling in [Niron SDO](https://github.com/LuwnFM/Niron-SDO).
The Genesis seed remains the reproducible entry point into the toolchain.
