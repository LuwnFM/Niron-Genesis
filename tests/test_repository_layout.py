"""Audit relative Markdown links and naming."""
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
def main():
    for path in ROOT.rglob("*.md"):
        if ".git" in path.parts:
            continue
        text=path.read_text(encoding="utf-8")
        for target in re.findall(r"\]\(([^)]+)\)",text):
            if target.startswith(("http:","https:","#","mailto:")):
                continue
            local=target.split("#",1)[0]
            assert not local or (path.parent/local).exists(),(path.relative_to(ROOT),target)
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        assert not re.search(r"(^|[_.-])nce([_.-]|$)",path.name,re.I),path.relative_to(ROOT)
        if path.suffix in (".md",".S",".nas0",".nas1",".nas2",".nas3",".py",".yml"):
            if path.name=="test_repository_layout.py":
                continue
            assert not re.search(r"\bNCE\b",path.read_text(encoding="utf-8")),path.relative_to(ROOT)
    print("Repository layout: links and NiCE naming passed")

if __name__=="__main__":
    main()
