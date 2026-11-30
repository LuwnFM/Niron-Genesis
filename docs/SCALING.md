# NiCE-Fusion: scaling beyond the seed

NiCE-Fusion is the successor research direction to F2-Sparse (formerly
planned as F3). Keep the minimal, reproducible seed and existing NAS
contracts. A scalable toolchain is a separate layer, not a promise that
a 3.5 KiB bootstrap assembler already replaces NASM/LLVM.

## Stages

| Constraint | Approach | Status |
|---|---|---|
| 64 KiB source/output | Stream bounded local units, link using global offsets and a caller budget | L0 flat-image relocation implemented; unit producer pending |
| 256 labels | Local compact label IDs; global indexed symbol directory on disk | L0 accepts u64 indexed symbol table; name resolution pending |
| Limited ISA | Shared verified instruction descriptors, independently audit opcode coverage | Existing subsets only |
| No linker | Sections, imports/exports, symbols, alignment, relocation ranges, object/executable writers | L0 prelaid flat image; full linker pending |
| No debug info | Optional source map in a separate file; DWARF/CodeView later | Planned |
| Commercial integration | ABI, ELF/COFF/Mach-O/Wasm where appropriate, libraries, diagnostics and tooling | Planned, separate from seed |

L0 reads the immutable flat manifest by offset, so scratch space is
independent of input size and symbol count. It validates relocation
intervals and symbol offsets before emission, then streams raw gaps
and applies fixups. No global tick or heap. Size arithmetic and
actual OS file limits still apply. Not a complete linker: placement,
symbol resolution across independently compiled objects and section
format emission remain separate work. Do not equate wider indices
with typed pointers at the source-language level.

For each local unit j, let L_j be its size and A_j its alignment.
Global base P_j=align_up(P_{j-1}+L_{j-1},A_j), with checked addition.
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
