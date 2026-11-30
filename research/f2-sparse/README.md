# NAS F2-Sparse (candidate)

An alternative to F1's interleaved two-byte stream, not a proven
replacement. Raw payload bytes are written from the low end of the
existing buffer, four-byte marker events from the high end. A marker
contains output offset (u16), label ID (u8), existing ASCII marker (u8).
With r raw bytes and s markers the old virtual text cap is 3r+4s<=65536.
Thus r+4s<=65536, and the two streams cannot overlap. Each marker begins
at logical output offset at most 65532 because its own virtual length is
4 and the emitted prefix cannot exceed its virtual length. No offset
wrap. The final logical extent can reach 65536 and is stored in u32.

NAS1 still finishes validation before NAS0 checks. First pass walks
events in source order, copies raw gaps and validates definitions and
alignment, creates placeholders. Second pass walks only events, patches
references in the original order; no raw-byte scan. Preserve all five
public modes and virtual stage caps. Frame +16 B for sparse cursor and
raw cursor; no heap. Output staged until success. Not a stable wire
format, no independent production image yet. Run tests/test_f2_sparse.py.
No size or speed claim until CI comparison passes.
