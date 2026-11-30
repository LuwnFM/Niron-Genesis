# NiCE-Fusion U0 (research candidate)

Binary groups replace generated HEX across NAS3 -> NAS2 -> NAS1 in
full composition mode. A private group is FF, count 1..8, then native
bytes. Physical group length 2+n <= 3n, its virtual old text length.
Stage 3/2 maintain exact virtual output counters, stage 1 accounts
for the same raw byte count before converting to the sparse stream.
Original textual token starts FF are normalized to FE only inside
full mode: neither can begin a valid NAS2/NAS1 instruction, label or
HEX token, and the length is unchanged. Generated groups are never
accepted directly from external input. Standalone modes remain text
compatible. Forward references, error precedence and all capacity
limits must be preserved. Not yet a canonical production image.
