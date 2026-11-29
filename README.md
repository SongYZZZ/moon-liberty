# MoonLiberty

**MoonLiberty：面向标准单元库升级的变更审计与 NLDM 查表工具**

MoonLiberty 提供 MoonBit 库与原生命令行，供 PDK 维护者和 EDA 工具作者检查 .lib 输入、定位库版本之间的变化，并用 SI 单位核对组合时序表值。核心运行在 native、JS 和 Wasm GC。项目采用 Apache-2.0。

| 使用场景 | 可验收结果 |
| --- | --- |
| 入库检查 | inspect 给出单元、标量引脚、时序弧和表的清单。lint 报告检查到的结构、引用、函数和表格错误以及位置 |
| NLDM 查表 | query 以秒和法拉接收输入，对四类组合表执行标量、一维或二维查表，返回秒。歧义和越界默认报错 |
| 库升级审计 | diff 定位结构、字段、逻辑和表值变化。extract 保留指定单元及库级上下文，可对提取结果重复查表 |

辅助命令提供规范化写出、布尔真值表、显式 include 展开和指定规则检查。格式规则参照 Liberty 2017.06，具体规则与输入限制见 [支持范围](docs/SUPPORT.md)。三项交付的输入、预期结果和运行方式见 [验收说明](docs/ACCEPTANCE.md)。[项目申报书](PROJECT_APPLICATION.md) · [范围变更记录](docs/RESUBMISSION_RESPONSE.md) · [GitHub 仓库](https://github.com/SongYZZZ/moon-liberty)

## 快速运行

要求 **moonc ≥ 0.10.16**。当前及 CI 使用 SDK/core **0.10.16+b1a0e846e**，固定信息见 [toolchain.json](toolchain.json)；原生后端需 C 工具链。Windows x64 可在仓库根安装独立工具链并选择当前终端：

```powershell
python scripts/setup-toolchain.py
. ./scripts/use-toolchain.ps1
python scripts/check-toolchain.py --pinned
```

安装器校验固定归档，仅写入忽略的 .tools/moon016，下载缓存默认在 D:/Dev/Temp（存在时），不更改全局 PATH 或已有 SDK。其他平台按[官方安装说明](https://www.moonbitlang.com/download)选择上述 SDK 和对应 core，并运行 python scripts/check-toolchain.py。之后所有命令从本仓库根目录运行：

```powershell
moon update
moon test --target native --deny-warn
moon build --release --deny-warn
moon run cmd/moon-liberty -- inspect tests/fixtures/ihp-sg13g2-typ.lib --json
moon run cmd/moon-liberty -- lint tests/fixtures/ihp-sg13g2-typ.lib --json
moon run cmd/moon-liberty -- query tests/fixtures/ihp-sg13g2-typ.lib --cell sg13g2_inv_1 --pin Y --related A --table cell_rise --slew 1e-10 --load 2e-14 --json
```

公开 IHP SG13G2 样本的实际结果为 **84 单元、285 引脚、384 时序弧、1199 表格**，当前规则下 lint 为 0 错误、0 警告。上面的查询得到约 **1.1540884836886305e-10 秒**，未钳位、未外推。这个结果只表示该表的插值结果。

格式化、比较、提取与布尔函数：

```powershell
moon run cmd/moon-liberty -- normalize tests/fixtures/basic.lib -o normalized.lib
moon run cmd/moon-liberty -- diff tests/fixtures/basic.lib normalized.lib --json
moon run cmd/moon-liberty -- extract tests/fixtures/ihp-sg13g2-typ.lib --cells sg13g2_inv_1 -o inv.lib
moon run cmd/moon-liberty -- truth "!(A & B)" --json
```

已有输出需显式传入 --force。命令行退出码：0 为成功或无差异，1 为 lint/compat 检查发现错误或 diff 发现差异，2 为参数、解析、查询或文件错误。可执行文件位于 _build/native/release/build/cmd/moon-liberty/moon-liberty.exe；Linux 的此版本 MoonBit 也使用 .exe 文件名。

## 用作 MoonBit 库

项目名为 SongYZZZ/moon-liberty；可用 moon add SongYZZZ/moon-liberty 添加；实际发布版本及独立消费证据见 [CONSUMER](docs/CONSUMER.md)。moon.pkg 显式设置易读的包别名：

```moonbit
import {
  "SongYZZZ/moon-liberty" @liberty,
}
```

检查列明的格式规则和展开显式提供的源文件。

    moon run cmd/moon-liberty -- compat tests/fixtures/liberty2017/preserve-models.lib --standard 2017.06 --json
    moon run cmd/moon-liberty -- expand tests/fixtures/liberty2017/include-main.lib --sources tests/fixtures/liberty2017/sources.json --standard 2017.06 -o expanded.lib

[补充格式案例](docs/STANDARD_CASES.md)覆盖 33 次 CLI 执行。compat 的结果仅对应报告中列出的规则。可解析的高级模型结构可随库往返保存，数值查询限上述 NLDM 表。

主要 API：

| 入口 | 用途 |
| --- | --- |
| parse_standard / compatibility_report | 显式版本与已实现格式规则报告 |
| parse_fragment / parse_liberty_sources | 完整语句片段与有界 include 展开 |
| tokenize / parse_liberty / write_liberty | 词法、通用 AST、保留扩展的写出 |
| load_library / lint_library | 建模与结构、引用及表格检查 |
| read_units / parse_unit | 声明单位解析，不猜测缺失单位 |
| validate_units / ModelLimits | 公开单位对象复验、多名称引脚展开与工作预算 |
| standard_findings / standard_rule_ids | 已实现标准结构检查及规则目录 |
| read_table_data / validate_table_data | 标量至三维格式读取和形状校验，不执行三维插值 |
| validate_table / lookup_table | 校验和标量、一维、二维插值 |
| query_timing | 组合弧的秒/法拉输入和秒输出 |
| parse_logic / evaluate_logic / truth_table | 布尔函数和有界真值表 |
| compare_libraries / select_cells | 变更审计与上下文保留的单元提取 |

库函数使用 LibertyError 报错，包含错误码、消息和位置；lint 返回含严重级别、结构路径和位置的 Finding。CLI 的异步 IO 与纯计算核心分包，核心无运行时领域依赖，可在 native、JS、Wasm GC 使用。[设计及数据契约](docs/DESIGN.md)说明返回值、单位、选择条件和差异含义。

## 验证与独立核对

原生 **361 项测试**通过；纯核心 **336 项测试**分别在 JS、Wasm GC 通过。另有 37 次 CLI 验收、33 次格式规则检查，不变量流程 70 次 CLI 调用（含 55 次高精度 Decimal 对照）；新增语料流程有 89 次 CLI 调用，其中 72 次为 Nangate 四个单元上的独立数值核对。使用独立 Python Liberty 解析器对真实库核对结构清单、完整往返、单元提取，并核对 **IHP 12 个单元上的 312 次时序数值查询**，另加 Nangate 72 次，共 384 次。独立工具仅作为可选测试过程，未复制进 MoonBit 实现或运行时依赖。

```powershell
moon test --target js -p SongYZZZ/moon-liberty --deny-warn
moon test --target wasm-gc -p SongYZZZ/moon-liberty --deny-warn
python scripts/audit-invariants.py --executable _build/native/release/build/cmd/moon-liberty/moon-liberty.exe
python scripts/verify.py --executable _build/native/release/build/cmd/moon-liberty/moon-liberty.exe --identity
pwsh scripts/fetch-oracle.ps1
python scripts/oracle_check.py --executable _build/native/release/build/cmd/moon-liberty/moon-liberty.exe
python scripts/fetch-corpus.py
python -m pip install --target .tools/corpus-oracle -r scripts/corpus-oracle-requirements.txt
python scripts/corpus_check.py --executable _build/native/release/build/cmd/moon-liberty/moon-liberty.exe
moon bench --target native -p SongYZZZ/moon-liberty/benchmarks
```

原 IHP oracle 获取脚本需要 gh 及 GitHub API 认证；其核对脚本只用 Python 标准库。新增多来源核对使用另一份独立 GPL-3.0-or-later 读取器，依赖只安装到忽略的 .tools/corpus-oracle。测试工具版本、许可证、命令、实测性能和限制见[验证记录](docs/TESTING.md)与[来源说明](docs/REFERENCES.md)。仓库 CI 会重复严格编译、三后端测试、CLI 验收与独立核对。

## 贡献与问题反馈

请提供 SDK 版本、最小可公开的 .lib 样本、实际命令和诊断；敏感工艺数据请先脱敏。行为修复应有针对性回归用例。运行 moon fmt、moon check --deny-warn 和相关测试后提交，范围扩展需同步支持矩阵。

测试数据来自 Apache-2.0 的 IHP Open PDK，原始头部、固定版本和 SHA-256 均保留。它不是本项目移植来源，也不能证明工艺资格或完整标准符合性。详见 [NOTICE](NOTICE) 和 [LICENSE](LICENSE)。

[发布消费者验证](docs/CONSUMER.md) · [完整自查报告](docs/FINAL_REVIEW.md)
