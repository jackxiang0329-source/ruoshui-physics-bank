#!/usr/bin/env python3
"""Check source-order preservation of translated bibliography and paired indexes.

Counts and labels are grounded in the supplied 283-page English PDF:
p280 has 13 bibliography entries, p281 is blank, pp282-283 contain the
original alphabetical index. This protects against accidental omissions,
divergent bilingual labels and malformed print-page targets. It is not a
word-for-word proof or a final reference-verification certificate.
"""
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BIB=(ROOT/"backmatter/further-reading.tex").read_text(encoding="utf-8")
PRINTED=(ROOT/"backmatter/index-original-pages.tex").read_text(encoding="utf-8")
CHINESE=(ROOT/"backmatter/index-chinese-pages.tex").read_text(encoding="utf-8")

ROW=re.compile(r"^\\(idx|subidx)\{(.+?)\}\{(.*?)\}$", re.M)
PAGE=re.compile(r"\\idxpage\{([0-9]{1,2}\.[0-9]{1,2})\}")

def index_rows(src):
    return [match.groups() for match in ROW.finditer(src)]

def main():
    books=[line for line in BIB.splitlines() if line.lstrip().startswith(r"\item ")]
    if len(books)!=13:
        raise AssertionError(f"Original p280 lists 13 titles, got {len(books)}")
    anchors=("Ahlfors, L.","Beck, M.","Churchill, R.","Dyer, R.",
             "Howie, J.","McCluskey, A.","Needham, T.","Norton, R.",
             "Priestley, H.","Rudin, W.","Stein, E.","Stewart, I.",
             "Yue Kuen Kwok.")
    for n,(line,anchor) in enumerate(zip(books,anchors),1):
        if anchor not in line:
            raise AssertionError(f"Bibliography entry {n} title/author order changed")

    if "原著 PDF 第280页将作者误印为 Rudin, R." not in BIB:
        raise AssertionError("Original source bibliography correction note missing")
    a=index_rows(PRINTED)
    b=index_rows(CHINESE)
    if len(a)!=153 or len(b)!=153:
        raise AssertionError(f"Index should have 153 original items/subitems, got {len(a)}, {len(b)}")
    for pos,(x,y) in enumerate(zip(a,b),1):
        if x[:2]!=y[:2]:
            raise AssertionError(f"Original and Chinese index row {pos} differ: {x[:2]} vs {y[:2]}")
        name, label, original_page=x
        if original_page:
            vals=[int(part.strip()) for part in original_page.split(",")]
            if any(v<1 or v>270 for v in vals):
                raise AssertionError(f"Out-of-range original printed page: {label} {original_page}")
            if not PAGE.search(y[2]):
                raise AssertionError(f"Chinese navigation lacks a chapter-section target: {label}")
        else:
            if name!="idx" or y[2]:
                raise AssertionError(f"Group headings must have no page refs: {label}")
    for key in ("反三角不等式（inverse triangle inequality）",
                "反三角不等式（reverse triangle inequality）"):
        if sum(label==key for _,label,_ in a)!=1:
            raise AssertionError(f"Original English index term lost or duplicated: {key}")
    # High-risk original page numbers checked directly from scanned index.
    checks={("魏尔斯特拉斯 $M$ 判别法","259"),
            ("域公理","253"),("洛必达法则","254"),
            ("光滑路径","117"),("正则函数的零点","169"),
            ("柯西留数定理","192")}
    entries={(name,page) for _,name,page in a}
    if not checks.issubset(entries):
        raise AssertionError("Original-print index anchors diverged from source pp282-283")
    # A page link can be well-formed yet point at a section that does not
    # exist. The book labels each numbered \section automatically in main.tex,
    # so reconstruct the printed order across *all* included chapter files.
    main_tex=(ROOT/"main.tex").read_text(encoding="utf-8")
    chapter_inputs=re.findall(r"\\input\{chapters/([^}]+)\}", main_tex)
    chapter_num=0
    section_num=0
    existing=set()
    for tag in chapter_inputs:
        path=ROOT/"chapters"/(tag+".tex")
        src=path.read_text(encoding="utf-8")
        # Drop full-line TeX comments but retain the order of commands.
        src="\n".join(line for line in src.splitlines()
                      if not line.lstrip().startswith("%"))
        for marker in re.finditer(r"\\(chapter|section)\{", src):
            if marker.group(1)=="chapter":
                chapter_num+=1
                section_num=0
            else:
                if chapter_num==0:
                    raise AssertionError(f"Section before first chapter: {tag}")
                section_num+=1
                key=f"{chapter_num}.{section_num}"
                if key in existing:
                    raise AssertionError(f"Repeated section target {key}")
                existing.add(key)
    if chapter_num!=11 or len(chapter_inputs)!=52:
        raise AssertionError(
            f"Book structure changed: {chapter_num} chapters, "
            f"{len(chapter_inputs)} source files")
    linked=set(PAGE.findall(CHINESE))
    dangling=linked-existing
    if dangling:
        raise AssertionError(
            "Chinese topic index links to nonexistent sections: "
            +", ".join(sorted(dangling)))
    if len(existing)!=60:
        raise AssertionError(
            f"Unexpected number of numbered sections: {len(existing)}")
    print(f"PASS {len(PAGE.findall(CHINESE))} index citations resolve to actual chapter-section labels "
          f"(distinct targets: {len(linked)}/{len(existing)})")
    print("PASS backmatter: 13 bibliographic entries, 153 paired index entries")
    print("PASS original printed-page anchors, distinct inverse/reverse inequality")
    print("LIMIT: final bibliography line-by-line human proofing and live PDF links unverified")

if __name__=="__main__":
    main()
