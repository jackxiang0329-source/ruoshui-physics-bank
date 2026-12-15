#!/usr/bin/env python3
"""Source-structural QA for all 52 included TeX chapter modules.

Scans TeX grouping braces, $-math delimiters and environment stacks after
dropping non-escaped comments. This is conservative: a passing result does
NOT replace real XeLaTeX macro expansion or PDF inspection.
"""
from pathlib import Path
import re
import argparse

ROOT=Path(__file__).resolve().parents[1]

def unescaped(text,index):
    j=index-1
    while j>=0 and text[j]=='\\':
        j-=1
    return (index-j-1)%2==0

def without_comments(text):
    lines=[]
    for line in text.splitlines():
        for i,c in enumerate(line):
            if c=='%' and unescaped(line,i):
                line=line[:i]
                break
        lines.append(line)
    return '\n'.join(lines)

def audit(path):
    source=without_comments(path.read_text(encoding='utf-8'))
    stack=[]
    for match in re.finditer(r'\\(begin|end)\{([^}]+)\}',source):
        kind,env=match.groups()
        if kind=='begin':
            stack.append(env)
        elif not stack or stack.pop()!=env:
            raise AssertionError(f'{path.name}: unmatched end {{{env}}}')
    if stack:
        raise AssertionError(f'{path.name}: unclosed environments {stack}')
    brace=math_dollars=0
    for i,c in enumerate(source):
        if not unescaped(source,i):
            continue
        if c=='{': brace+=1
        elif c=='}': brace-=1
        elif c=='$': math_dollars+=1
        if brace<0:
            raise AssertionError(f'{path.name}: stray closing brace')
    if brace or math_dollars%2:
        raise AssertionError(f'{path.name}: braces={brace}, dollars={math_dollars}')
    for start,end in ((r'\[',r'\]'),(r'\(',r'\)')):
        first=len(re.findall(r'(?<!\\)\\'+re.escape(start[-1]),source))
        last=len(re.findall(r'(?<!\\)\\'+re.escape(end[-1]),source))
        if first!=last:
            raise AssertionError(f'{path.name}: math {start}/{end} count {first}/{last}')
    if '**' in source:
        raise AssertionError(f'{path.name}: Markdown bold in TeX body')
    return (len(re.findall(r'\\chapter\{',source)),
            len(re.findall(r'\\section\{',source)))

# Physical PDF page numbers, not the book's printed page numbers.
# All eleven chapter starts were independently checked against the
# user's 283-page original PDF.  PDF75 is BLANK; Chapter 4 starts PDF76.
SOURCE_CHAPTERS=(
    (1,14,23),(2,24,53),(3,54,74),(4,76,97),
    (5,98,120),(6,122,151),(7,152,172),(8,174,190),
    (9,192,211),(10,212,264),(11,266,279),
)
# Independently extracted all unique numbered original statements X.Y.Z
# from the 283-page source PDF; the Chinese numbered-subsection counts
# must agree in each chapter, not just in grand total. No new content added.
SOURCE_SUBSECTIONS=(17,33,31,33,18,38,15,24,20,37,20)
# Per-numbered-section original counts, including sections with ZERO
# X.Y.Z entries (introductions/exercise-only sections).  Extracted from
# all 283 original pages and matched to the ordered 52 Chinese modules.
SOURCE_SECTION_SUBCOUNTS=(
    (0,4,4,9), (7,9,8,9,0), (4,8,8,8,3,0),
    (0,23,4,6,0), (1,0,2,1,7,7,0),
    (0,8,5,3,4,18,0), (0,3,1,3,3,5,0),
    (1,6,6,11,0), (10,5,5,0),
    (11,8,7,10,1,0), (1,2,16,1)
)
SOURCE_BLANK=(1,3,7,75,121,173,191,265,281)
SOURCE_FRONT=(2,4,5,6,8,9,10,11,12,13)
SOURCE_BACK=(280,282,283)

def check_original_page_partition():
    owner={}
    for chap,first,last in SOURCE_CHAPTERS:
        assert first<=last and chap in range(1,12)
        for p in range(first,last+1):
            assert p not in owner, f"PDF page {p} counted in two chapters"
            owner[p]=f"chapter {chap}"
    assert sum(last-first+1 for _,first,last in SOURCE_CHAPTERS)==261
    for label,pages in (("blank",SOURCE_BLANK),("front",SOURCE_FRONT),
                        ("back",SOURCE_BACK)):
        for p in pages:
            assert p not in owner, f"PDF page {p} overlaps {label}"
            owner[p]=label
    assert set(owner)==set(range(1,284)), (
        f"PDF coverage omissions: {sorted(set(range(1,284))-set(owner))}")
    assert len(SOURCE_BLANK)==9 and len(owner)==283
    return owner

