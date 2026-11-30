# NiCE-Fusion

Successor direction to F2-Sparse, formerly planned as F3.

- [U0](direct/README.md): 3913 B NAS profile; passes generated machine
  bytes through both upper stages without converting them into HEX.
- [Link L0](link/README.md): 937 B streaming prelaid relocation layer,
  fixed 4224-byte frame, no fixed 64 KiB / 256-symbol cap.

U0 retains the original NAS limits and public modes. L0 requires a
seekable immutable prelaid image. Full direct lowering, unit production,
object linking and debug maps remain future work.
See [roadmap](../docs/SCALING.md).
