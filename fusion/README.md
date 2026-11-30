# NiCE-Fusion L1 — flat module driver

The Python 3 driver runs on a host that can execute the native Linux
x86-64 [L0 relocator](link/README.md). Each module is a flat binary
produced independently, for example with NAS. Its JSON metadata gives
symbol offsets and placeholder locations. The driver lays out modules
in input order, writes a seekable L0 manifest and atomically replaces
the output path after L0 succeeds.

## Example

In a checkout, materialize the L0 and Unified NAS tools and assemble two
separate x86-64 modules.

```sh
python3 -c "from pathlib import Path as P; [(P(out).write_bytes(bytes.fromhex(P(src).read_text())), P(out).chmod(0o755)) for out, src in [('nice-link', 'fusion/link/x86_64-linux.hex'), ('nas', 'unified/x86_64-linux.hex')]]"
printf 'e8 00 00 00 00 c3\n' | ./nas 0 > caller.bin
printf 'b8 2a 00 00 00 c3\n' | ./nas 0 > callee.bin
```

Save the following as `modules.json`.

```json
{
  "base_address": 4194304,
  "max_output_bytes": 131080,
  "modules": [
    {
      "file": "caller.bin",
      "relocations": [{"offset": 1, "kind": "rel32", "symbol": "answer"}]
    },
    {
      "file": "callee.bin",
      "align": 131072,
      "symbols": {"answer": 0},
      "exports": ["answer"]
    }
  ]
}
```

```sh
python3 fusion/link_modules.py modules.json linked.bin --linker ./nice-link
wc -c < linked.bin
# 131078
```

Paths are relative to the manifest directory unless absolute. Alignment
defaults to 1, applies to the loaded address and uses zero padding.
Symbols and relocations use module-relative offsets. A relocation looks
up its own module first, then all exports. Each export names a local
definition and is unique across modules. Entries may appear in any order
within a module. Patches must fit within that module and cannot overlap.
Supported kinds are `abs64`, `rel32`, `rel8`, `arm-b`, `arm-bl` and
`arm-b.eq` through `arm-b.le` (AArch64 conditions 0–13).

Module inputs must remain stable during the build. Code is copied in
bounded chunks. JSON metadata and the global name directory use host
memory proportional to their size. Temporary disk holds the L0 manifest
and the output during linking. `max_output_bytes` covers image bytes,
including padding. The output is a flat image. Sections, platform
object formats, debug maps and automatic extraction of symbol metadata
from NAS are described in the [roadmap](../docs/SCALING.md).
