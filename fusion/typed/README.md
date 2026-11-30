# NiCE-Fusion U1 — typed streaming machine records

Experimental compiler-facing binary interface, independent of U0 textual modes. Native x86-64 hosts Linux and Windows; target encodings x86-64 and AArch64. No text scanning, intermediate text buffers, symbol table or heap. The input is a byte stream, and output is raw machine bytes, not an object file or executable.

Header (24 bytes, little-endian): ASCII `NIRONU1\0`, u64 output budget, u64 target (1 x64, 2 AArch64). Then zero or more 16-byte records: opcode, destination, source, raw count (each u8), reserved u32=0, payload u64. EOF must be on a record boundary.

| Opcode | Operation | Fields |
|---:|---|---|
| 0 | Raw bytes | dst/src=0, count 1–8, unused high payload bytes zero |
| 1–2 | RET / NOP | all other fields zero |
| 3–9 | MOV, ADD, SUB, XOR, AND, OR, CMP | dst/src registers; count/payload zero |
| 10 | MOV immediate u64 | dst register; src/count zero |

Two-operand register semantics: dst = dst op src, CMP compares dst and src, MOV copies src. Registers x64 0–15, ARM64 0–30 (no SP or zero register operand). ARM64 immediate always uses MOVZ and three MOVK (16 bytes), x64 movabs 10 bytes. Raw bytes are an explicitly trusted machine-code escape, not a safety guarantee. A compiler must validate its own semantics; U1 validates encoding fields only.

Output budget is checked before each record is emitted; input length and output size are not limited to 64 KiB. No labels or fixups in this interface: use P/L module tools. Status 0 success, 1 I/O, 2 invalid/truncated, 3 budget exhausted. Output before any error is provisional; discard it. Linux default SIGPIPE may terminate instead of returning 1. No command-line arguments required. Kernel frame 64 bytes, plus bounded call/host ABI scratch; OS memory excluded. Windows fixed-base PE without CRT, ASLR or unwind tables. GNU assembler and Python are developer audit tools, not runtime dependencies.

The existing U0 remains unchanged for NAS0–3 and a mode. U1 is not a full replacement for textual NAS or a complete ISA. Native ARM64 host, additional instruction forms and compiler integration remain pending.
