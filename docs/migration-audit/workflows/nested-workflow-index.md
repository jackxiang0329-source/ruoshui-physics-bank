# 嵌套工作流归档索引

旧子项目的 `.github/workflows/` 在合并仓库中不是 GitHub Actions 自动执行入口。本次只进行原样迁移，保留完整 Git blob 与原始路径映射；不恢复或启用历史工作流，不改变现有根工作流。恢复专项 CI 时须适配仓库根路径、逐项核验触发规则、权限与真实运行结果。

整理前提交：`d026c586d6c7d94435d2cce166f29e1dae254638`。

| 原路径 | 归档文件 | 原始 Git blob SHA |
|---|---|---|
| `translations/.github/workflows/ron-gordon-publishing-qc.yml` | [translations/ron-gordon-publishing-qc.yml ](translations/ron-gordon-publishing-qc.yml) | `c3e0a9a31cc9a8f614ab9d6283c42656794010de` |
| `translations/.github/workflows/runner-provisioning-diagnostic.yml` | [translations/runner-provisioning-diagnostic.yml ](translations/runner-provisioning-diagnostic.yml) | `aa1cdb57edeb19c46d60ed19e84568b0fb4efbfc` |
