#!/usr/bin/env python3
"""Whole-PDF print-safety preflight (geometry/fonts/text), not mathematical review."""
from pathlib import Path
import argparse
import re
import subprocess
import sys

def output(*args):
    p = subprocess.run(args, text=True, capture_output=True, errors="replace")
    if p.returncode:
        raise RuntimeError(f"{args[0]} returned {p.returncode}: {p.stderr[-400:]}")
    return p.stdout

def check(path, chinese_index=False):
    problems=[]
    info=output("pdfinfo",str(path))
    m=re.search(r"(?m)^Pages:\s*(\d+)\s*$",info)
    count=int(m.group(1)) if m else 0
    s=re.search(r"(?m)^Page size:\s*([\d.]+)\s*x\s*([\d.]+)\s*pts",info)
    if count<150:problems.append(f"Expected >=150 pages, found {count}")
    if not s or abs(float(s.group(1))-595.28)>2 or abs(float(s.group(2))-841.89)>2:
        problems.append("PDF is not A4")
    fonts=output("pdffonts",str(path)).splitlines()[2:]
    bad_fonts=[line for line in fonts if (v:=re.findall(r"\b(?:yes|no)\b",line)) and v[0]=="no"]
    if bad_fonts:problems.append(f"{len(bad_fonts)} unembedded fonts")
    layout=output("pdftotext","-bbox",str(path),"-")
    pages=re.findall(r'<page\s+width="([\d.]+)"\s+height="([\d.]+)"[^>]*>(.*?)</page>',layout,re.S)
    if len(pages)!=count:problems.append(f"Bbox pages {len(pages)} != PDF pages {count}")
    empty=[];bad_bounds=[];bottom_intrusions=[];total=0
    for i,(width,height,data) in enumerate(pages,1):
        width,height=float(width),float(height)
        words=re.findall(r'<word\s+xMin="([\d.]+)"\s+yMin="([\d.]+)"\s+xMax="([\d.]+)"\s+yMax="([\d.]+)"',data)
        total+=len(words)
        if not words:empty.append(i)
        for box in words:
            x0,y0,x1,y1=map(float,box)
            if not(-1<=x0<=x1<=width+1 and -1<=y0<=y1<=height+1):
                bad_bounds.append((i,box))
            # Leave at least 40 pt (~14 mm) at the physical bottom;
            # a too-large \enlargethispage can put text almost onto the trim.
            if y1>height-40:
                bottom_intrusions.append((i,round(y1,2)))
    if empty:problems.append(f"No extractable words on pages: {empty[:15]}")
    if bad_bounds:problems.append(f"Words beyond MediaBox: {bad_bounds[:10]}")
    if bottom_intrusions:problems.append(f"Text enters last 40pt of sheet: {bottom_intrusions[:12]}")
    text=output("pdftotext","-layout",str(path),"-")
    # Flag grossly underfilled interior pages (e.g., a lone final exercise
    # spilling onto its own A4 sheet). Front matter and the last index
    # pages are intentionally excluded.
    text_pages=text.split("\f")
    sparse=[(i+1,len(re.sub(r"\s+","",v))) for i,v in enumerate(text_pages[:count])
            if 10<=i<count-4 and len(re.sub(r"\s+","",v))<120]
    if sparse:problems.append(f"Nearly empty interior pages: {sparse[:12]}")
    for name in ("第一章","第二章","第三章","第四章","第五章","第六章","第七章","第八章","第九章","第十章","第十一章"):
        if name not in text:problems.append("Missing chapter: "+name)
    if chinese_index:
        for name in ("中文版主题索引","索引（原著页码）"):
            if name not in text:problems.append("Missing index: "+name)
    print(f"PDF preflight: {count} A4 pages, {total} word boxes, {len(fonts)} font entries")
    for problem in problems:print("FAIL:",problem,file=sys.stderr)
    if not problems:
        print("PASS geometry/embedding/headers; math and visual review still required")
    return 1 if problems else 0

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("pdf",type=Path)
    parser.add_argument("--require-chinese-index",action="store_true")
    args=parser.parse_args()
    raise SystemExit(check(args.pdf,args.require_chinese_index))
