#!/usr/bin/env python3
"""Check completeness of the book's chapter-exercise QC evidence ledger.

This checks file presence and accounting, not the truth of mathematical claims.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ROWS={
    2:(17,["qc-ch02-exercises-01-09.md","qc-ch02-exercises-10-17.md"]),
    3:(6, ["qc-ch03-exercises.md"]),
    4:(22,["qc-ch04-exercises-01-10.md","qc-ch04-exercises-11-22.md"]),
    5:(9, ["qc-ch05-exercises.md"]),
    6:(15,["qc-ch06-exercises-01-14.md","qc-ch06-exercise15.md"]),
    7:(10,["qc-ch07-exercises.md"]),
    8:(15,["qc-ch08-exercises-01-10.md","qc-ch08-exercises-11-15.md"]),
    9:(15,["qc-ch09-exercises-01-10.md","qc-ch09-exercises-11-15.md"]),
   10:(18,["qc-ch10-exercises-01-09.md","qc-ch10-exercises-10-18.md"])
}

def main():
    counted=sum(count for count, _ in ROWS.values())
    paths=[p for _,ps in ROWS.values() for p in ps]
    assert counted==127,f"Exercise ledger count drift: {counted}"
    assert len(paths)==15==len(set(paths)),"QC file count/duplication drift"
    ledger=(ROOT/"exercise-qc-ledger.md").read_text(encoding="utf-8")
    assert "127 道" in ledger and "15 个独立质检" in ledger
    for chapter,(n,names) in ROWS.items():
        if f"第{chapter}章" not in ledger:
            raise AssertionError(f"Missing chapter {chapter} in ledger")
        for fn in names:
            p=ROOT/fn
            if not p.is_file() or p.stat().st_size<1600:
                raise AssertionError(f"Missing/incomplete independent QC: {fn}")
            if fn not in ledger:
                raise AssertionError(f"Ledger does not link {fn}")
    if "第5章§5.7习题3与第10章§10.6习题5" not in ledger:
        raise AssertionError("Cross-chapter duplicate caveat is missing")
    print(f"PASS exercise QC ledger: {counted} original numbered exercises / {len(paths)} files")
    print("NOT VERIFIED: full proof accuracy, original pagination fidelity, figure or PDF QA")

if __name__=="__main__":
    main()
