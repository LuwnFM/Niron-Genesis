# NiCE variants · Варианты NiCE

NiCE (Niron Cardinality Encoding) uses the number of legal states and
their context to choose exact representations. With 21 categories and
256 payload values, a fixed-width record needs at least 13 bits.
When context proves that a record is a raw byte, eight bits suffice.
[Derivation and NAS measurements](NICE.md).

| Format or profile | Representation · Представление | Measured result or status · Замер или статус |
|---|---|---|
| F1-16 | Byte payload and byte tag · Байт данных и байт тега | 43,690 B for 21,845 records. Original F1 executable, 3659 B |
| NiCE-8 | Raw payload only, valid for zero markers · Только данные при отсутствии меток | 21,845 B for 21,845 raw records, excluding frame |
| F1-C | F1-16 records, packed mnemonic lengths and fast raw parsing · Упакованные длины и быстрый разбор байтов | 3636 B executable. The relocation record is still 16 bits |
| NiCE-13 | Separate 8-bit payload and 5-bit category planes · Две плоскости | 35,499 B ideal densely packed size for 21,845 records. The tested 3806 B executable retains its original reserved stack size |
| NiCE-E | Escape raw FE and marker records · Экранирование FE и меток | 3642 B experimental executable. Space depends on both marker density and literal FE frequency |
| NiCE-P | 9-bit raw, 14-bit marker prefix · Префиксы 9/14 бит | 26,626 B at 3,280 markers, 38,229 B with all markers |
| NiCE-M8 | One mask byte per up to eight payloads, one rank byte per marker · Маска и отдельные ранги | 27,856 B at 3,280 markers, 46,421 B with all markers |
| NiCE-B5/64 | Five byte payloads and five base-21 ranks, padded to eight bytes · Пятёрки рангов по основанию 21 | 34,952 B at either density. Native decoder uses repeated division by 21 |
| F2-Sparse | Raw bytes and offset-indexed fixups · Сырые байты и события по смещениям | 3842 B executable, +206 B over F1-C. Modest gains on measured raw/mixed inputs, slower on dense jumps |
| NiCE-Fusion | Local assembly plus global flat-image layout and checked relocations · Локальная сборка и глобальная компоновка | L0 native relocator, 937 B. L1 adds a hosted module driver. See the [scaling roadmap](SCALING.md) |

For P, M8 and B5/64 the data figures come from the same 21,845-record
benchmark and exclude framing. Executable sizes and encoded payload sizes
measure different things. See [codec sizes and timings](NICE_BLOCKS.md),
[F1 dispatch variants](F1_DISPATCH.md) and [F2-Sparse](../fused/sparse/README.md).

## NiCE-Adaptive

| Stage | What it adds · Что добавляет | Linux x86-64 ELF |
|---|---|---:|
| [A0](../adaptive/README.md) | Chooses among NiCE-8, F1-16, NiCE-P, NiCE-M8 and NiCE-B5/64 under a frame budget. Size-first or caller-estimated cost-first · Выбор формата по размеру или оценке стоимости | 1026 B encoder |
| [A1](../adaptive/decode/README.md) | Validates lengths, ranks and canonical tails · Строго декодирует кадры A0 | 808 B decoder |
| [A2](../adaptive/blocks/README.md) | Chooses among global A0 and fixed 256-record blocks by full framed size · Выбирает общий кадр или блоки по полному размеру | 1199 B encoder / 878 B decoder |

A2 reduced the clustered 21,845-record workload from 31,358 B to 28,711 B
(8.44%). On the uniform workload it retained the global frame.
[Selection rule, measurements and follow-up](NICE_ADAPTIVE.md).
