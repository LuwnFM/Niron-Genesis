# Decoder comparison

Complete native ELF size (not RSS or runtime working memory). Stage0
[AMD64 hex0](https://github.com/oriansj/bootstrap-seeds/blob/master/POSIX/AMD64/hex0_AMD64.hex0)
uses filename arguments and a different, more permissive grammar. GNU
[basenc](https://www.gnu.org/software/coreutils/manual/html_node/basenc-invocation.html)
does not implement Genesis comments. Its dynamic libraries are excluded
from the 59,816-byte executable size. No world-record claim.

Initial comparison: five wall-clock runs, random data encoded as dense
uppercase HEX, file I/O, exact output checked, Linux x86-64 Intel Xeon
Platinum 8573C, GNU basenc 9.7.

| Decoder | ELF bytes | 16 KiB | 1 MiB |
|---|---:|---:|---:|
| Stage0 AMD64 | 229 | 16.47 ms | 994.87 ms |
| Minimal (previous) | 255 | 16.45 ms | 1051.13 ms |
| Minimal (current) | 250 | 17.94 ms | 1002.00 ms |
| Fast (previous) | 344 | 0.58 ms | 20.46 ms |
| Fast (current) | 319 | 0.61 ms | 17.52 ms |
| GNU basenc | 59816 | 3.05 ms | 7.67 ms |

Second comparison with SIMD, same environment, separate five-run median
and seed for random data. Formatted input contains spaces between bytes
and a comment every 32 bytes. GNU basenc measured only on dense input.

| Decoder | Dense 16 KiB | Dense 1 MiB | Formatted 16 KiB | Formatted 1 MiB |
|---|---:|---:|---:|---:|
| Minimal 250 | 15.393 ms | 1219.309 ms | 21.518 ms | 1651.470 ms |
| Fast 319 | 0.587 ms | 15.610 ms | 0.647 ms | 20.261 ms |
| SIMD 628 | 0.319 ms | 6.105 ms | 0.688 ms | 25.393 ms |
| GNU basenc | 2.558 ms | 8.497 ms | — | — |

Measurements include process startup and file I/O; cache state and host
load are uncontrolled. Differences between runs are expected. SIMD is
not uniformly faster; Fast remains the general bulk default. Reproduce
using `python tests/benchmark.py`; optionally supply a local Stage0
executable using `--stage0 /path/to/hex0`. No competitor source copied.
