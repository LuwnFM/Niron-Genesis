# NiCE-Fusion: scaling beyond the seed

NiCE-Fusion is the successor research direction to F2-Sparse (formerly
planned as F3). Keep the minimal, reproducible seed and existing NAS
contracts. A scalable toolchain is a separate layer, not a promise that
a 3.5 KiB bootstrap assembler already replaces NASM/LLVM.

## Stages

| Constraint | Approach | Status |
|---|---|---|
| 64 KiB source/output | Stream bounded local units, link using global offsets and a caller budget | Native [L1](../fusion/modules/README.md) lays out modules for L0; compiler producer pending |
| 256 labels | Local compact label IDs; global indexed symbol directory on disk | L1 and L0 use u64 symbol indices; names resolve in the producer |
| Limited ISA | Shared verified instruction descriptors, independently audit opcode coverage | Existing subsets only |
| No linker | Sections, imports/exports, symbols, alignment, relocation ranges, object/executable writers | L1 placement and L0 relocation for flat images; object formats pending |
| No debug info | Optional source map in a separate file; DWARF/CodeView later | Planned |
| Commercial integration | ABI, ELF/COFF/Mach-O/Wasm where appropriate, libraries, diagnostics and tooling | Planned, separate from seed |

L0 reads the immutable flat manifest by offset, so scratch space is
independent of input size and symbol count. It validates relocation
intervals and symbol offsets before emission, then streams raw gaps
and applies fixups. No global tick or heap. Size arithmetic and
actual OS file limits still apply. L1 handles placement of indexed flat
modules. Name resolution and executable format emission remain in the
compiler and Crystal.

For each local unit j, let L_j be its size and A_j its alignment.
With load base B, the module offset is
P_j=align_up(B+P_{j-1}+L_{j-1},A_j)-B, with checked addition.
For a symbol at local offset q, S=P_j+q. A global REL32 fixup at
field position p uses S-(p+4), with signed range validation.
Use local dense indices with NiCE widths; widen only the global
directory where required. For large targets, use streaming indexed
IR, explicit workspace and disk budgets, no hidden dynamic heap.
Code placement and relocation overflow must be checked, not truncated.
ARM long branches and x64 branch islands are future layout transforms.

The next fusion work removes NAS2/NAS3 textual boundaries by emitting
typed instruction records directly, preserving legacy stage error
precedence and exact outputs. L0 does not implement that transformation.
For web/mobile/backend use, Niron SDO needs a complete source compiler,
platform ABI/runtime interfaces, packages and deployment targets;
Genesis is the reproducible bootstrap and binary tooling layer.

## U0 direct fusion

[U0](../fusion/direct/README.md) already eliminates generated HEX
expansions at both upper-stage boundaries with one-byte cardinality
tags and a shared virtual budget. Remaining textual tokens and
multiple passes still exist; the old NAS source limits are unchanged.
Measured 3913 B and 16.4% lower mixed-workload wall time than F2 in
one CI run, but not a universal improvement. Keep it optional.

## Named module producer P0

[P0](../fusion/producer/README.md) translates NIRONP1 names into NIRONM1 indices. It preserves L1/L0, requires immutable seekable input and uses fixed scratch. Its quadratic search is an audit baseline, not a scalable index. Crystal's verified IR emitter remains pending. Next: a sorted on-disk index with checked coverage, unique names and deterministic lookup; retain the module-order symbol IDs.

[P1](../fusion/producer/indexed/README.md) now implements checked sorted-ID resolution with fixed scratch and no permutation bitset. The input index is supplied; native index construction is the next dependency for a fully native named compilation path. P0 stays available for independent differential tests.

[P2](../fusion/producer/sort/README.md) implements native index construction in the staged NIRONP2 output file, with 8*S required index bytes, O(S log(1+S)) name comparisons, and fixed explicit memory. P0 remains the small baseline; P1 remains the independent validated index reader. Next: verified Crystal emitter and binder.
