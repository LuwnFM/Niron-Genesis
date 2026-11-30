"""Build Windows audit source from existing U0 adapter and U1 kernel."""
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
PORT = HERE.parents[1] / "host/windows"
header = (PORT / "pe-header.S.in").read_text()
header = header[:header.index("    call [rip+getcmd]")]
footer = (PORT / "pe-footer.S.in").read_text()
# Compact PE layout: 4 KiB code, 512-byte import data.
header = header.replace("0x2000,0x200,0", "0x1000,0x200,0")
header = header.replace("0x4000,0x200,0", "0x3000,0x200,0")
header = header.replace(".long 0x3000,40", ".long 0x2000,40")
header = header.replace(".long 0x3000+iat", ".long 0x2000+iat")
header = header.replace("0x1000,0x2000,0x200", "0x1000,0x1000,0x200")
header = header.replace("0x3000,0x200,0x2200", "0x2000,0x200,0x1200")
footer = footer.replace("0x3000+", "0x2000+").replace(".org 0x2200", ".org 0x1200").replace(".org 0x2400", ".org 0x1400")
footer = footer.replace("win_read:", "host_read:").replace("win_write:", "host_write:").replace("win_exit:", "host_exit:")
sys.stdout.write(header + (HERE / "kernel.S.inc").read_text() + footer)
