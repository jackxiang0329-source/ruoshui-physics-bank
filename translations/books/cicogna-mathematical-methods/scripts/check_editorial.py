#!/usr/bin/env python3
"""Editorial language and terminology audit for the reader-facing TeX manuscript.

Default mode reports remaining issues without hiding source or blocking mathematical
source QA. Use --strict for the final publication gate after review.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_DIRS = ("chapters", "solutions", "appendices", "frontmatter", "figures")
DRAFT_PHRASES = re.compile(
    r"草稿|草案|初稿|初译|试译|旧稿|旧译|旧译稿|旧中文稿|旧中文版|旧版|上一版|临时稿|本轮|本批|下一轮|下一断点|"
    r"待录|待补录|待核|待校|待终校|待终核|待终审|待复核|待核验|待独立终核|"
    r"文字抽取|文字识别|PDF文本|OCR|源页确认|版本说明|初录|录入|校对记录|"
    r"质检|批次|译校|源书限定条件核查|内部备注|制作说明|排版说明|录入状态|校对状态|原著原印已高清核实|源图已确认|清晰原图|编辑推测|未解出|未完全解出|"
    r"未最终(?:确认|校对|验收)"
)
CJK_TERMS = (
    r"里斯|希尔伯特|傅里叶|拉普拉斯|帕塞瓦尔|普朗歇雷尔|狄拉克|狄利克雷|诺伊曼|施瓦茨|"
    r"贝塞尔|索博列夫|沃尔泰拉|黎曼|勒贝格|欧拉|高斯|埃尔米特|格林|布罗姆维奇|柯西|汉克尔|"
    r"舒尔|洛伦兹|庞加莱|达朗贝尔|哈密顿量|哈密顿|厄米|塞曼|斯塔克|卡西米尔|"
    r"龙格—楞次|龙格|楞次|欧几里得|阿贝尔|哈梅尔|基灵|阿多|库仑|闵可夫斯基|"
    r"谢瓦莱|若尔当—谢瓦莱|若尔当|魏尔斯特拉斯|凯莱|菲涅耳|嘉当|施图姆—刘维尔|李代数|李群|李|推动"
)
CJK_JOIN_GAPS = re.compile(
    rf"(?:{CJK_TERMS})[ \t]+(?=[\u3400-\u9fff])|"
    rf"(?<=[\u3400-\u9fff])[ \t]+(?:{CJK_TERMS})(?=[\u3400-\u9fff]|[，。；：、？！（）])"
)

NONSTANDARD_TERMS = {
    "傅立叶": "傅里叶",
    "Green氏函数": "格林函数",
    "海森堡氏群": "海森堡群",
    "Fourier": "傅里叶",
    "Laplace": "拉普拉斯",
    "Hilbert": "希尔伯特",
    "Schwartz": "施瓦茨",
    "Plancherel": "普朗歇雷尔",
    "Dirac": "狄拉克",
    "Dirichlet": "狄利克雷",
    "Parseval": "帕塞瓦尔",
    "Poisson": "泊松",
    "Bessel": "贝塞尔",
    "Sobolev": "索博列夫",
    "Neumann": "诺伊曼",
    "Fresnel": "菲涅耳",
    "Riemann": "黎曼",
    "Lebesgue": "勒贝格",
    "Euler": "欧拉",
    "Gaussian": "高斯",
    "Hermite": "埃尔米特",
    "Green": "格林",
    "Bromwich": "布罗姆维奇",
    "Cauchy": "柯西",
    "Hankel": "汉克尔",
    "Schur": "舒尔",
    "Lorentz": "洛伦兹",
    "Poincaré": "庞加莱",
    "d'Alembert": "达朗贝尔",
    "Hamiltonian": "哈密顿量",
    "Hamilton": "哈密顿",
    "Hermitian": "厄米",
    "Zeeman": "塞曼",
    "Stark": "斯塔克",
    "Casimir": "卡西米尔",
    "Runge": "龙格",
    "Lenz": "楞次",
    "Lie": "李",
    "boost": "推动",
    "Euclidean": "欧几里得",
    "Abelian": "阿贝尔",
    "Hamel": "哈梅尔",
    "Killing": "基灵",
    "Ado": "阿多",
    "Coulomb": "库仑",
    "Volterra": "沃尔泰拉",
    "Riesz": "里斯",
    "Laurent": "洛朗",
    "Taylor": "泰勒",
    "Pauli": "泡利",
    "Stone": "斯通",
    "Cartan": "嘉当",
    "Jordan": "若尔当",
    "Weierstrass": "魏尔斯特拉斯",
    "Cayley": "凯莱",
    "Minkowski": "闵可夫斯基",
    "Chevalley": "谢瓦莱",
}


def manuscript_files() -> list[Path]:
    paths: list[Path] = []
    for folder in BOOK_DIRS:
        paths.extend(sorted((ROOT / folder).glob("*.tex")))
    paths.extend([ROOT / "main.tex", ROOT / "cover-design.tex", ROOT / "book-style.tex"])
    return paths


def check() -> int:
    findings: list[tuple[str, int, str, str]] = []
    checked = 0
    for path in manuscript_files():
        if not path.is_file():
            raise FileNotFoundError(f"Missing TeX input: {path}")
        checked += 1
        for line_number, raw_line in enumerate(
            path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            # Ignore comments and TeX input paths, not source text or mathematics.
            line = re.split(r"(?<!\\)%", raw_line, maxsplit=1)[0].strip()
            if not line:
                continue
            term_line = re.sub(
                r"\\(?:input|include|includegraphics)\{[^{}]*\}", "", line
            )
            for match in DRAFT_PHRASES.finditer(term_line):
                findings.append(
                    (str(path.relative_to(ROOT)), line_number, "draft", match.group())
                )
            for variant, preferred in NONSTANDARD_TERMS.items():
                # Keep author names and published titles in the original-language bibliography.
                if path.name in {"source-bibliography.tex", "original-publication-data.tex"}:
                    continue
                if variant in term_line:
                    findings.append(
                        (
                            str(path.relative_to(ROOT)),
                            line_number,
                            "terminology",
                            f"{variant} -> {preferred}",
                        )
                    )
            if path.name not in {"source-bibliography.tex", "original-publication-data.tex"} and CJK_JOIN_GAPS.search(term_line):
                findings.append(
                    (
                        str(path.relative_to(ROOT)),
                        line_number,
                        "spacing",
                        "Chinese technical term separated from adjacent Chinese text",
                    )
                )
    print(f"EDITORIAL: scanned {checked} manuscript TeX files")
    for path, line, kind, description in findings:
        print(f"EDITORIAL {kind}: {path}:{line}: {description}")
    print(f"EDITORIAL: {len(findings)} remaining phrase occurrences")
    if findings and "--strict" in sys.argv:
        print("FAIL: publication editorial gate", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(check())
