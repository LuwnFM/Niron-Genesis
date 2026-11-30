"""NCE candidates: independent finite model and native exact differential tests."""
from itertools import product
from pathlib import Path
import random
import re
import statistics
import subprocess as sp
import tempfile
import time
from test_g1c import ROOT, materialize

TAGS=bytes([0])+b"@!%&^~GHIJKLMNOPQRST"
CAP=21845

def run(path,data,mode="a"):
    p=sp.run([str(path),mode],input=data,capture_output=True,timeout=15)
    return p.returncode,p.stdout

def prove():
    assert len(set(TAGS))==21
    assert (len(TAGS)*256-1).bit_length()==13
    # Plane coding is an injective split of the dense rank.
    for rank in range(21):
        for value in range(256):
            for phase in range(8):
                # independently calculate the bytes, including bit crossings
                bits=bytearray(3)
                for k in range(5):
                    q=phase+k
                    bits[q//8]|=((rank>>k)&1)<<(q%8)
                got=(int.from_bytes(bits,"little")>>phase)&31
                assert (got,value)==(rank,value)
    for count in range(CAP+1):
        assert count+(5*count+7)//8 <=35499
        if count:
            assert (5*(count-1))//8+2 <=13656
    # Headers: length 1..9, expansion 0..4. Dense pair width 6 bits;
    # nibble layout is byte-aligned for cheap decoding.
    for k,e in product(range(1,10),range(5)):
        v=k|(e<<4)
        assert v&15==k and v>>4==e
    # Prefix-code proof over the whole 5376-symbol alphabet.
    codes={bytes([v]) if v!=254 else b"\xfe\xfe" for v in range(256)}
    codes.update(bytes([254,tag,v]) for tag in TAGS[1:] for v in range(256))
    assert len(codes)==5376
    for code in codes:
        assert all(code[:i] not in codes for i in range(1,len(code)))
    # Static templates cannot use the unescaped sentinel.
    src=(ROOT/"research/nce/escape/x86_64-linux.S").read_text()
    table=src.split("n1_table:\n",1)[1].split(".macro op",1)[0]
    assert len(re.findall(r"0x[0-9a-f]{2}",table))==44
    assert "0xfe" not in table
    print("NCE proof: 43008 rank/value/phase cases, prefix-free escape, exact bounds",flush=True)

def build(folder,profile):
    src=ROOT/"research/nce"/profile/"x86_64-linux"
    obj=folder/(profile+".o")
    binpath=folder/(profile+".bin")
    sp.run(["as","--64","-o",str(obj),str(src.with_suffix(".S"))],check=True)
    sp.run(["objcopy","-O","binary","-j",".text",str(obj),str(binpath)],check=True)
    assert not sp.check_output(["nm","-u",str(obj)],text=True).strip()
    binary=binpath.read_bytes()
    if src.with_suffix(".hex").exists():
        assert bytes.fromhex(src.with_suffix(".hex").read_text())==binary
    else:
        symbols=sp.check_output(["nm","-n",str(obj)],text=True)
        cutoff=int(next(l.split()[0] for l in symbols.splitlines() if l.endswith(" n1_table")),16)
        disasm=sp.check_output(["objdump","-d","-Mintel","--insn-width=16","--start-address=120",str(obj)],text=True)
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
        print("NCE_HEX",profile,binary.hex(),flush=True)
        print("NCE_FIXUPS",profile," ".join(fixes),flush=True)
    print("NCE_SIZE",profile,len(binary),flush=True)
    tool=materialize(folder/profile,binary)
    if src.with_suffix(".nas0").exists():
        for _ in range(3):
            assert run(tool,src.with_suffix(".nas0").read_bytes(),"0")== (0,binary)
    return tool

def main():
    prove()
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        f1=materialize(folder/"f1",bytes.fromhex((ROOT/"fused/x86_64-linux.hex").read_text()))
        tools={p:build(folder,p) for p in ("headers","planes","escape")}
        cases=0
        def compare(data):
            nonlocal cases
            for mode in ("0","1","2","3","a"):
                expected=run(f1,data,mode)
                for name,tool in tools.items():
                    actual=run(tool,data,mode)
                    assert actual==expected,(name,mode,data[:100],actual[0],expected[0],actual[1][:32],expected[1][:32])
            cases+=1

        for data in (b"",b" "*65536,b" "*65537,b"00 "*21845,b"00 "*21846,
                     b"ret "*16384,b"ret "*16385,b"fe "*21845,b"FE "*21846,b"00 fe ff FE 01 :a jmp:a",b":a !a fe :b &b %a",b":a :a",b"jmp:missing",
                     b":a jmp8:a",b"00 :a a64.b:a",b":a 00 a64.b:a",
                     b"00#comment\nret",b"a64.b.eq:end a64.nop :end",
                     b":a "+b"00 "*42+b"!a",b":a "+b"00 "*43+b"!a"):
            compare(data)
        # 256 ids, all 20 marker classes, all eight bit phases.
        defs=b" ".join(b":L%d"%j for j in range(256))+b" "
        for phase in range(8):
            # A zero-byte definition changes the tag phase without changing
            # instruction alignment, so use varying count of preceding refs.
            for j in (0,1,63,127,128,255):
                name=b"L%d"%j
                tail=b" ".join([b"&"+name,b"%"+name,
                     b"a64.b:"+name,b"a64.bl:"+name]+
                     [b"a64.b."+c+b":"+name for c in b"eq ne hs lo mi pl vs vc hi ls ge lt gt le".split()])
                compare(defs+b"&L0 "*phase+tail)
                # valid signed rel8 with label at the current position
                compare(b"00 "*phase+b":a !a")
        for path in (ROOT/"examples").glob("*.nas*"):
            compare(path.read_bytes())
        rng=random.Random(826)
        for _ in range(250):
            data=b" ".join(rng.choices([b"00",b"FF",b"ret",b"nop",b":a",b"jmp:a",
                  b"x64.movi:r15,000000000000002a",b"x64.add:r0,r1",
                  b"a64.addi:x0,x1,001",b"x64.ld:r0,r4,00000000",b"a64.ld:x0,sp,0008"],k=rng.randrange(50)))
            compare(data)
            if data:
                p=rng.randrange(len(data))
                compare(data[:p]+bytes([rng.randrange(256)])+data[p+1:])
        for b in range(256):
            compare(b"00 "+bytes([b])+b"0")
        # Run existing independent ISA oracles on the transformed kernels.
        import test_g1c, test_g1d_memory
        def adapter(mode):
            def checked(path,data):
                status,result=run(path,data,mode)
                assert status==0
                return result
            return checked
        test_g1c.execute=adapter("2")
        test_g1d_memory.execute=adapter("3")
        for tool in tools.values():
            for arch in ("x64","a64"):
                test_g1c.verify_encodings(tool,folder,arch)
                test_g1d_memory.verify_encodings(tool,folder,arch)
            for mode in ("0","1","2","3","a"):
                with open("/dev/full","wb") as full:
                    assert sp.run([str(tool),mode],input=b"00",stdout=full,timeout=15).returncode==1
        print("NCE_CASES",cases,flush=True)
        workloads={
            "raw":b"00 "*21845,
            "mnemonic":b"ret "*16384,
            "sentinel":b"fe "*21845,
            "mixed":b"x64.movi:r0,000000000000002a x64.st:r0,r4,00000000 x64.add:r0,r1\n"*512+b"ret",
            "relocations":b":a "+b"jmp:a "*8192,
            "mixed_reloc":b":a "+b"00 00 00 00 a64.b:a "*1500,
        }
        for name,data in workloads.items():
            expected=run(f1,data)
            assert expected[0]==0,(name,expected[0])
            times={p:[] for p in ("f1",*tools)}
            paths={"f1":f1,**tools}
            for i in range(21):
                order=list(paths)
                rng.shuffle(order)
                for p in order:
                    t=time.perf_counter_ns()
                    assert run(paths[p],data)==expected
                    times[p].append((time.perf_counter_ns()-t)/1e6)
            for p,values in times.items():
                print("NCE_BENCH",name,p,round(statistics.median(values),5),flush=True)

if __name__=="__main__":
    main()
