"""Integration tests from separate NAS modules to a relocated flat image."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from test_fusion_link import oracle
from test_g1c import ROOT, materialize


def main():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)

        def tool(path):
            return materialize(folder / path.split("/")[0], bytes.fromhex((ROOT / path).read_text()))

        linker = tool("fusion/link/x86_64-linux.hex")
        nas = tool("unified/x86_64-linux.hex")
        caller = subprocess.check_output([nas, "0"], input=b"e8 00 00 00 00 c3\n")
        callee = subprocess.check_output([nas, "0"], input=b"b8 2a 00 00 00 c3\n")
        data = bytes(16)
        (folder / "caller.bin").write_bytes(caller)
        (folder / "callee.bin").write_bytes(callee)
        (folder / "table.bin").write_bytes(data)
        base, alignment = 0x400000, 131072
        modules = [
            {"file": "caller.bin",
             "relocations": [{"offset": 1, "kind": "rel32", "symbol": "answer"}]},
            {"file": "callee.bin", "align": alignment,
             "symbols": {"answer": 0, **{f"label{i}": 1 for i in range(512)}},
             "exports": ["answer"]},
            {"file": "table.bin", "align": 8, "symbols": {"answer": 8},
             "relocations": [{"offset": 8, "kind": "abs64", "symbol": "answer"},
                             {"offset": 0, "kind": "abs64", "symbol": "answer"}]},
        ]
        spec = {"base_address": base, "max_output_bytes": alignment + 24,
                "modules": modules}
        manifest, output = folder / "modules.json", folder / "image.bin"
        command = [sys.executable, ROOT / "fusion/link_modules.py", manifest,
                   output, "--linker", linker]

        def run(expected_error=None):
            manifest.write_text(json.dumps(spec), encoding="utf-8")
            process = subprocess.run(command, capture_output=True, timeout=15)
            if expected_error is None:
                assert process.returncode == 0, process.stderr
            else:
                assert process.returncode == 1 and expected_error in process.stderr, process
                assert output.read_bytes() == b"previous image"

        run()
        payload = caller.ljust(alignment, b"\0") + callee.ljust(8, b"\0") + data
        image = oracle(payload, [alignment, alignment + 16],
                       [(1, 0, 1), (alignment + 8, 1, 0), (alignment + 16, 1, 0)], base)
        assert output.read_bytes() == image
        # Run the linked x86-64 call via a minimal Linux ELF fixture.
        stub = bytes.fromhex("e809000000 89c7 b83c000000 0f05")
        header = struct.pack("<16sHHIQQQIHHHHHH", b"\x7fELF\x02\x01\x01" + bytes(9),
                             2, 62, 1, base + 120, 64, 0, 0, 64, 56, 1, 0, 0, 0)
        length = 120 + len(stub) + len(image)
        segment = struct.pack("<II6Q", 1, 5, 0, base, base, length, length, 4096)
        program = materialize(folder / "program", header + segment + stub + image)
        assert subprocess.run([program], timeout=15).returncode == 42

        output.write_bytes(b"previous image")
        first = modules[0]["relocations"][0]
        first["symbol"] = "missing"
        run(b"undefined symbol")
        first["symbol"] = "answer"
        first["kind"] = "rel8"
        run(b"native L0 linker returned status 2")
        first["kind"] = "rel32"
        first["offset"] = len(caller) - 3
        run(b"out-of-bounds relocation")
        first["offset"] = 1
        modules[2]["exports"] = ["answer"]
        run(b"duplicate export")
        del modules[2]["exports"]
        modules[1]["align"] = 3
        run(b"power of two")
        modules[1]["align"] = alignment
        spec["max_output_bytes"] -= 1
        run(b"exceeds output budget")
        spec.update(base_address=3, max_output_bytes=16,
                    modules=[{"file": "callee.bin", "align": 8}])
        run()
        assert output.read_bytes() == bytes(5) + callee
        print("NiCE-Fusion L1: separate NAS modules, executable cross-module call, "
              "name resolution, alignment, and failure atomicity passed")


if __name__ == "__main__":
    main()