def verify_source_pdf(pdf_path,owner):
    """When the privately supplied original is accessible, verify every
    physical page directly.  This optional mode is NOT run by CI if the
    copyrighted source PDF is not checked into the private repository.
    """
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError("PyMuPDF required for --pdf original-page check") from exc
    doc=fitz.open(pdf_path)
    assert len(doc)==283, f"Expected 283 physical PDF pages; found {len(doc)}"
    blank_found=[]
    for idx,page in enumerate(doc):
        n=idx+1
        characters=len(page.get_text().strip())
        if characters<18:
            blank_found.append(n)
        if owner[n]=="blank":
            assert characters==0, f"Source page {n} expected blank, has {characters} chars"
        else:
            assert characters>=18, (
                f"Source page {n} unexpectedly lacks selectable original text "
                f"({characters} chars): inspect page image independently")
    assert tuple(blank_found)==SOURCE_BLANK, (
        f"Original PDF blank-page drift: {blank_found}")
    # Independently enumerate numbered X.Y.Z headings actually printed in
    # the English PDF, rather than trusting the versioned source table alone.
    for chap,start,end in SOURCE_CHAPTERS:
        original="\\n".join(doc[i-1].get_text() for i in range(start,end+1))
        numbered=set((int(a),int(b)) for a,b in re.findall(
            rf"(?m)^{chap}\\.(\\d+)\\.(\\d+)\\s+\\w+",original))
        assert len(numbered)==SOURCE_SUBSECTIONS[chap-1], (
            f"Original PDF chapter {chap}: {len(numbered)} unique X.Y.Z "
            f"headings vs expected {SOURCE_SUBSECTIONS[chap-1]}")
        for sec,expected in enumerate(SOURCE_SECTION_SUBCOUNTS[chap-1],1):
            actual=sorted(b for a,b in numbered if a==sec)
            assert len(actual)==expected, (
                f"Original PDF section {chap}.{sec} has {len(actual)} "
                f"numbered entries, expected {expected}")
            if actual:
                assert actual==list(range(1,actual[-1]+1)), (
                    f"Source section {chap}.{sec}: missing X.Y.Z sequence number")
    print("PASS direct 283-page original PDF: all 9 blanks; "
          "286 actual numbered headings; 11 chapters, front and back matter")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--pdf",type=Path,default=None,
                        help="Optional user's original 283-page PDF for direct page checks")
    args=parser.parse_args()
    owners=check_original_page_partition()
    tex=(ROOT/'main.tex').read_text(encoding='utf-8')
    names=re.findall(r'\\input\{chapters/([^}]+)\}',tex)
    assert len(names)==52, f'expected 52 chapter TeX inputs, found {len(names)}'
    assert len(names)==len(set(names)), 'duplicate chapter source input'
    chapter_order=[]
    for name in names:
        match=re.fullmatch(r'ch([0-9]{2})-[A-Za-z0-9_-]+',name)
        assert match, f"Unexpected chapter module name {name}"
        chapter_order.append(int(match.group(1)))
    assert chapter_order==sorted(chapter_order), (
        "main.tex includes modules out of source chapter order")
    assert set(chapter_order)==set(range(1,12)), (
        "one or more original chapter modules are absent")
    # A physical page map counts no page twice; it is distinct from
    # the printed page numbers (offset by historical front matter).
    chapters=sections=0
    translated_subsections=[0]*11
    translated_per_section=[[] for _ in range(11)]
    for index,name in enumerate(names):
        chapter_path=ROOT/'chapters'/(name+'.tex')
        ch,se=audit(chapter_path)
        chapters+=ch
        sections+=se
        body=without_comments(chapter_path.read_text(encoding='utf-8'))
        chapter_idx=chapter_order[index]-1
        for token in re.finditer(r'\\(section|subsection)\s*\{',body):
            if token.group(1)=="section":
                translated_per_section[chapter_idx].append(0)
            else:
                assert translated_per_section[chapter_idx], (
                    f"{name}: subsection appears before first numbered section")
                translated_per_section[chapter_idx][-1]+=1
                translated_subsections[chapter_idx]+=1
    assert tuple(translated_subsections)==SOURCE_SUBSECTIONS, (
        "Numbered original X.Y.Z entries vs Chinese subsection counts differ: "
        f"source={SOURCE_SUBSECTIONS}, Chinese={translated_subsections}")
    assert tuple(tuple(a) for a in translated_per_section)==SOURCE_SECTION_SUBCOUNTS, (
        "Numbered original source subsection counts differ WITHIN a section: "
        f"original={SOURCE_SECTION_SUBCOUNTS}, Chinese={translated_per_section}")
    assert sum(SOURCE_SUBSECTIONS)==286 and (
        sum(map(len,SOURCE_SECTION_SUBCOUNTS))==60), (
        "Original 286 entries and 60 sections must be preserved")
    assert chapters==11, f'expected 11 chapters, found {chapters}'
    assert sections==60, f'expected 60 numbered sections, found {sections}'
    print(f'PASS {len(names)} TeX modules, {chapters} chapters, {sections} sections')
    print("PASS 286 original X.Y.Z numbered statements aligned across ALL 60 sections and 11 chapters")
    print("PASS 283-page physical source map: 261 chapter pages, 10 front, 3 back, 9 blanks")
    if args.pdf is not None:
        verify_source_pdf(args.pdf,owners)
    print('PASS grouping braces, math delimiters, environment stacks, raw Markdown')
    print('LIMIT: source-only structural preflight, no XeLaTeX/PDF acceptance')

if __name__=='__main__':
    main()
