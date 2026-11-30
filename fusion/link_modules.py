"""Lay out flat modules and link them with the native NiCE-Fusion L0 tool."""
import argparse
import json
import os
from pathlib import Path
import stat
import struct
import subprocess
import sys
import tempfile
from dataclasses import dataclass

U64_MAX = (1 << 64) - 1
FILE_MAX = (1 << 63) - 1
CHUNK = 64 * 1024
RELOCATION_TYPES = {"abs64": (0, 8), "rel32": (1, 4), "rel8": (2, 1),
                    "arm-b": (3, 4), "arm-bl": (4, 4)}
RELOCATION_TYPES.update({
    f"arm-b.{condition}": (5 + index, 4)
    for index, condition in enumerate("eq ne cs cc mi pl vs vc hi ls ge lt gt le".split())
})


@dataclass
class Module:
    path: Path
    offset: int
    size: int
    symbols: dict
    relocations: list


def unsigned(value, label, maximum=U64_MAX):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError(f"{label} must be an integer in 0..{maximum}")
    return value


def unique_keys(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate JSON key {key!r}")
        fields[key] = value
    return fields


def load_manifest(manifest):
    """Return modules in layout order and the indexed directories L0 needs."""
    spec = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    base = unsigned(spec["base_address"], "base_address")
    budget = unsigned(spec["max_output_bytes"], "max_output_bytes")
    inputs = spec["modules"]
    if not isinstance(inputs, list):
        raise ValueError("modules must be an array")

    modules, symbols, exports = [], [], {}
    end = 0
    for item in inputs:
        path = manifest.parent / item["file"]
        info = path.stat()
        if not stat.S_ISREG(info.st_mode):
            raise ValueError(f"{path}: expected a regular file")
        alignment = unsigned(item.get("align", 1), "align")
        if not alignment or alignment & (alignment - 1):
            raise ValueError(f"{path}: align must be a power of two")
        offset = ((base + end + alignment - 1) & -alignment) - base
        end = offset + info.st_size
        if end > min(budget, FILE_MAX, U64_MAX - base):
            raise ValueError(f"{path}: image exceeds output budget or address range")

        local = {}
        for name, value in item.get("symbols", {}).items():
            if not name:
                raise ValueError(f"{path}: empty symbol name")
            local[name] = len(symbols)
            symbols.append(offset + unsigned(value, f"{path}: {name}", info.st_size))
        names = item.get("exports", [])
        if not isinstance(names, list):
            raise ValueError(f"{path}: exports must be an array")
        for name in names:
            if name not in local:
                raise ValueError(f"{path}: export {name!r} has no local definition")
            if name in exports:
                raise ValueError(f"{path}: duplicate export {name!r}")
            exports[name] = local[name]
        relocations = item.get("relocations", [])
        if not isinstance(relocations, list):
            raise ValueError(f"{path}: relocations must be an array")
        modules.append(Module(path, offset, info.st_size, local, relocations))

    return base, budget, end, modules, symbols, exports


def write_manifest(source, target):
    base, budget, length, modules, symbols, exports = load_manifest(source)
    count = sum(len(module.relocations) for module in modules)
    if 40 + 8 * len(symbols) + 24 * count + length > FILE_MAX:
        raise ValueError("L0 manifest exceeds signed file-offset range")
    target.write(struct.pack("<5Q", budget, base, length, len(symbols), count))
    for offset in symbols:
        target.write(struct.pack("<Q", offset))

    for module in modules:
        entries = []
        for relocation in module.relocations:
            pos = unsigned(relocation["offset"], f"{module.path}: relocation offset", module.size)
            name = relocation["symbol"]
            kind = relocation["kind"]
            if kind not in RELOCATION_TYPES:
                raise ValueError(f"{module.path}: unknown relocation kind {kind!r}")
            code, width = RELOCATION_TYPES[kind]
            symbol = module.symbols.get(name, exports.get(name))
            if symbol is None:
                raise ValueError(f"{module.path}: undefined symbol {name!r}")
            entries.append((pos, symbol, code, width))
        end = 0
        for pos, symbol, code, width in sorted(entries):
            if pos < end or pos + width > module.size:
                raise ValueError(f"{module.path}: overlapping or out-of-bounds relocation at {pos}")
            target.write(struct.pack("<3Q", module.offset + pos, symbol, code))
            end = pos + width

    end = 0
    padding = bytes(CHUNK)
    for module in modules:
        gap = module.offset - end
        while gap:
            amount = min(gap, CHUNK)
            target.write(padding[:amount])
            gap -= amount
        with module.path.open("rb") as data:
            remaining = module.size
            while remaining:
                block = data.read(min(remaining, CHUNK))
                if not block:
                    raise ValueError(f"{module.path}: file shrank during linking")
                target.write(block)
                remaining -= len(block)
            if data.read(1):
                raise ValueError(f"{module.path}: file grew during linking")
        end = module.offset + module.size


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="JSON module manifest")
    parser.add_argument("output", type=Path, help="destination for the linked flat image")
    parser.add_argument("--linker", type=Path, required=True, help="native NiCE-Fusion L0 executable")
    args = parser.parse_args()

    temporary_output = None
    try:
        with tempfile.TemporaryFile() as manifest:
            write_manifest(args.manifest, manifest)
            manifest.seek(0)
            with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as image:
                temporary_output = Path(image.name)
                result = subprocess.run([args.linker.resolve()], stdin=manifest, stdout=image)
                if result.returncode:
                    raise ValueError(f"native L0 linker returned status {result.returncode}")
            os.replace(temporary_output, args.output)
            temporary_output = None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"NiCE-Fusion: {error}", file=sys.stderr)
        return 1
    finally:
        if temporary_output is not None:
            temporary_output.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
