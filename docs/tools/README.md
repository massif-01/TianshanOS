# 文档检查与 PDF 排版 · Documentation tools

RM-01 · 0.8.1

从仓库根目录运行。需 Node.js 22 或更高版本、Google Chrome 和支持简体中文的系统字体。以下命令使用本地 Markdown 和已确认的配图。构建 PDF 不需要连接 RM-01。

```sh
npm ci --prefix tests/prompts
npm ci --prefix docs/tools
node docs/tools/check.mjs --version 0.8.1
node docs/tools/build.mjs --source docs/guides/0.8.1 --out output/pdf
```

- [生成界面截图](../../tests/guide-screenshots/README.md)后，先检查中英文是否对应、账号是否正确，再更新指南中的图片。图片说明与替代文本要一致。
- `check.mjs` 检查仓库入口、Markdown 和帮助页内的文件与章节链接，核对角色、语言、截图、示例、表格和交叉引用。只检查链接可用 `--links-only`。外部链接和每一处操作描述仍需人工核对。
- `build.mjs` 读取版本目录中的两种语言和两个角色，使用当前 WebUI 字标和山峰标志。先完成四本，再写入目标目录。加 `--preview` 可保留本地 HTML 和分页清单。发布前请逐页检查 PDF、目录页码、书签和链接。
- 以后增加版本时，核对章节结构、截图主题和状态名称。遇到结构变化请同步调整校验器和排版逻辑，再运行测试。不要把新版本内容写入旧版目录。
- 原先按版本维护的 PDF 工具和独立安全指南工具已停止用于当前流程。新工具在 `docs/` 与 `tests/` 下，保持固件输入清单不变。上游合入 main 仍可能触发固件发布。请在合入前单独核实发布安排。以上命令不会发布文件或改变标签。

## English

Run the commands above at the repository root. Use Node.js 22 or later, Chrome, and a font with Simplified Chinese coverage. The checker verifies local links and compares both guide editions. External references and user-facing steps still need review.

The renderer reads both roles and locales from a version directory. `--preview` keeps HTML and pagination data for local inspection. Check the actual PDFs, bookmarks, and destinations before distribution. Output belongs outside the source tree or under the ignored `output/` directory. These commands do not publish a release. Check the upstream main-branch release policy before merging.
