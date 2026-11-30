"""Equal-output file-I/O assembler benchmark; optional Stage0 is external."""
import argparse
from pathlib import Path
import statistics
import struct
import subprocess as sp
import tempfile
import time
from test_g1c import ROOT, materialize

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--stage0-hex1",type=Path)
    parser.add_argument("--repeats",type=int,default=7)
    args=parser.parse_args()
    if args.repeats<1:
        parser.error("repeats must be positive")
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        tools={}
        for profile in ("genesis","optimized"):
            tools[profile]=[materialize(folder/f"{profile}-{i}",bytes.fromhex(
                (ROOT/profile/d/"x86_64-linux.hex").read_text()))
                for i,d in enumerate(("assembler","nas1","nas2","nas3"))]
        for n in (1024,8192):
            expected=b"".join(b"\xe9"+struct.pack("<i",-5*(i+1)) for i in range(n))
            src=folder/"niron.in"
            stage=folder/"stage.in"
            gnu=folder/"gnu.S"
            out=folder/"out"
            src.write_bytes(b"@00\n"+b"e9 %00\n"*n)
            stage.write_bytes(b":A\n"+b"e9 %A\n"*n)
            gnu.write_text(".text\nstart:\n"+"{disp32} jmp start\n"*n)
            names=list(tools)+(["stage0"] if args.stage0_hex1 else [])+["gnu"]
            for name in names:
                times=[]
                for _ in range(args.repeats):
                    start=time.perf_counter()
                    if name=="gnu":
                        sp.run(["as","--64","-o",str(folder/"gnu.o"),str(gnu)],check=True,capture_output=True,timeout=30)
                        sp.run(["objcopy","-O","binary","-j",".text",str(folder/"gnu.o"),str(out)],check=True,capture_output=True,timeout=30)
                    elif name=="stage0":
                        sp.run([str(args.stage0_hex1.resolve()),str(stage),str(out)],check=True,capture_output=True,timeout=30)
                    else:
                        with src.open("rb") as f,out.open("wb") as o:
                            sp.run([str(tools[name][0])],stdin=f,stdout=o,check=True,timeout=30)
                    times.append((time.perf_counter()-start)*1000)
                    assert out.read_bytes()==expected
                print("rel32",n,name,round(statistics.median(times),4),"ms",flush=True)
        for n in (128,1024):
            src=(b":start\n"+b"x64.movi:r0,000000000000002a x64.st:r0,r4,00000000 x64.add:r0,r1\n"*n+b"ret")
            # NAS stages have a 64 KiB source cap; benchmark must fit every stage.
            if len(src)>65536:
                continue
            expected=(bytes.fromhex("48b82a00000000000000 4889842400000000 4801c8")*n+b"\xc3")
            for name,chain in tools.items():
                times=[]
                for _ in range(args.repeats):
                    data=src
                    start=time.perf_counter()
                    for path in reversed(chain):
                        data=sp.run([str(path)],input=data,capture_output=True,check=True,timeout=30).stdout
                    times.append((time.perf_counter()-start)*1000)
                    assert data==expected
                print("full NAS chain",n,name,round(statistics.median(times),4),"ms",flush=True)

if __name__=="__main__":
    main()
