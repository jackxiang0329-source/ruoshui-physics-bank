# 自然哲学的数学原理

艾萨克·牛顿著，赵振江译。据 2006 年版中文译本重排，供私人研究与校勘。

在本目录使用 TeX Live 的 XeLaTeX 编译。Debian 或 Ubuntu 所需软件包为 `texlive-xetex`、`texlive-lang-chinese`、`texlive-latex-recommended`、`texlive-latex-extra`、`texlive-pictures`、`fonts-noto-cjk`、`fonts-liberation` 和 `fonts-dejavu-core`。安装后，在本目录执行构建脚本。

```bash
./build_xelatex.sh
```

脚本编译两轮，输出 `main.pdf`。正文按原扫描页码保存在 `source_pages/`，编译使用的裁图保存在 `figures/`。页面校勘断点见[进度](progress.md)，数学疑点与复编状态见[质检记录](quality-check.md)。
