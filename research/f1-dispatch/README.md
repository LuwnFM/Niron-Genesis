# F1 dispatch experiments

Internal variants of F1-C, not default-chain replacements. Direct loads the
16-bit record once, advances the cursor, and preserves a marker's value
in CL until the binary pair handler consumes it. String uses RSI/LODSW;
sign adds bit 15 as a relocation discriminator, removes it on dispatch,
and preserves public modes. All require stage-wise equivalence.
The original has no jump table to delete; x86 indexed addressing already
supports scaled indices. Indirect jumps require exact targets and proof
of offset range. Do not equate offsets into pointer data with offsets
into executable handler code. Run tests/test_f1_dispatch.py for independent
assembly, exact five-mode differential comparisons and measured medians.
No published speed or size conclusion until results are available.
