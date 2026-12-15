#!/usr/bin/env python3
"""Validate the physics-book catalog and regenerate CATALOG.md (standard library)."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "books" / "catalog.json"
OUTPUT = ROOT / "CATALOG.md"
FIELDS = ("id", "title_zh", "title_en", "authors", "subject", "summary",
          "status", "qa", "progress_path", "qa_path", "notes")

def validate(data):
    if data.get("schema_version") != 1 or not isinstance(data.get("books"), list):
        raise ValueError("Invalid catalog schema")
    if not data.get("last_checked"):
        raise ValueError("Missing last_checked")
    ids = set()
    for b in data["books"]:
        for field in FIELDS:
            if not b.get(field):
                raise ValueError("Missing/empty " + field + " in " + repr(b))
        bid = b["id"]
        if not isinstance(bid, str) or any(x not in "abcdefghijklmnopqrstuvwxyz0123456789-_" for x in bid):
            raise ValueError("Invalid book ID " + repr(bid))
        if bid in ids:
            raise ValueError("Duplicate ID " + bid)
        ids.add(bid)
        project = ROOT / "books" / bid
        if not isinstance(b["authors"], list) or not b["authors"] or not all(isinstance(x,str) and x.strip() for x in b["authors"]):
            raise ValueError("Invalid authors in " + bid)
        for filename in ("README.md", "main.tex", "progress.md", "quality-check.md"):
            if not (project / filename).is_file():
                raise ValueError("Missing project file: " + str(project / filename))
        for field in ("progress_path", "qa_path"):
            target = (ROOT / b[field]).resolve()
            if not target.is_relative_to(project.resolve()) or not target.is_file():
                raise ValueError("Invalid project link: " + b[field])
    actual = {p.name for p in (ROOT / "books").iterdir() if p.is_dir() and not p.name.startswith(".")}
    if actual != ids:
        raise ValueError("Catalog folder mismatch: missing=" + repr(actual-ids) + " extra=" + repr(ids-actual))

def render(d):
    esc = lambda x: str(x).replace("|", r"\|").replace("\n", " ")
    lines = [
        "# 三千弱水 · 物理译著总目录 / Physics Translation Catalog", "",
        "此目录仅索引私有仓库主分支中真实存在的书稿。源码录入、数学复核、真实PDF编译和出版授权是不同阶段。", "",
        f"最后核对：{d['last_checked']}；共 {len(d['books'])} 本。", "",
        "| 中文书名 | 英文原名 | 作者 | 方向 | 当前阶段 |",
        "|---|---|---|---|---|"
    ]
    for b in d["books"]:
        lines.append(f"| [《{esc(b['title_zh'])}》](books/{b['id']}/README.md) | *{esc(b['title_en'])}* | {esc('、'.join(b['authors']))} | {esc(b['subject'])} | {esc(b['status'])} |")
    lines.extend(["", "## 分书详细资料", ""])
    for b in d["books"]:
        lines.extend([
            f"### 《{b['title_zh']}》", "",
            f"- 原著作者：{'、'.join(b['authors'])}；出版年：{b['year']}",
            f"- 内容简介：{b['summary']}",
            f"- 翻译进度：{b['status']}",
            f"- 质量状态：{b['qa']}",
            f"- [源码入口](books/{b['id']}/README.md) · [进度]({b['progress_path']}) · [质检]({b['qa_path']})",
            "- PDF：" + (f"[已核实版本]({b['release_url']})" if b.get("release_url") else "尚无已核实的仓库Release，成功构建后从Actions下载。"),
            f"- 说明：{b['notes']}", ""
        ])
    lines.extend([
        "## 登记新书", "",
        "新项目放入 books/<book-id>/，包含 main.tex、README.md、progress.md、quality-check.md；同步 books/catalog.json 和本目录。使用 python3 scripts/update_book_catalog.py 及 --check。",
        "", "注意：未经授权不得公开发行原著或整书译本。", ""
    ])
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    validate(data)
    text = render(data)
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != text:
            raise SystemExit("CATALOG.md out of sync; run python3 scripts/update_book_catalog.py")
        print("PASS catalog: index, source directories and project files")
    else:
        OUTPUT.write_text(text, encoding="utf-8")
        print("Updated CATALOG.md")

if __name__ == "__main__":
    main()
