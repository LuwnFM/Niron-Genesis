# Archive · Архив

| Implementation | Why it is kept |
|---|---|
| [G0 Minimal 331 B and 255 B](seeds/README.md) | Earlier strict seeds with original source, HEX and checksums |
| [NAS Fusion F1](f1/README.md) | Original binary-record profile used as a regression and benchmark baseline |

On Linux x86-64, run `python3 tests/test_history.py` and
`python3 tests/test_fused.py` to reproduce the archive checks.
The active optional profiles are [F1-C](../fused/compact/README.md)
and [F2-Sparse](../fused/sparse/README.md). Standalone codec experiments
live under [research](../research/nice-codecs/README.md).
