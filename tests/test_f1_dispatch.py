"""F1-C direct record loads, LODSW and sign-bit experiment."""
import random
import statistics
import subprocess as sp
import tempfile
import time
from pathlib import Path
from test_g1c import ROOT, materialize

def run(tool, data, mode="a"):
    p=sp.run([str(tool),mode],input=data,capture_output=True,timeout=10)
    return p.returncode,p.stdout

def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        paths={"base":materialize(folder/"base",bytes.fromhex(
            (ROOT/"fused/compact/x86_64-linux.hex").read_text()))}
        for name in ("direct","string","sign"):
            src=ROOT/"research/f1-dispatch"/(name+".S")
            sp.run(["as","--64","-o",str(folder/"audit.o"),str(src)],check=True)
            assert not sp.check_output(["nm","-u",str(folder/"audit.o")],text=True).strip()
            sp.run(["objcopy","-O","binary","-j",".text",str(folder/"audit.o"),str(folder/"audit")],check=True)
            image=(folder/"audit").read_bytes()
            paths[name]=materialize(folder/name,image)
            print("DISPATCH_SIZE",name,len(image),flush=True)
        rng=random.Random(826)
        cases=0
        def compare(data):
            nonlocal cases
            for mode in ("0","1","2","3","a"):
                expected=run(paths["base"],data,mode)
                for name in ("direct","string","sign"):
                    assert run(paths[name],data,mode)==expected,(name,mode,data[:80])
            cases+=1
        for data in (b"",b" "*65536,b" "*65537,b"00 "*21845,b"00 "*21846,
                     b"ret "*16384,b"ret "*16385,b":a :a",b"jmp:missing",
                     b":a jmp8:a",b"00 :a a64.b:a",b":a 00 a64.b:a",
                     b"00#comment\nret",b"a64.b.eq:end a64.nop :end"):
            compare(data)
        for data in (b" ".join(f"{i:02x}".encode() for i in range(256)),
                     b" ".join(f":L{i}".encode() for i in range(256))+
                     b" "+b" ".join(f"&L{i}".encode() for i in range(256)),
                     b":a "+b" ".join(b"a64.b."+x+b":a" for x in
                         b"eq ne hs lo mi pl vs vc hi ls ge lt gt le".split()),
                     b"00 "*127+b":a !a",b":a "+b"00 "*127+b"!a"):
            compare(data)
        for path in (ROOT/"examples").glob("*.nas*"):
            compare(path.read_bytes())
        for _ in range(400):
            data=b" ".join(rng.choices([b"00",b"FF",b"ret",b"nop",b":a",b"jmp:a",
                  b"x64.movi:r15,000000000000002a",b"x64.add:r0,r1",
                  b"a64.addi:x0,x1,001",b"x64.ld:r0,r4,00000000",b"a64.ld:x0,sp,0008"],k=rng.randrange(50)))
            compare(data)
            if data:
                p=rng.randrange(len(data))
                compare(data[:p]+bytes([rng.randrange(256)])+data[p+1:])
        for b in range(256):
            compare(b"00 "+bytes([b])+b"0")
        for path in paths.values():
            for mode in ("0","1","2","3","a"):
                with open("/dev/full","wb") as full:
                    assert sp.run([str(path),mode],input=b"00",stdout=full,timeout=10).returncode==1
        print("DISPATCH_CASES",cases,flush=True)
        for name,data in {
            "raw":b"00 "*21845,
            "mnemonic":b"ret "*16384,
            "mixed":b"x64.movi:r0,000000000000002a x64.st:r0,r4,00000000 x64.add:r0,r1\n"*512+b"ret",
            "jumps":b":a "+b"jmp:a "*8192,
            "arm":b":a "+b"00 00 00 00 a64.b:a "*1500,
        }.items():
            expected=run(paths["base"],data)
            assert expected[0]==0
            samples={p:[] for p in paths}
            for _ in range(31):
                order=list(paths)
                rng.shuffle(order)
                for p in order:
                    t=time.perf_counter_ns()
                    assert run(paths[p],data)==expected
                    samples[p].append((time.perf_counter_ns()-t)/1e6)
            for p,v in samples.items():
                print("DISPATCH_BENCH",name,p,round(statistics.median(v),5),flush=True)
        # Compare original native ISA oracles on the chosen record path's
        # unchanged stage interfaces, including all register encodings.
        import test_g1c,test_g1d_memory
        def adapter(mode):
            def checked(path,data):
                status,result=run(path,data,mode)
                assert status==0
                return result
            return checked
        test_g1c.execute=adapter("2")
        test_g1d_memory.execute=adapter("3")
        for path in paths.values():
            for arch in ("x64","a64"):
                test_g1c.verify_encodings(path,folder,arch)
                test_g1d_memory.verify_encodings(path,folder,arch)

if __name__=="__main__":
    main()
