# PBE 公开材料 v1.0.1

## 分卷和复验

1. 先按包外的 SHA-256 校验 ZIP。在外层解压目录内用 `sha256sum -c SHA256SUMS.txt` 核对全部文件。
2. 进入 `01 PBE 关联泛函/第三轮完整交付包（分卷）`。按 `还原说明.txt` 顺序拼接五卷，核对整包 SHA-256 后解压到干净目录。
3. 在内层根目录以 Python 3.10 或更高版本运行 `python -I -B provenance/check_public.py`。该命令只读、离线，检查文件集和 SHA-256、两个嵌套 ZIP 与解出副本、历史引用和公开版清单。验证脚本本身的信任起点是包外公布的摘要。
4. Windows 上完整复验使用 `verify-delivery.ps1`，需在 PATH 中提供 Python 3、Git、elan 和相应 Lean 工具链。它先核对完整性，再运行公开版检查和原有的 Lean 重建命令。加 `-IntegrityOnly` 仅核对清单。公开版字节校验和 Lean 重建是分开的两个步骤。

## 历史证据与当前校验

四个独立 ZIP、全部 Lean 工程文件及历史证明日志沿用 v1.0.0 的公开字节。历史报告中的本地路径已经替换为占位符，运行旧脚本可能需要自行配置路径。历史提交中的公开 GitHub noreply 标识与 Git 对象指纹关联，按原状保留。

- 内层 `SHA256SUMS` 覆盖当前全部文件，排除清单自身。`round2/public_files.json` 逐项对应 `round2/original_files.json` 保存的 93 项首轮历史指纹。其中 82 项仍与历史字节一致，7 项沿用 v1.0.0 已脱敏的公开字节，4 项只保留外部文献记录。公开校验通过只说明这一对应关系成立。
- 内层 `provenance/v1.0.0/` 存放旧公开清单、入口和说明，供比对。旧 `round2/check_originals.py`、`provenance/check-historical-references.ps1` 与历史验收日志保留原状。旧程序依赖历史字节，无法在本版重现当时的全部通过结果。两份 A 报告中各 15 处已脱敏链接按原顺序在 `check_public.py` 的 `A_LINKS` 中给出公开包内目标。检查覆盖目标的存在性和内容摘要，不恢复原本机路径。
- 外层 `history/v1.0.0/` 存放前版公开说明、39 行原始到公开的摘要对照、历史清单及拼接说明。当前外层 `公开版哈希对照.csv` 记录 v1.0.0 到 v1.0.1 的成员变更，叹号分隔归档层级。历史说明中的四案统计和旧摘要仅供查档。

## 外部文献与第三方代码

本版移出四份第三方参考 PDF。两份 Khanna 文献、Pederson 与 Burke 补充材料、XCVerifier 稿本的版本、用途、原始 URL、字节数和 SHA-256 见 `references.json`。如需查阅，请按来源条款从对应 URL 或论文 DOI 自行获取，另存到解压树之外，并据摘要确认版本。文献可用于人工核对表格与定义，Lean 校验不需下载文献。条目仅用于溯源，不对外部资料授予许可。

`materials/sources/PB_local_condition_checks.py`、`PB_README.md` 和 `PB_requirements.txt` 分别与 [pedersor/DFT_exconditions 固定提交](https://github.com/pedersor/DFT_exconditions/tree/b2fdb79d3c6ca593f75c78dbace0af2eb42b3774) 中的 `dft_exconditions/local_condition_checks.py`、`README.md` 和 `requirements.txt` 内容相同，仅改变包内名称。随附的 `DFT-LICENSE` 为上游 Apache License 2.0 全文。其他第三方依赖仍按各自许可使用。

项目文档由 Yijia Zhou 以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 提供。项目自编校验脚本的 MIT 条款见 `LICENSE-MIT`。
