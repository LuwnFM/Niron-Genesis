"""Unified NAS composition and stage-wise exact comparison."""
from pathlib import Path
import random
import subprocess as sp
import tempfile
import statistics
import time
from test_g1c import ROOT, materialize

def run(path, data, mode=None):
    p=sp.run([str(path)]+([mode] if mode is not None else []),input=data,capture_output=True,timeout=15)
    return p.returncode,p.stdout

def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        src=ROOT/"unified/x86_64-linux"
        sp.run(["as","--64","-o",str(folder/"audit.o"),str(src.with_suffix(".S"))],check=True)
        sp.run(["objcopy","-O","binary","-j",".text",str(folder/"audit.o"),str(folder/"audit")],check=True)
        assert not sp.check_output(["nm","-u",str(folder/"audit.o")],text=True).strip()
        binary=(folder/"audit").read_bytes()
        import re
        symbols=sp.check_output(["nm","-n",str(folder/"audit.o")],text=True)
        cutoff=int(next(l.split()[0] for l in symbols.splitlines() if l.endswith(" n1_table")),16)
        disasm=sp.check_output(["objdump","-d","-Mintel","--insn-width=16","--start-address=120",str(folder/"audit.o")],text=True)
        fixes=[]
        for line in disasm.splitlines():
            m=re.match(r"\s*([0-9a-f]+):\s+((?:[0-9a-f]{2} )+)\s*(.*)",line)
            if not m:
                continue
            a=int(m[1],16)
            if a>=cutoff:
                break
            raw=bytes.fromhex(m[2])
            op=m[3]
            target=re.search(r"\b([0-9a-f]+) <[^>]+>",op)
            if target and (re.match(r"(j\w+|call)\s",op) or "rip+" in op):
                dest=int(target[1],16)
                w=1 if len(raw)==2 else 4
                p=a+len(raw)-w
                assert int.from_bytes(binary[p:p+w],"little",signed=True)==dest-p-w
                fixes.append(f"{p:x}:{w}:{dest:x}")
        print("UNIFIED_FIXUPS"," ".join(fixes),flush=True)
        print("UNIFIED_HEX",binary.hex(),flush=True)
        print("UNIFIED_SIZE",len(binary),flush=True)
        # Native candidate is audited here; committed canonical image is required in final CI.
        if src.with_suffix(".hex").exists():
            assert bytes.fromhex(src.with_suffix(".hex").read_text())==binary
        tool=materialize(folder/"unified",binary)
        stages=[materialize(folder/f"nas{i}",bytes.fromhex(
            (ROOT/"optimized"/d/"x86_64-linux.hex").read_text()))
            for i,d in enumerate(("assembler","nas1","nas2","nas3"))]
        def compose(data):
            for path in stages[::-1]:
                status,data=run(path,data)
                if status:
                    return status,b""
            return 0,data
        cases=0
        def compare(data):
            nonlocal cases
            for i,path in enumerate(stages):
                assert run(tool,data,str(i))==run(path,data),(i,data[:80])
            assert run(tool,data,"a")==compose(data),("composition",data[:80])
            cases+=1
        for data in (b"",b" "*65536,b" "*65537,b"@00 "+b"%00"*16384,
                     b"@00 "+b"%00"*16385,b":a jmp:a",b":a :a",b"jmp:missing",
                     b"x64.ld:r0,r4,00000000 "*2731,b"a64.ret "*5462,
                     b"# comment\n",b"00#comment\nret",b"a64.b.eq:end a64.nop :end"):
            compare(data)
        for path in (ROOT/"examples").glob("*.nas*"):
            compare(path.read_bytes())
        rng=random.Random(826)
        for _ in range(500):
            data=b" ".join(rng.choices([b"00",b"FF",b"ret",b"nop",b":a",b"jmp:a",
                  b"x64.movi:r15,000000000000002a",b"x64.add:r0,r1",
                  b"a64.addi:x0,x1,001",b"x64.ld:r0,r4,00000000",b"a64.ld:x0,sp,0008"],k=rng.randrange(50)))
            compare(data)
            if data:
                p=rng.randrange(len(data))
                compare(data[:p]+bytes([rng.randrange(256)])+data[p+1:])
        for b in range(256):
            compare(b"00 "+bytes([b])+b"0")
        for mode in ("0","1","2","3","a"):
            with open("/dev/full","wb") as full:
                assert sp.run([str(tool),mode],input=b"00",stdout=full,timeout=15).returncode==1
        for n in (128,512):
            data=b"x64.movi:r0,000000000000002a x64.st:r0,r4,00000000 x64.add:r0,r1\n"*n+b"ret"
            expected=compose(data)
            for name,fn in (("chain",compose),("unified",lambda d:run(tool,d,"a"))):
                times=[]
                for _ in range(7):
                    start=time.perf_counter()
                    assert fn(data)==expected
                    times.append((time.perf_counter()-start)*1000)
                print("UNIFIED_BENCH",n,name,round(statistics.median(times),4),flush=True)
        print("UNIFIED_CASES",cases,flush=True)

if __name__=="__main__":
    main()
